"""Validación de coherencia semántica contra un texto ancla.

Verifica que el contenido generado por el LLM corresponda al problema
central del usuario, detectando desvíos temáticos causados por campos
gravitacionales como CONV_013.

Pipeline: LLM genera → sanitizer → semantic_validator.validate_coherence() → validate() → save()

Consume datos del RAG (busca ancla vía resolve_semantic) pero no modifica la memoria.
"""
import logging
from shared.sanitizer import extract_keywords

logger = logging.getLogger(__name__)

# Thresholds de coherencia
SCORE_OK = 0.6
SCORE_WARNING = 0.4


def validate_coherence(generated_data, anchor_text, gravity_fields=None,
                       target_keys=None, geo_anchor=None):
    """Valida coherencia semántica del output contra un ancla.

    Args:
        generated_data: dict con claves canónicas generadas por el LLM.
        anchor_text: texto ancla (ej: DEL_014, PROB_PC) contra el cual validar.
        gravity_fields: dict {field_name: field_value} de campos que pueden
                        desviar al LLM (ej: {'CONV_013': 'igualdad de género...'}).
        target_keys: lista de claves en generated_data a validar.
                     Si None, valida todos los valores string.
        geo_anchor: texto de zona geográfica (ej: DEL_005) para verificación adicional.

    Returns:
        (score: float, errors: list[str], warnings: list[str])
    """
    if not anchor_text:
        return 1.0, ['Ancla semantica no proporcionada (RAG_FAIL_TOTAL)'], []

    errors = []
    warnings = []

    # Extraer keywords del ancla
    anchor_kw = extract_keywords(anchor_text)
    if len(anchor_kw) < 3:
        warnings.append(
            f'Ancla con pocas keywords ({len(anchor_kw)}): '
            f'validacion semantica poco confiable'
        )
        return 0.8, errors, warnings

    # Extraer keywords del output generado
    output_text = _extract_text_from_data(generated_data, target_keys)
    output_kw = extract_keywords(output_text)

    # Calcular score de coherencia
    if not output_kw:
        return 0.0, ['Output generado sin texto significativo'], warnings

    matches = anchor_kw & output_kw
    score = len(matches) / len(anchor_kw)

    # Detección de desvío gravitacional
    gravity_fields = gravity_fields or {}
    for field_name, field_value in gravity_fields.items():
        if not field_value:
            continue
        gravity_kw = extract_keywords(str(field_value))
        if not gravity_kw:
            continue
        gravity_matches = gravity_kw & output_kw
        gravity_score = len(gravity_matches) / len(gravity_kw)

        if gravity_score > score and gravity_score > 0.3:
            errors.append(
                f'Desvio tematico detectado: el contenido se alinea mas con '
                f'{field_name} (score={gravity_score:.2f}) que con el problema '
                f'central (score={score:.2f}). Regenerar centrado en el problema.'
            )
            missing_kw = anchor_kw - output_kw
            if missing_kw:
                top_missing = sorted(missing_kw)[:8]
                errors.append(
                    f'Keywords del problema ausentes: {", ".join(top_missing)}'
                )

    # Verificación geográfica
    if geo_anchor:
        geo_kw = extract_keywords(geo_anchor)
        geo_matches = geo_kw & output_kw
        if geo_kw and not geo_matches:
            warnings.append(
                f'La zona geografica ({geo_anchor[:50]}) no aparece en el output'
            )

    # Decisión por score
    if score < SCORE_WARNING:
        missing_kw = anchor_kw - output_kw
        top_missing = sorted(missing_kw)[:8]
        errors.append(
            f'Coherencia semantica baja (score={score:.2f}, umbral={SCORE_WARNING}). '
            f'Keywords faltantes: {", ".join(top_missing)}'
        )
    elif score < SCORE_OK:
        warnings.append(
            f'Coherencia semantica moderada (score={score:.2f}). '
            f'Revisar alineamiento con problema central.'
        )

    return score, errors, warnings


def build_retry_feedback(score, anchor_text, generated_data, target_keys=None):
    """Construye feedback para retry del LLM cuando coherencia es baja.

    Returns:
        str con instrucciones para el LLM, o None si score es aceptable.
    """
    if score >= SCORE_WARNING:
        return None

    anchor_kw = extract_keywords(anchor_text)
    output_text = _extract_text_from_data(generated_data, target_keys)
    output_kw = extract_keywords(output_text)
    missing = sorted(anchor_kw - output_kw)[:10]

    return (
        f'Tu respuesta anterior se desvio del problema central '
        f'(score de coherencia: {score:.2f}).\n'
        f'El problema central es: "{anchor_text[:200]}"\n'
        f'Keywords obligatorias que DEBEN aparecer en tu respuesta: '
        f'{", ".join(missing)}.\n'
        f'Regenera centrado EXCLUSIVAMENTE en este problema. '
        f'NO cambies el tema. NO amplies el alcance.'
    )


def _extract_text_from_data(data, target_keys=None):
    """Extrae texto concatenado de un dict de datos canónicos."""
    if not data:
        return ''
    parts = []
    for key, value in data.items():
        if target_keys and key not in target_keys:
            continue
        if isinstance(value, str):
            parts.append(value)
        elif isinstance(value, dict) and 'value' in value:
            val = value['value']
            if isinstance(val, str):
                parts.append(val)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, str):
                    parts.append(item)
    return ' '.join(parts)
