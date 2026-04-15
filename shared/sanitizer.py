"""Post-procesamiento de output LLM antes de validación.

Pipeline: LLM genera → sanitizer.sanitize() → semantic_validator → validate() → save()

No consulta la memoria RAG. Solo transforma datos ya resueltos.
"""
import logging
import re

logger = logging.getLogger(__name__)

# Pares min/max conocidos (extensible por agente)
DEFAULT_MIN_MAX_PAIRS = [
    ('CONV_007', 'CONV_008'),   # subvención min/max EUR
    ('CONV_011', 'CONV_012'),   # duración min/max meses
]

# Stopwords español para limpieza de strings
_STOPWORDS = {
    'de', 'la', 'el', 'en', 'y', 'a', 'los', 'las', 'del', 'un', 'una',
    'por', 'con', 'para', 'al', 'es', 'se', 'que', 'no', 'su', 'lo',
    'como', 'o', 'pero', 'sus', 'le', 'ha', 'me', 'si', 'sin', 'sobre',
    'este', 'ya', 'entre', 'cuando', 'todo', 'esta', 'ser', 'son', 'dos',
    'tambien', 'fue', 'mas', 'muy', 'hasta', 'desde', 'nos', 'ni',
}


def sanitize(llm_data, metadata=None, min_max_pairs=None):
    """Sanitiza output del LLM.

    Args:
        llm_data: dict con claves canónicas y valores del LLM.
        metadata: dict opcional con tipo por clave (ej: {'CONV_007': {'tipo': 'monto_eur'}}).
        min_max_pairs: lista de tuplas (min_key, max_key) para detectar inversiones.

    Returns:
        (cleaned_data: dict, warnings: list[str])
    """
    if not llm_data:
        return {}, []

    warnings = []
    cleaned = dict(llm_data)
    meta = metadata or {}
    pairs = min_max_pairs or DEFAULT_MIN_MAX_PAIRS

    # Paso 1: Normalizar tipos según metadata
    for key, value in list(cleaned.items()):
        if value is None:
            continue
        key_meta = meta.get(key, {})
        tipo = key_meta.get('tipo', '') if isinstance(key_meta, dict) else ''

        if tipo in ('monto_eur', 'moneda', 'meses', 'entero', 'numero'):
            cleaned[key] = _to_number(value, int, key, warnings)
        elif tipo == 'porcentaje':
            cleaned[key] = _to_number(value, float, key, warnings)
        elif tipo == 'decimal':
            cleaned[key] = _to_number(value, float, key, warnings)

    # Paso 2: Detectar inversiones min/max
    for min_key, max_key in pairs:
        min_val = cleaned.get(min_key)
        max_val = cleaned.get(max_key)
        if min_val is not None and max_val is not None:
            try:
                if float(min_val) > float(max_val):
                    cleaned[min_key], cleaned[max_key] = cleaned[max_key], cleaned[min_key]
                    warnings.append(
                        f'{min_key}/{max_key}: Valores intercambiados '
                        f'(min={max_val} -> {min_key}, max={min_val} -> {max_key})'
                    )
            except (ValueError, TypeError):
                pass

    # Paso 3: Validar rangos por tipo
    for key, value in list(cleaned.items()):
        if value is None:
            continue
        key_meta = meta.get(key, {})
        tipo = key_meta.get('tipo', '') if isinstance(key_meta, dict) else ''

        if tipo == 'porcentaje':
            try:
                val = float(value)
                if val > 100:
                    warnings.append(
                        f'{key}: Valor {val} supera 100% -- '
                        f'posible confusion porcentaje/monto'
                    )
                elif val < 0:
                    warnings.append(f'{key}: Porcentaje negativo ({val})')
            except (ValueError, TypeError):
                pass
        elif tipo in ('monto_eur', 'meses', 'entero'):
            try:
                val = float(value)
                if val < 0:
                    warnings.append(f'{key}: Valor negativo ({val})')
            except (ValueError, TypeError):
                pass

    # Paso 4: Limpiar strings
    for key, value in list(cleaned.items()):
        if isinstance(value, str):
            cleaned[key] = re.sub(r'\s+', ' ', value).strip()

    return cleaned, warnings


def _to_number(value, target_type, key, warnings):
    """Convierte value a target_type. Retorna original si falla."""
    if isinstance(value, target_type):
        return value
    if isinstance(value, (int, float)):
        return target_type(value)
    if isinstance(value, str):
        cleaned = value.replace(',', '').replace(' ', '').strip()
        # Remove currency symbols
        cleaned = re.sub(r'[€$%]', '', cleaned)
        try:
            return target_type(float(cleaned))
        except (ValueError, TypeError):
            warnings.append(f'{key}: No se pudo convertir "{value}" a {target_type.__name__}')
            return value
    return value


def extract_keywords(text, min_length=3):
    """Extrae keywords significativas de un texto (sin stopwords).

    Usado por semantic_validator para construir anclas.
    """
    if not text:
        return set()
    words = re.findall(r'[a-záéíóúñü]+', text.lower())
    return {w for w in words if len(w) >= min_length and w not in _STOPWORDS}
