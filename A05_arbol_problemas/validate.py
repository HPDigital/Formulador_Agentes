"""Validacion del Agente A04 — Arbol de Problemas.

Separa errores bloqueantes (no guardar) de warnings (guardar pero reportar).
"""

from canonical_keys import K, check_anti_solution


def validate(canonical_data: dict) -> dict:
    """Valida el arbol de problemas.

    Returns:
        {
            "blocking_errors": [...],  -> success: False, no guardar
            "warnings": [...],         -> success: True, guardar con warnings
            "passed": [...]            -> validaciones superadas
        }
    """
    report = {'blocking_errors': [], 'warnings': [], 'passed': []}

    # ── ERRORES BLOQUEANTES ──────────────────────────────────

    # B1: Faltan keys obligatorias
    missing = [k for k in K.ALL_KEYS if not canonical_data.get(k, '')]
    if missing:
        report['blocking_errors'].append(
            f'B1: Faltan {len(missing)} keys: {missing}'
        )

    # B2: Keys vacias (string vacio o solo espacios)
    for key in K.ALL_KEYS:
        val = canonical_data.get(key, '')
        if isinstance(val, str) and not val.strip():
            if key not in missing:  # evitar duplicar con B1
                report['blocking_errors'].append(f'B2: {key} esta vacio')

    # B3: Problema central fuera de rango extremo
    pc = canonical_data.get(K.PROB_PC, '')
    if pc:
        pc_words = len(pc.split())
        if pc_words < 15 or pc_words > 60:
            report['blocking_errors'].append(
                f'B3: PROB_PC tiene {pc_words} palabras (permitido: 15-60)'
            )

    # B4: Items con mas de 20 palabras (maximo absoluto)
    for key in K.ITEM_KEYS:
        val = canonical_data.get(key, '')
        if val:
            word_count = len(val.split())
            if word_count > 20:
                report['blocking_errors'].append(
                    f'B4: {key} tiene {word_count} palabras (maximo absoluto: 20)'
                )

    # B5: Verificar exactamente 5 de cada tipo
    groups = {
        'causas directas': [K.PROB_CD_01, K.PROB_CD_02, K.PROB_CD_03, K.PROB_CD_04, K.PROB_CD_05],
        'causas estructurales': [K.PROB_CE_01, K.PROB_CE_02, K.PROB_CE_03, K.PROB_CE_04, K.PROB_CE_05],
        'consecuencias directas': [K.PROB_CSD_01, K.PROB_CSD_02, K.PROB_CSD_03, K.PROB_CSD_04, K.PROB_CSD_05],
        'consecuencias indirectas': [K.PROB_CSI_01, K.PROB_CSI_02, K.PROB_CSI_03, K.PROB_CSI_04, K.PROB_CSI_05],
    }
    for label, keys in groups.items():
        filled = sum(1 for k in keys if canonical_data.get(k))
        if filled != 5:
            report['blocking_errors'].append(
                f'B5: Se requieren exactamente 5 {label}, se encontraron {filled}'
            )

    # ── WARNINGS (guardar pero reportar) ─────────────────────

    # W1: PC fuera de rango ideal (25-40) pero dentro de tolerancia
    if pc:
        pc_words = len(pc.split())
        if 15 <= pc_words < 25 or 40 < pc_words <= 60:
            report['warnings'].append(
                f'W1: PROB_PC tiene {pc_words} palabras (ideal: 25-40)'
            )

    # W2: Items con mas de 15 palabras pero dentro de tolerancia (16-20)
    for key in K.ITEM_KEYS:
        val = canonical_data.get(key, '')
        if val:
            word_count = len(val.split())
            if 15 < word_count <= 20:
                report['warnings'].append(
                    f'W2: {key} tiene {word_count} palabras (ideal: <=15)'
                )

    # W3: Soluciones disfrazadas (patrones regex)
    for key in K.ITEM_KEYS:
        val = canonical_data.get(key, '')
        if val:
            found = check_anti_solution(val)
            if found:
                report['warnings'].append(
                    f'W3: {key} posible solucion disfrazada: "{found}"'
                )

    # W4: Palabras prohibidas (verbos de actividad)
    for key in K.ITEM_KEYS:
        val = canonical_data.get(key, '')
        if val:
            val_lower = val.lower()
            for word in K.PROHIBITED_WORDS:
                if word in val_lower:
                    report['warnings'].append(
                        f'W4: {key} contiene verbo de actividad: "{word}"'
                    )

    # W5: Duplicados exactos
    seen = []
    for key in K.ITEM_KEYS:
        val = canonical_data.get(key, '')
        if val:
            if val in seen:
                report['warnings'].append(f'W5: {key} duplicado: "{val[:50]}..."')
            seen.append(val)

    # ── PASSED ───────────────────────────────────────────────

    if not report['blocking_errors']:
        report['passed'].append('Estructura completa (22 keys)')
        if not any('W3' in w for w in report['warnings']):
            report['passed'].append('Sin soluciones disfrazadas')
        if not any('W4' in w for w in report['warnings']):
            report['passed'].append('Sin verbos de actividad')
        if not any('W5' in w for w in report['warnings']):
            report['passed'].append('Sin duplicados')

    return report
