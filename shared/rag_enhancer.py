"""Mejoras al RAG de 2 capas sin reemplazar data_store.py.

Provee funciones auxiliares que cada agente importa opcionalmente:
- recommended_threshold(): umbral dinámico para resolve_semantic()
- fallback_from_ora(): construye MT_ACT provisionales desde ORA_ACT
- structured_data_for_tables(): convierte RAG data en filas tabulares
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

    Usado cuando A19 (Marco Teórico) no se ejecutó.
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
            f'Acciones derivadas de A08 (ORA) en lugar de A19 (Marco Teorico). '
            f'Ejecutar A19 para mayor rigor teorico. '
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
