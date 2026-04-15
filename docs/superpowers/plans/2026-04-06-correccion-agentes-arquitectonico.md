# Corrección Arquitectónica de Agentes — Plan de Implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Crear capa transversal `shared/` (sanitizer, semantic_validator, rag_enhancer) e integrarla en los 10 agentes del pipeline para eliminar 16 problemas identificados en la auditoría, preservando el RAG de 2 capas.

**Architecture:** Nueva carpeta `shared/` en raíz del proyecto con 4 módulos (sanitizer, semantic_validator, rag_enhancer, __init__). Cada agente importa desde `shared/` con **try/except ImportError** — si `shared/` no existe (agente copiado solo), el agente funciona normalmente sin post-procesamiento. Los `data_store.py` reciben un cambio retrocompatible (`min_score` param). Los `run.py` reciben encoding UTF-8 y guardado parcial.

**Portabilidad:** Cada agente sigue siendo 100% portable e independiente. La capa `shared/` es opcional — todos los imports usan el patrón `try/except ImportError` con fallback a `None`. Un agente copiado sin `shared/` ejecuta con su comportamiento original intacto.

**Tech Stack:** Python 3.13, requests, python-dotenv, anthropic SDK (existentes). Sin nuevas dependencias.

**Spec:** `docs/superpowers/specs/2026-04-06-auditoria-agentes-plan-correccion.md`

---

## File Structure

### New Files

| File | Responsibility |
|------|---------------|
| `shared/__init__.py` | configure_encoding(), re-exports públicos |
| `shared/sanitizer.py` | Post-procesamiento de output LLM: tipos, inversiones min/max, rangos |
| `shared/semantic_validator.py` | Validación de coherencia temática contra ancla (DEL_014, PROB_PC, etc.) |
| `shared/rag_enhancer.py` | Threshold dinámico RAG, fallback ORA→MT, structured_data_for_tables |

### Modified Files (per agent pattern)

Each agent (A02-A10, A20) gets changes in:
- `run.py` — encoding + guardado parcial
- `agent.py` — sanitizer + semantic_validator integration + agent-specific fixes
- `data_store.py` — `min_score` parameter in `resolve_semantic()`

Agent-specific extra files:
- `A05_arbol_problemas/validate.py` — semantic coherence check
- `A20_redactor/content_generator.py` — table parsers
- `A20_redactor/docx_writer.py` — UUID paragraph references

---

## Phase 1: Capa shared/ (Tasks 1-4)

### Task 1: shared/__init__.py

**Files:**
- Create: `shared/__init__.py`

- [ ] **Step 1: Create shared directory and __init__.py**

```python
"""Capa transversal compartida entre agentes.

Provee post-procesamiento de output LLM, validación semántica,
y mejoras al RAG de 2 capas. No reemplaza data_store.py de cada agente.

PORTABILIDAD: Cada agente importa shared/ con try/except.
Si shared/ no existe (agente copiado solo), el agente funciona
con su comportamiento original intacto.
"""
import sys
import io


def configure_encoding():
    """Configura stdout/stderr como UTF-8 en Windows.

    Resuelve UnicodeEncodeError con caracteres como → (U+2192)
    en consolas cp1252.
    """
    if hasattr(sys.stdout, 'buffer'):
        current = getattr(sys.stdout, 'encoding', '') or ''
        if 'utf' not in current.lower():
            sys.stdout = io.TextIOWrapper(
                sys.stdout.buffer, encoding='utf-8', errors='replace'
            )
    if hasattr(sys.stderr, 'buffer'):
        current = getattr(sys.stderr, 'encoding', '') or ''
        if 'utf' not in current.lower():
            sys.stderr = io.TextIOWrapper(
                sys.stderr.buffer, encoding='utf-8', errors='replace'
            )


def safe_print(text):
    """Print que nunca falla por encoding."""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', errors='replace').decode('ascii'))
```

> **PATRON DE IMPORT SEGURO** — Todos los agentes DEBEN usar este patrón:
>
> ```python
> # Al inicio de agent.py (después de imports estándar):
> try:
>     from pathlib import Path
>     import sys as _sys
>     _sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
>     from shared.sanitizer import sanitize as _sanitize
>     from shared.semantic_validator import validate_coherence as _validate_coherence
>     from shared.semantic_validator import build_retry_feedback as _build_retry_feedback
>     _HAS_SHARED = True
> except ImportError:
>     _HAS_SHARED = False
>     _sanitize = None
>     _validate_coherence = None
>     _build_retry_feedback = None
>
> # En el flujo de execute():
> if _HAS_SHARED and _sanitize:
>     canonical, s_warns = _sanitize(canonical, K.METADATA)
>     warnings.extend(s_warns)
>
> if _HAS_SHARED and _validate_coherence:
>     score, sem_errs, sem_warns = _validate_coherence(canonical, anchor, ...)
>     warnings.extend(sem_warns)
>     if sem_errs and attempt < MAX_RETRIES:
>         ...
> ```
>
> **Sin shared/:** `_HAS_SHARED = False`, todos los bloques condicionales se saltan.
> El agente ejecuta exactamente igual que antes de la corrección.

- [ ] **Step 2: Verify the module imports**

Run: `cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG" && py -c "import sys; sys.path.insert(0, '.'); from shared import configure_encoding, safe_print; configure_encoding(); safe_print('Test → OK ✓'); print('Import OK')"`
Expected: `Test -> OK ?` (or similar) and `Import OK`

- [ ] **Step 3: Commit**

```bash
git add shared/__init__.py
git commit -m "feat(shared): add configure_encoding and safe_print utilities"
```

---

### Task 2: shared/sanitizer.py

**Files:**
- Create: `shared/sanitizer.py`

- [ ] **Step 1: Create sanitizer module**

```python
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

        if tipo in ('monto_eur', 'meses', 'entero', 'numero'):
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
                        f'(min={max_val} → {min_key}, max={min_val} → {max_key})'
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
                        f'{key}: Valor {val} supera 100% — '
                        f'posible confusión porcentaje/monto'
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
```

- [ ] **Step 2: Test sanitizer**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG" && py -c "
import sys; sys.path.insert(0, '.')
from shared.sanitizer import sanitize, extract_keywords

# Test inversión min/max
data = {'CONV_007': 1800000, 'CONV_008': 100000, 'CONV_011': 50, 'CONV_012': 18}
cleaned, warns = sanitize(data)
assert cleaned['CONV_007'] == 100000, f'Expected 100000, got {cleaned[\"CONV_007\"]}'
assert cleaned['CONV_008'] == 1800000, f'Expected 1800000, got {cleaned[\"CONV_008\"]}'
assert cleaned['CONV_011'] == 18
assert cleaned['CONV_012'] == 50
assert len(warns) == 2
print('Inversion test PASSED')

# Test porcentaje > 100
meta = {'CONV_009': {'tipo': 'porcentaje'}}
data2 = {'CONV_009': 250000}
cleaned2, warns2 = sanitize(data2, metadata=meta)
assert any('supera 100%' in w for w in warns2)
print('Percentage test PASSED')

# Test keywords
kw = extract_keywords('La produccion agropecuaria sostenible en Vila Vila')
assert 'produccion' in kw
assert 'agropecuaria' in kw
assert 'vila' in kw
assert 'la' not in kw  # stopword
assert 'en' not in kw  # stopword
print('Keywords test PASSED')

print('ALL SANITIZER TESTS PASSED')
"
```
Expected: `ALL SANITIZER TESTS PASSED`

- [ ] **Step 3: Commit**

```bash
git add shared/sanitizer.py
git commit -m "feat(shared): add LLM output sanitizer with min/max correction and type normalization"
```

---

### Task 3: shared/semantic_validator.py

**Files:**
- Create: `shared/semantic_validator.py`

- [ ] **Step 1: Create semantic validator module**

```python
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
        return 1.0, ['Ancla semántica no proporcionada (RAG_FAIL_TOTAL)'], []

    errors = []
    warnings = []

    # Extraer keywords del ancla
    anchor_kw = extract_keywords(anchor_text)
    if len(anchor_kw) < 3:
        warnings.append(
            f'Ancla con pocas keywords ({len(anchor_kw)}): '
            f'validación semántica poco confiable'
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
                f'Desvío temático detectado: el contenido se alinea más con '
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
                f'La zona geográfica ({geo_anchor[:50]}) no aparece en el output'
            )

    # Decisión por score
    if score < SCORE_WARNING:
        missing_kw = anchor_kw - output_kw
        top_missing = sorted(missing_kw)[:8]
        errors.append(
            f'Coherencia semántica baja (score={score:.2f}, umbral={SCORE_WARNING}). '
            f'Keywords faltantes: {", ".join(top_missing)}'
        )
    elif score < SCORE_OK:
        warnings.append(
            f'Coherencia semántica moderada (score={score:.2f}). '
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
        f'Tu respuesta anterior se desvió del problema central '
        f'(score de coherencia: {score:.2f}).\n'
        f'El problema central es: "{anchor_text[:200]}"\n'
        f'Keywords obligatorias que DEBEN aparecer en tu respuesta: '
        f'{", ".join(missing)}.\n'
        f'Regenera centrado EXCLUSIVAMENTE en este problema. '
        f'NO cambies el tema. NO amplíes el alcance.'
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
```

- [ ] **Step 2: Test semantic validator**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG" && py -c "
import sys; sys.path.insert(0, '.')
from shared.semantic_validator import validate_coherence, build_retry_feedback

# Test 1: Contenido alineado (score alto)
anchor = 'La limitada produccion agropecuaria sostenible y la inseguridad alimentaria de familias campesinas de Vila Vila'
good_data = {
    'PROB_PC': 'Las familias campesinas de Vila Vila experimentan produccion agropecuaria limitada e inseguridad alimentaria',
    'PROB_CD_01': 'Los suelos agricolas presentan degradacion progresiva con perdida de fertilidad',
}
score, errs, warns = validate_coherence(good_data, anchor)
assert score >= 0.4, f'Expected score >= 0.4, got {score}'
assert len(errs) == 0, f'Expected 0 errors, got {errs}'
print(f'Test 1 PASSED: score={score:.2f}')

# Test 2: Contenido desviado (score bajo)
bad_data = {
    'PROB_PC': 'Las mujeres jovenes enfrentan barreras sistematicas en participacion economica',
    'PROB_CD_01': 'Las instituciones financieras discriminan por genero',
}
score2, errs2, warns2 = validate_coherence(bad_data, anchor)
assert score2 < 0.4, f'Expected score < 0.4, got {score2}'
assert len(errs2) > 0, f'Expected errors, got none'
print(f'Test 2 PASSED: score={score2:.2f}, errors={len(errs2)}')

# Test 3: Desvío gravitacional
gravity = {'CONV_013': 'igualdad de genero empoderamiento juvenil inclusion social mujeres jovenes'}
score3, errs3, warns3 = validate_coherence(bad_data, anchor, gravity_fields=gravity)
assert any('Desvio tematico' in e for e in errs3), f'Expected gravity error, got {errs3}'
print(f'Test 3 PASSED: gravity drift detected')

# Test 4: Retry feedback
feedback = build_retry_feedback(score2, anchor, bad_data)
assert feedback is not None
assert 'agropecuaria' in feedback or 'alimentaria' in feedback
print(f'Test 4 PASSED: retry feedback generated')

print('ALL SEMANTIC VALIDATOR TESTS PASSED')
"
```
Expected: `ALL SEMANTIC VALIDATOR TESTS PASSED`

- [ ] **Step 3: Commit**

```bash
git add shared/semantic_validator.py
git commit -m "feat(shared): add semantic coherence validator with gravity drift detection"
```

---

### Task 4: shared/rag_enhancer.py

**Files:**
- Create: `shared/rag_enhancer.py`

- [ ] **Step 1: Create RAG enhancer module**

```python
"""Mejoras al RAG de 2 capas sin reemplazar data_store.py.

Provee funciones auxiliares que cada agente importa opcionalmente:
- recommended_threshold(): umbral dinámico para resolve_semantic()
- fallback_from_ora(): sustituto ORA→MT para A10
- structured_data_for_tables(): convierte RAG data en filas tabulares para A20
"""
import json
import logging
import re

logger = logging.getLogger(__name__)


def recommended_threshold(query):
    """Calcula umbral dinámico para resolve_semantic().

    Reemplaza el hardcoded score=2 con un valor proporcional
    a la longitud de la query. Nunca menor a 3.

    Args:
        query: texto de búsqueda semántica.

    Returns:
        int: umbral mínimo de score.
    """
    from shared.sanitizer import extract_keywords
    kw = extract_keywords(query)
    significant = len(kw)
    return max(3, int(significant * 0.4))


def fallback_from_ora(canonical):
    """Construye MT_ACT_OE_01-05 provisionales desde ORA_ACT_x_x.

    Usado por A10 cuando A19 (Marco Teórico) no se ejecutó.
    Concatena las actividades de cada resultado en un texto único.

    Args:
        canonical: dict con todas las claves canónicas del proyecto.

    Returns:
        (fallback_data: dict, warnings: list[str])
    """
    fallback = {}
    warnings = []

    # Mapeo: ORA_ACT_1_1..1_4 → MT_ACT_OE_01, ORA_ACT_2_1..2_4 → MT_ACT_OE_02, etc.
    for oe_num in range(1, 6):
        activities = []
        for act_num in range(1, 5):
            key = f'ORA_ACT_{oe_num}_{act_num}'
            val = canonical.get(key)
            if val:
                if isinstance(val, dict) and 'value' in val:
                    val = val['value']
                if isinstance(val, str) and val.strip():
                    activities.append(val.strip())

        if activities:
            mt_key = f'MT_ACT_OE_{oe_num:02d}'
            fallback[mt_key] = '; '.join(activities)

    if fallback:
        warnings.append(
            f'Acciones derivadas de A08 (ORA) en lugar de A19 (Marco Teórico). '
            f'Ejecutar A19 para mayor rigor teórico. '
            f'Keys provisionales: {", ".join(sorted(fallback.keys()))}'
        )
    else:
        warnings.append(
            'No se encontraron actividades ORA_ACT para generar fallback MT_ACT_OE'
        )

    return fallback, warnings


def structured_data_for_tables(rag_context, canonical=None):
    """Convierte contexto RAG en filas tabulares para A20.

    Intenta múltiples formatos de parsing en orden de prioridad:
    1. JSON array [...]
    2. JSON object {...} → keys como columnas
    3. Lista de dicts
    4. Texto markdown con |
    5. Key-value pairs como fallback

    Args:
        rag_context: texto o datos del RAG.
        canonical: dict con claves canónicas (fallback).

    Returns:
        list[dict]: lista de filas, cada fila es {col_name: value}.
    """
    if not rag_context:
        return []

    text = str(rag_context) if not isinstance(rag_context, str) else rag_context

    # Intento 1: JSON array
    rows = _try_json_array(text)
    if rows:
        return rows

    # Intento 2: JSON object
    rows = _try_json_object(text)
    if rows:
        return rows

    # Intento 3: Markdown table
    rows = _try_markdown_table(text)
    if rows:
        return rows

    # Intento 4: Key-value pairs from canonical
    if canonical:
        rows = _try_key_value_from_canonical(canonical)
        if rows:
            return rows

    return []


def _try_json_array(text):
    """Parse JSON array from text."""
    match = re.search(r'\[[\s\S]*?\]', text)
    if not match:
        return []
    try:
        data = json.loads(match.group())
        if isinstance(data, list):
            if all(isinstance(item, dict) for item in data):
                return data
            return [{'valor': item} for item in data]
    except json.JSONDecodeError:
        pass
    return []


def _try_json_object(text):
    """Parse JSON object from text, converting to rows."""
    match = re.search(r'\{[\s\S]*?\}', text)
    if not match:
        return []
    try:
        data = json.loads(match.group())
        if isinstance(data, dict):
            # Si los valores son dicts, cada key es una fila
            if all(isinstance(v, dict) for v in data.values()):
                return [{'campo': k, **v} for k, v in data.items()]
            # Si los valores son simples, cada key-value es una fila
            return [{'campo': k, 'valor': v} for k, v in data.items()]
    except json.JSONDecodeError:
        pass
    return []


def _try_markdown_table(text):
    """Parse markdown table with | separators."""
    lines = text.strip().split('\n')
    table_lines = [l for l in lines if '|' in l and not l.strip().startswith('|-')]
    if len(table_lines) < 2:
        return []

    # Primera línea es header
    headers = [h.strip() for h in table_lines[0].split('|') if h.strip()]
    if not headers:
        return []

    rows = []
    for line in table_lines[1:]:
        if line.strip().startswith('|--') or line.strip().startswith('| --'):
            continue
        cells = [c.strip() for c in line.split('|') if c.strip()]
        if len(cells) >= len(headers):
            row = {headers[i]: cells[i] for i in range(len(headers))}
            rows.append(row)

    return rows


def _try_key_value_from_canonical(canonical):
    """Fallback: convert canonical dict to key-value rows."""
    rows = []
    for key, value in canonical.items():
        if isinstance(value, dict) and 'value' in value:
            value = value['value']
        if isinstance(value, str) and len(value) > 200:
            continue  # Skip long narratives
        rows.append({'campo': key, 'valor': str(value)[:200]})
    return rows[:50]  # Limit rows
```

- [ ] **Step 2: Test RAG enhancer**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG" && py -c "
import sys; sys.path.insert(0, '.')
from shared.rag_enhancer import recommended_threshold, fallback_from_ora, structured_data_for_tables

# Test threshold
t = recommended_threshold('Problema corto de la delimitacion del proyecto')
assert t >= 3, f'Expected >= 3, got {t}'
print(f'Threshold test PASSED: {t}')

# Test fallback ORA→MT
canonical = {
    'ORA_ACT_1_1': 'Talleres de capacitacion en tecnicas de conservacion de suelos',
    'ORA_ACT_1_2': 'Implementacion de parcelas demostrativas',
    'ORA_ACT_2_1': 'Construccion de sistemas de cosecha de agua',
    'ORA_ACT_2_2': 'Capacitacion en riego por goteo',
}
fb, warns = fallback_from_ora(canonical)
assert 'MT_ACT_OE_01' in fb
assert 'MT_ACT_OE_02' in fb
assert 'talleres' in fb['MT_ACT_OE_01'].lower() or 'Talleres' in fb['MT_ACT_OE_01']
print(f'Fallback test PASSED: {list(fb.keys())}')

# Test structured tables - JSON object
rows = structured_data_for_tables('{\"OG\": \"Reducir pobreza\", \"OE1\": \"Mejorar produccion\"}')
assert len(rows) == 2
assert rows[0]['campo'] == 'OG'
print(f'Table JSON test PASSED: {len(rows)} rows')

# Test structured tables - markdown
md = '| Actor | Rol | Poder |\n|---|---|---|\n| INPADE | Ejecutor | 5 |\n| GAD | Co-ejecutor | 4 |'
rows2 = structured_data_for_tables(md)
assert len(rows2) == 2
assert rows2[0].get('Actor') == 'INPADE'
print(f'Table markdown test PASSED: {len(rows2)} rows')

print('ALL RAG ENHANCER TESTS PASSED')
"
```
Expected: `ALL RAG ENHANCER TESTS PASSED`

- [ ] **Step 3: Commit**

```bash
git add shared/rag_enhancer.py
git commit -m "feat(shared): add RAG enhancer with dynamic threshold, ORA fallback, and table parsers"
```

---

## Phase 2: Cambios Universales (Tasks 5-7)

### Task 5: Encoding UTF-8 en todos los run.py

**Files:**
- Modify: `A02_datos_proyecto/run.py`
- Modify: `A03_datos_ong/run.py`
- Modify: `A04_delimitacion/run.py`
- Modify: `A05_arbol_problemas/run.py`
- Modify: `A06_arbol_objetivos/run.py`
- Modify: `A07_estrategia_seleccionada/run.py`
- Modify: `A08_objetivos_resultados_acciones/run.py`
- Modify: `A09_matriz_actores/run.py`
- Modify: `A10_marco_logico/run.py`
- Modify: `A20_redactor/run.py`

- [ ] **Step 1: Add encoding fix to each run.py**

For EACH of the 10 `run.py` files listed above, add these lines after `from dotenv import load_dotenv` and before `load_dotenv()`:

```python
# --- Encoding seguro (portable: funciona sin shared/) ---
try:
    from pathlib import Path as _Path
    import sys as _sys
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))
    from shared import configure_encoding
    configure_encoding()
except ImportError:
    pass  # Agente portable: funciona sin shared/
```

Note: Some `run.py` files already import `Path` and `sys`. The aliases `_Path` and `_sys` evitan conflictos. Si ya existe `from pathlib import Path`, usar `Path` directamente en lugar de `_Path`.

- [ ] **Step 2: Verify encoding works for A07 (the agent that failed)**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG/A07_estrategia_seleccionada" && py -c "
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import configure_encoding
configure_encoding()
print('Test → arrow ✓ check — dash')
print('Encoding fix OK')
"
```
Expected: Characters print without UnicodeEncodeError.

- [ ] **Step 3: Commit**

```bash
git add A02_datos_proyecto/run.py A03_datos_ong/run.py A04_delimitacion/run.py A05_arbol_problemas/run.py A06_arbol_objetivos/run.py A07_estrategia_seleccionada/run.py A08_objetivos_resultados_acciones/run.py A09_matriz_actores/run.py A10_marco_logico/run.py A20_redactor/run.py
git commit -m "fix(all): add UTF-8 encoding configuration via shared module"
```

---

### Task 6: Guardado parcial en todos los run.py

**Files:**
- Modify: same 10 `run.py` files as Task 5

- [ ] **Step 1: Change save condition in each run.py**

In EACH `run.py`, find the block:
```python
    if result['success']:
        agent.save_results(args.project_id, result)
```

Replace with:
```python
    if result.get('canonical_data'):
        agent.save_results(args.project_id, result)
        if not result['success']:
            print(f'ADVERTENCIA: Datos guardados con errores de validacion:')
            for e in result.get('errors', []):
                print(f'  ! {e}')
```

Also find the memory writing block (if it exists):
```python
        # Escribir memoria RAG de 2 niveles
        memory_entry = agent.build_memory_entry(args.project_id, result)
        store.write_agent_memory(args.project_id, memory_entry, agent.MEMORY_FILENAME)
```

Change to:
```python
        # Escribir memoria RAG de 2 niveles (incluso con errores parciales)
        if hasattr(agent, 'build_memory_entry'):
            memory_entry = agent.build_memory_entry(args.project_id, result)
            store.write_agent_memory(args.project_id, memory_entry, agent.MEMORY_FILENAME)
```

- [ ] **Step 2: Verify partial save works**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG" && py -c "
# Simulate: run.py with partial save logic
result = {
    'success': False,
    'canonical_data': {'PROY_001': 'Test', 'PROY_002': 'Financiador'},
    'errors': ['CONV_007/008: min > max'],
}

# Old logic: would NOT save
if result['success']:
    saved_old = True
else:
    saved_old = False

# New logic: DOES save
if result.get('canonical_data'):
    saved_new = True
else:
    saved_new = False

assert not saved_old, 'Old logic should not save'
assert saved_new, 'New logic should save'
print('Partial save logic test PASSED')
"
```
Expected: `Partial save logic test PASSED`

- [ ] **Step 3: Commit**

```bash
git add A02_datos_proyecto/run.py A03_datos_ong/run.py A04_delimitacion/run.py A05_arbol_problemas/run.py A06_arbol_objetivos/run.py A07_estrategia_seleccionada/run.py A08_objetivos_resultados_acciones/run.py A09_matriz_actores/run.py A10_marco_logico/run.py A20_redactor/run.py
git commit -m "fix(all): enable partial save on validation failure — never lose canonical data"
```

---

### Task 7: min_score parameter en todos los data_store.py

**Files:**
- Modify: `A02_datos_proyecto/data_store.py`
- Modify: `A03_datos_ong/data_store.py`
- Modify: `A04_delimitacion/data_store.py`
- Modify: `A05_arbol_problemas/data_store.py`
- Modify: `A06_arbol_objetivos/data_store.py`
- Modify: `A07_estrategia_seleccionada/data_store.py`
- Modify: `A08_objetivos_resultados_acciones/data_store.py`
- Modify: `A09_matriz_actores/data_store.py`
- Modify: `A10_marco_logico/data_store.py`
- Modify: `A20_redactor/data_store.py`

- [ ] **Step 1: Add min_score parameter to resolve_semantic()**

In EACH `data_store.py`, find:
```python
    def resolve_semantic(self, project_id: str, requires_semantic: list[dict]) -> tuple:
```

Replace with:
```python
    def resolve_semantic(self, project_id: str, requires_semantic: list[dict], min_score: int = 2) -> tuple:
```

Then find the line (approximately line 373):
```python
                if results and results[0]['score'] >= 2:
```

Replace with:
```python
                if results and results[0]['score'] >= min_score:
```

- [ ] **Step 2: Verify retrocompatibility**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG/A02_datos_proyecto" && py -c "
from data_store import DataStore
ds = DataStore('./data')
# Should work without min_score (default=2)
resolved, missing = ds.resolve_semantic('test_compat', [])
print(f'Default call OK: resolved={len(resolved)}, missing={len(missing)}')
# Should work with min_score
resolved2, missing2 = ds.resolve_semantic('test_compat', [], min_score=3)
print(f'With min_score=3 OK: resolved={len(resolved2)}, missing={len(missing2)}')
print('Retrocompatibility test PASSED')
"
```
Expected: `Retrocompatibility test PASSED`

- [ ] **Step 3: Commit**

```bash
git add A02_datos_proyecto/data_store.py A03_datos_ong/data_store.py A04_delimitacion/data_store.py A05_arbol_problemas/data_store.py A06_arbol_objetivos/data_store.py A07_estrategia_seleccionada/data_store.py A08_objetivos_resultados_acciones/data_store.py A09_matriz_actores/data_store.py A10_marco_logico/data_store.py A20_redactor/data_store.py
git commit -m "feat(all): add min_score parameter to resolve_semantic for dynamic RAG threshold"
```

---

## Phase 3: Agentes Críticos (Tasks 8-10)

### Task 8: A05_arbol_problemas — Anclaje semántico + firewall CONV_013

**Files:**
- Modify: `A05_arbol_problemas/agent.py`
- Modify: `A05_arbol_problemas/validate.py`

- [ ] **Step 1: Modify _build_user_message() in agent.py**

Find `_build_user_message` method (around line 196). Replace the entire method with:

```python
    def _build_user_message(self, upstream_data, retry_feedback=None):
        """Construye el mensaje de usuario para el LLM con anclaje semántico."""
        problema_corto = upstream_data.get('DEL_014', '')
        problema_ampliado = upstream_data.get('DEL_015', '')

        user_msg = (
            '════════════════════════════════════════════════\n'
            'PROBLEMA CENTRAL — NO MODIFICABLE\n'
            '════════════════════════════════════════════════\n'
            f'{problema_corto}\n\n'
            f'PROBLEMA AMPLIADO:\n{problema_ampliado}\n'
            '════════════════════════════════════════════════\n\n'
            'INSTRUCCION CRITICA: Construye el arbol de problemas '
            'EXCLUSIVAMENTE a partir de este problema central.\n'
            'Las causas y consecuencias DEBEN ser especificas a este problema.\n'
            'NO reinterpretes. NO amplies el alcance. NO cambies el tema.\n\n'
        )

        # Contexto geográfico y poblacional (NO temático)
        contexto_items = []
        for label, key in [
            ('Pais', 'PROY_005'),
            ('Zona', 'DEL_005'),
            ('Poblacion total', 'DEL_007'),
            ('Beneficiarios directos', 'DEL_008'),
        ]:
            val = upstream_data.get(key, '')
            if val:
                contexto_items.append(f'- {label}: {val}')

        if contexto_items:
            user_msg += 'CONTEXTO GEOGRAFICO Y POBLACIONAL:\n'
            user_msg += '\n'.join(contexto_items)
            user_msg += '\n\n'

        # CONV_013 ya NO se inyecta aquí (firewall)
        # Se usa solo en semantic_validator como campo gravitacional

        if retry_feedback:
            user_msg += f'\nCORRECCION REQUERIDA:\n{retry_feedback}\n'

        return user_msg
```

- [ ] **Step 2: Modify _load_upstream() to exclude CONV_013 from LLM context**

Find `_load_upstream` method (around line 178). Change the optional loading to exclude CONV_013:

Find:
```python
        for key in K.OPTIONAL:
            if key in all_data:
                upstream[key] = all_data[key]
```

Replace with:
```python
        for key in K.OPTIONAL:
            # CONV_013 se excluye del contexto LLM (firewall)
            # Se usa solo en semantic_validator como campo gravitacional
            if key == 'CONV_013':
                continue
            if key in all_data:
                upstream[key] = all_data[key]
```

- [ ] **Step 3: Integrate sanitizer + semantic_validator in execute()**

Find the `execute()` method. After the LLM call and JSON parse (around lines 330-345), add the semantic validation. Find the block where `canonical` dict is being built from `llm_data`:

After the line that builds canonical from LLM data (around line 345), add:

```python
            # --- Post-procesamiento shared (portable: funciona sin shared/) ---
            if _HAS_SHARED and _sanitize:
                canonical_clean, sanitize_warns = _sanitize(canonical)
                canonical.update(canonical_clean)
                warnings.extend(sanitize_warns)

            if _HAS_SHARED and _validate_coherence:
                # Validación de coherencia semántica
                anchor = upstream.get('DEL_014', '')
                gravity = {}
                all_data = self.store.get_all_canonical(project_id)
                conv_013 = all_data.get('CONV_013', '')
                if conv_013:
                    if isinstance(conv_013, dict) and 'value' in conv_013:
                        conv_013 = conv_013['value']
                    gravity['CONV_013'] = str(conv_013)

                target_keys = [k for k in canonical if k.startswith('PROB_')]
                score, sem_errors, sem_warns = _validate_coherence(
                    canonical, anchor,
                    gravity_fields=gravity,
                    target_keys=target_keys,
                    geo_anchor=upstream.get('DEL_005', ''),
                )
                warnings.extend(sem_warns)

                # Si coherencia baja y quedan reintentos, regenerar con feedback
                if sem_errors and attempt < MAX_RETRIES and _build_retry_feedback:
                    retry_fb = _build_retry_feedback(score, anchor, canonical, target_keys)
                    if retry_fb:
                        logger.warning('Coherencia baja (%.2f), reintentando...', score)
                        continue  # Goes back to while loop for retry
                errors.extend(sem_errors)
```

**Prerequisito:** Al inicio de agent.py (después de los imports estándar), agregar el bloque de import seguro descrito en el patrón del Task 1:

```python
try:
    _sys_path = str(Path(__file__).resolve().parent.parent)
    import sys as _sys
    _sys.path.insert(0, _sys_path)
    from shared.sanitizer import sanitize as _sanitize
    from shared.semantic_validator import validate_coherence as _validate_coherence
    from shared.semantic_validator import build_retry_feedback as _build_retry_feedback
    _HAS_SHARED = True
except ImportError:
    _HAS_SHARED = False
    _sanitize = None
    _validate_coherence = None
    _build_retry_feedback = None
```

Note: The post-processing block must be placed INSIDE the retry loop (the `while attempt <= MAX_RETRIES` block) and BEFORE the `break` that exits on success.

- [ ] **Step 4: Verify A05 fix with a dry run (no LLM call)**

Run:
```bash
cd "c:/Users/HP/Desktop/PORTAFOLIO DE PROYECTOS/FORMULADOR CLAUDE AGENTES ONG" && py -c "
import sys; sys.path.insert(0, '.')
from shared.semantic_validator import validate_coherence

# Simular: output correcto (agrícola)
anchor = 'Las familias campesinas de Vila Vila experimentan produccion agropecuaria limitada e inseguridad alimentaria'
good = {'PROB_PC': 'Las familias de Vila Vila tienen produccion agropecuaria limitada', 'PROB_CD_01': 'Los suelos presentan degradacion'}
gravity = {'CONV_013': 'igualdad de genero empoderamiento juvenil inclusion social'}

score, errs, warns = validate_coherence(good, anchor, gravity)
print(f'Good content: score={score:.2f}, errors={len(errs)}, warns={len(warns)}')
assert len(errs) == 0

# Simular: output desviado (género)
bad = {'PROB_PC': 'Las mujeres jovenes enfrentan barreras economicas', 'PROB_CD_01': 'Las instituciones discriminan por genero'}
score2, errs2, warns2 = validate_coherence(bad, anchor, gravity)
print(f'Bad content: score={score2:.2f}, errors={len(errs2)}')
assert len(errs2) > 0
assert any('Desvio' in e or 'Coherencia' in e for e in errs2)

print('A05 semantic validation logic PASSED')
"
```
Expected: `A05 semantic validation logic PASSED`

- [ ] **Step 5: Commit**

```bash
git add A05_arbol_problemas/agent.py A05_arbol_problemas/validate.py
git commit -m "fix(A05): anchor problem tree to DEL_014, firewall CONV_013, add semantic validation with retry"
```

---

### Task 9: A02_datos_proyecto — Prompt + sanitizer + RAG call

**Files:**
- Modify: `A02_datos_proyecto/agent.py`

- [ ] **Step 1: Improve BASE_SYSTEM_PROMPT with explicit field table**

Find `BASE_SYSTEM_PROMPT` (around lines 17-64). Replace the JSON template section (the part showing `"CONV_007": 0, "CONV_008": 0` etc.) with:

Find the block starting with `FORMATO DE RESPUESTA (JSON):` and the JSON object inside it. Replace the CONV_007 through CONV_025 section with:

```python
    "CONV_007": 0,    // Monto MINIMO de subvencion por proyecto (EUR). Ej: 100000
    "CONV_008": 0,    // Monto MAXIMO de subvencion por proyecto (EUR). Ej: 250000. DEBE ser >= CONV_007
    "CONV_009": 0,    // Porcentaje MAXIMO de cofinanciacion del financiador (0-100). Ej: 95
    "CONV_010": 0,    // Porcentaje MINIMO de cofinanciacion local requerida (0-100). Ej: 5
    "CONV_011": 0,    // Duracion MINIMA del proyecto en meses. Ej: 18
    "CONV_012": 0,    // Duracion MAXIMA del proyecto en meses. Ej: 24. DEBE ser >= CONV_011
```

Also add after instruction 5 (line 31):
```
6. CONV_007 es el MINIMO y CONV_008 es el MAXIMO. Nunca inviertas estos valores.
7. CONV_009 y CONV_010 son PORCENTAJES (0-100), NO montos en euros.
8. CONV_009 + CONV_010 deben sumar 100 (o cercano).
```

- [ ] **Step 2: Integrate sanitizer after LLM parse**

Find `_parse_llm_response()` usage in `execute()` (around line 532). After the line:
```python
                llm_data = self._parse_llm_response(llm_result.content)
```

Add:
```python
                if llm_data:
                    try:
                        from shared.sanitizer import sanitize
                        llm_data, sanitize_warns = sanitize(llm_data, K.METADATA)
                        warnings.extend(sanitize_warns)
                    except ImportError:
                        pass  # Portable: funciona sin shared/
```

- [ ] **Step 3: Activate _resolve_inputs() in execute()**

Find the `execute()` method start (around line 521). After the `start_time` line and before the manual mapping, add:

```python
        # Buscar datos upstream via RAG 2 capas
        semantic_data, semantic_missing = self._resolve_inputs(project_id)
        if semantic_data:
            for key, val in semantic_data.items():
                if key not in canonical or not canonical[key]:
                    canonical[key] = val
```

- [ ] **Step 4: Commit**

```bash
git add A02_datos_proyecto/agent.py
git commit -m "fix(A02): disambiguate prompt for min/max fields, add sanitizer, activate RAG resolve"
```

---

### Task 10: A20_redactor — Table parsers + extension retry

**Files:**
- Modify: `A20_redactor/content_generator.py`
- Modify: `A20_redactor/agent.py`

- [ ] **Step 1: Add multi-format table parsing in content_generator.py**

Find `_extract_table_data()` method. Replace its body with an enhanced version that calls `rag_enhancer.structured_data_for_tables()`:

At the top of the file, add import:
```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

In `_extract_table_data()`, find the regex-only parsing and add fallback:

After the existing JSON array regex attempt, add before returning empty:

```python
        # Fallback: multi-format parsing via shared module (portable)
        try:
            from shared.rag_enhancer import structured_data_for_tables
            rows = structured_data_for_tables(rag_context, canonical_data)
            if rows:
                return rows
        except ImportError:
            pass  # Agente portable: usa solo regex original
```

Where `canonical_data` is passed from the calling context (may need to add parameter). Sin `shared/`, el agente usa solo el regex JSON array original.

- [ ] **Step 2: Add extension retry in agent.py for short narratives**

Find the section where content is generated and validated (in the main processing loop). After content generation and word count validation, add retry logic:

```python
        # Retry si extensión insuficiente
        if (content_result.get('content_type') == 'narrative'
                and content_result.get('word_count', 0) < section.get('min_words', 0)):
            min_words = section['min_words']
            current_text = content_result.get('text', '')
            retry_prompt = (
                f'Amplia la siguiente seccion a {min_words} palabras minimo, '
                f'manteniendo los datos textuales sin modificarlos:\n\n'
                f'{current_text}'
            )
            extended = self.ai.generate(
                [{'role': 'user', 'content': retry_prompt}],
                max_tokens=4000, temperature=0.3
            )
            if extended.success:
                content_result['text'] = extended.content
                content_result['word_count'] = len(extended.content.split())
```

- [ ] **Step 3: Commit**

```bash
git add A20_redactor/content_generator.py A20_redactor/agent.py
git commit -m "fix(A20): add multi-format table parsing and extension retry for short narratives"
```

---

## Phase 4: Agentes Restantes (Tasks 11-15)

### Task 11: A04_delimitacion — Separar flujo datos/LLM

**Files:**
- Modify: `A04_delimitacion/agent.py`

- [ ] **Step 1: Fix _map_manual_inputs() to preserve numeric fields**

Find `_map_manual_inputs()`. Change the line that skips empty values:

Find:
```python
            if val is None or val == '':
                continue
```

Replace with:
```python
            if val is None or val == '':
                # Preservar campos numéricos obligatorios como None
                if canon_key in (K.DEL_POBLACION, K.DEL_BENEF_DIRECTOS,
                                 K.DEL_BENEF_INDIRECTOS, K.DEL_PCT_MUJERES):
                    canonical[canon_key] = None
                continue
```

- [ ] **Step 2: Protect numeric fields from LLM overwrite in execute()**

Find the section in `execute()` where LLM data merges with canonical. After the LLM refinement call, ensure numeric fields are never overwritten:

```python
            if llm_data:
                # Solo actualizar campos de problema, NUNCA numéricos
                for key in ('DEL_014', 'DEL_015'):
                    if key in llm_data and llm_data[key]:
                        canonical[key] = llm_data[key]
                # DEL_007-012 se preservan del input del usuario
```

- [ ] **Step 3: Commit**

```bash
git add A04_delimitacion/agent.py
git commit -m "fix(A04): preserve numeric population fields, separate data/LLM flows"
```

---

### Task 12: A03_datos_ong — Field key aliases

**Files:**
- Modify: `A03_datos_ong/agent.py`

- [ ] **Step 1: Add FIELD_KEY_ALIASES and normalize inputs**

After the `FIELD_MAP` definition (around line 300), add:

```python
    FIELD_KEY_ALIASES = {
        'areas_trabajo': 'areas',
        'sitio_web': 'web',
        'personeria_juridica': 'personeria',
        'rep_ci_expedido': 'rep_ci_exp',
        'nombre_completo': 'nombre',
        'correo': 'email',
        'telefono_institucional': 'telefono',
    }
```

In `execute()`, before the call to `_map_manual_inputs()`, add:

```python
        # Normalizar aliases de field keys
        if user_inputs:
            normalized = {}
            for key, val in user_inputs.items():
                canonical_key = self.FIELD_KEY_ALIASES.get(key, key)
                normalized[canonical_key] = val
            user_inputs = normalized
```

- [ ] **Step 2: Commit**

```bash
git add A03_datos_ong/agent.py
git commit -m "fix(A03): add field key aliases for flexible JSON input naming"
```

---

### Task 13: A09_matriz_actores — Tipos obligatorios + coherencia causal

**Files:**
- Modify: `A09_matriz_actores/agent.py`

- [ ] **Step 1: Add mandatory institutional types to prompt**

Find the user message construction in the agent. Add this instruction to the prompt:

```python
        # Agregar instrucción de tipos obligatorios
        user_msg += (
            '\nOBLIGATORIO: El analisis DEBE incluir al menos un actor de cada tipo:\n'
            '- gobierno_local, gobierno_nacional, sociedad_civil, sector_privado,\n'
            '  academia, organizacion_base, cooperacion_internacional\n'
            'Para sector_privado: identificar empresas, cooperativas o actores\n'
            'economicos presentes en la cadena de valor del problema central.\n\n'
        )
```

- [ ] **Step 2: Add causal chain anchoring to context**

In the context construction, add the problem chain as hierarchical structure:

```python
        # Cadena causal jerárquica para anclaje
        prob_chain = []
        prob_pc = upstream.get('PROB_PC', '')
        if prob_pc:
            prob_chain.append(f'PROBLEMA CENTRAL: {prob_pc}')
            for i in range(1, 6):
                cd = upstream.get(f'PROB_CD_{i:02d}', '')
                ce = upstream.get(f'PROB_CE_{i:02d}', '')
                if cd:
                    line = f'  CAUSA DIRECTA {i}: {cd}'
                    if ce:
                        line += f'\n    CAUSA ESTRUCTURAL {i}: {ce}'
                    prob_chain.append(line)
        if prob_chain:
            user_msg += 'CADENA CAUSAL (cada actor DEBE percibir al menos una causa directa):\n'
            user_msg += '\n'.join(prob_chain) + '\n\n'
```

- [ ] **Step 3: Integrate semantic_validator (import seguro)**

After LLM response parsing, add:

```python
            # Post-procesamiento portable (funciona sin shared/)
            try:
                from shared.sanitizer import sanitize
                from shared.semantic_validator import validate_coherence

                canonical_clean, s_warns = sanitize(canonical)
                canonical.update(canonical_clean)
                warnings.extend(s_warns)

                anchor = upstream.get('PROB_PC', '')
                gravity = {}
                conv_013 = upstream.get('CONV_013', '')
                if conv_013:
                    gravity['CONV_013'] = str(conv_013)
                score, sem_errs, sem_warns = validate_coherence(
                    canonical, anchor, gravity,
                    target_keys=['ACT_NARRATIVA'],
                    geo_anchor=upstream.get('DEL_005', ''),
                )
                warnings.extend(sem_warns)
                # Solo warning, no blocking para actores (puede tener coherencia moderada)
                if score < 0.3:
                    errors.extend(sem_errs)
            except ImportError:
                pass  # Agente portable: funciona sin shared/
```

- [ ] **Step 4: Commit**

```bash
git add A09_matriz_actores/agent.py
git commit -m "fix(A09): mandate all institutional types, anchor to causal chain, add semantic validation"
```

---

### Task 14: A10_marco_logico — Fallback ORA→MT + completitud

**Files:**
- Modify: `A10_marco_logico/agent.py`

- [ ] **Step 1: Add ORA→MT fallback in execute()**

At the beginning of `execute()`, after loading upstream data, add:

```python
        # Verificar MT_ACT_OE (dependencia A19)
        missing_mt = []
        for i in range(1, 6):
            mt_key = f'MT_ACT_OE_{i:02d}'
            if not upstream.get(mt_key):
                missing_mt.append(mt_key)

        if missing_mt:
            # Fallback: generar desde ORA actividades (portable)
            try:
                from shared.rag_enhancer import fallback_from_ora
                all_data = self.store.get_all_canonical(project_id)
                fb_data, fb_warns = fallback_from_ora(all_data)
                warnings.extend(fb_warns)
                for key, val in fb_data.items():
                    upstream[key] = val
            except ImportError:
                warnings.append(
                    f'Faltan {", ".join(missing_mt)} de A19 (Marco Teorico). '
                    f'Instalar shared/ para fallback automatico desde ORA.'
                )
```

- [ ] **Step 2: Ensure all 5 OEs are in prompt context**

In the context/prompt construction method, ensure all OBJ_OE_01-05 are included:

```python
        # Incluir TODOS los OEs con sus actividades
        for i in range(1, 6):
            oe_key = f'OBJ_OE_{i:02d}'
            mt_key = f'MT_ACT_OE_{i:02d}'
            oe_val = upstream.get(oe_key, '')
            mt_val = upstream.get(mt_key, '')
            if oe_val:
                context_parts.append(
                    f'OE{i}: {oe_val}\n'
                    f'  Actividades: {mt_val if mt_val else "(pendiente)"}'
                )
```

- [ ] **Step 3: Add completeness validation**

After LLM response, validate all OEs have results:

```python
        # Validar que cada OE con datos tenga resultado
        for i in range(1, 6):
            oe_key = f'OBJ_OE_{i:02d}'
            re_key = f'ML_RE_OE_{i:02d}'
            if upstream.get(oe_key) and not canonical.get(re_key):
                warnings.append(f'{re_key}: Sin resultado generado para {oe_key}')
```

- [ ] **Step 4: Commit**

```bash
git add A10_marco_logico/agent.py
git commit -m "fix(A10): add ORA→MT fallback, include all 5 OEs in prompt, validate completeness"
```

---

### Task 15: A06, A07, A08 — Integrar sanitizer + semantic_validator

**Files:**
- Modify: `A06_arbol_objetivos/agent.py`
- Modify: `A07_estrategia_seleccionada/agent.py`
- Modify: `A08_objetivos_resultados_acciones/agent.py`

- [ ] **Step 1: Add sanitizer + semantic_validator to A06 (import seguro)**

In A06's `execute()`, after LLM response parsing in each paso, add:

```python
            # Post-procesamiento portable (funciona sin shared/)
            try:
                from shared.sanitizer import sanitize
                from shared.semantic_validator import validate_coherence

                canonical_clean, s_warns = sanitize(canonical)
                canonical.update(canonical_clean)
                warnings.extend(s_warns)

                # Verificar coherencia con árbol de problemas
                prob_pc = upstream.get('PROB_PC', '')
                if prob_pc:
                    score, sem_errs, sem_warns = validate_coherence(
                        canonical, prob_pc,
                        target_keys=[k for k in canonical if k.startswith('OBJ_')],
                    )
                    warnings.extend(sem_warns)
                    if score < 0.3:
                        errors.extend(sem_errs)
            except ImportError:
                pass  # Agente portable: funciona sin shared/
```

- [ ] **Step 2: Add sanitizer + semantic_validator to A07 (import seguro)**

Same pattern in A07's `execute()`:

```python
            try:
                from shared.sanitizer import sanitize
                from shared.semantic_validator import validate_coherence

                canonical_clean, s_warns = sanitize(canonical)
                canonical.update(canonical_clean)
                warnings.extend(s_warns)

                obj_001 = upstream.get('OBJ_001', '')
                if obj_001:
                    score, sem_errs, sem_warns = validate_coherence(
                        canonical, obj_001,
                        target_keys=[k for k in canonical if k.startswith('EST_')],
                    )
                    warnings.extend(sem_warns)
            except ImportError:
                pass  # Agente portable
```

- [ ] **Step 3: Add sanitizer + semantic_validator to A08 (import seguro)**

Same pattern in A08's `execute()`:

```python
            try:
                from shared.sanitizer import sanitize
                from shared.semantic_validator import validate_coherence

                canonical_clean, s_warns = sanitize(canonical)
                canonical.update(canonical_clean)
                warnings.extend(s_warns)

                obj_og = upstream.get('OBJ_OG', '') or upstream.get('EST_LOGICA_OG', '')
                if obj_og:
                    score, sem_errs, sem_warns = validate_coherence(
                        canonical, obj_og,
                        target_keys=[k for k in canonical if k.startswith('ORA_')],
                    )
                    warnings.extend(sem_warns)
            except ImportError:
                pass  # Agente portable
```

- [ ] **Step 4: Commit**

```bash
git add A06_arbol_objetivos/agent.py A07_estrategia_seleccionada/agent.py A08_objetivos_resultados_acciones/agent.py
git commit -m "feat(A06,A07,A08): integrate sanitizer and semantic validator"
```

---

## Summary

| Phase | Tasks | Files Changed | Description |
|-------|-------|---------------|-------------|
| 1 | 1-4 | 4 new files | Capa shared/ completa |
| 2 | 5-7 | 30 modified (10 run.py + 10 data_store.py + 10 run.py) | Encoding + guardado parcial + min_score |
| 3 | 8-10 | 5 modified | A05 anclaje, A02 prompt, A20 tablas |
| 4 | 11-15 | 7 modified | A04 flujo, A03 aliases, A09 tipos, A10 fallback, A06-08 shared |

**Total: 4 new files + 42 file modifications across 15 tasks**

### Garantía de Portabilidad

Todos los imports de `shared/` usan `try/except ImportError`. Un agente copiado sin `shared/`:
- Ejecuta normalmente con su comportamiento original
- No tiene post-procesamiento de LLM (sanitizer)
- No tiene validación semántica (semantic_validator)
- No tiene fallback ORA→MT ni tablas mejoradas (rag_enhancer)
- Threshold RAG sigue en 2 (default de `min_score`)
- Encoding usa el default del sistema (sin UTF-8 forzado)

Los fixes **internos** al agente (prompt A02, anclaje A05, aliases A03, flujo A04, tipos A09) funcionan siempre, con o sin `shared/`.
