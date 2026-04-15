"""Validacion del Agente A05 — Arbol de Objetivos.

Validacion por paso con separacion blocking_errors vs warnings.
"""

from canonical_keys import K


def validate_paso1(data: dict) -> dict:
    """Valida el paso 1: inversion del arbol."""
    report = {'blocking_errors': [], 'warnings': [], 'passed': []}

    # B1: Objetivo central obligatorio
    if not data.get(K.OBJ_CENTRAL, ''):
        report['blocking_errors'].append('B1: OBJ_001 (objetivo central) esta vacio')

    # B2: Al menos 1 medio directo
    md_count = sum(1 for i in range(1, 6) if data.get(f'OBJ_MD_0{i}', ''))
    if md_count == 0:
        report['blocking_errors'].append('B2: No se genero ningun medio directo (OBJ_MD_XX)')

    # B3: Al menos 1 fin directo
    fd_count = sum(1 for i in range(1, 6) if data.get(f'OBJ_FD_0{i}', ''))
    if fd_count == 0:
        report['blocking_errors'].append('B3: No se genero ningun fin directo (OBJ_FD_XX)')

    # W1: Menos de 5 medios directos
    if 0 < md_count < 5:
        report['warnings'].append(f'W1: Solo {md_count}/5 medios directos generados')

    # W2: Validacion MF vacia
    if not data.get(K.OBJ_VALIDACION_MEDIOS_FINES, ''):
        report['warnings'].append('W2: OBJ_VALIDACION_MF esta vacio')

    # W3: Suficiencia eval vacia
    if not data.get(K.OBJ_SUFICIENCIA_EVAL, ''):
        report['warnings'].append('W3: OBJ_SUFICIENCIA_EVAL esta vacio')

    if not report['blocking_errors']:
        report['passed'].append(f'Paso 1 completo: {md_count} MD, {fd_count} FD')

    return report


def validate_paso2(data: dict) -> dict:
    """Valida el paso 2: analisis de alternativas."""
    report = {'blocking_errors': [], 'warnings': [], 'passed': []}

    # B1: Al menos 2 estrategias
    strat_count = sum(1 for i in range(1, 4) if data.get(f'OBJ_ESTRATEGIA_0{i}', ''))
    if strat_count < 2:
        report['blocking_errors'].append(
            f'B1: Se requieren al menos 2 estrategias, se encontraron {strat_count}'
        )

    # B2: Estrategia seleccionada
    if not data.get(K.OBJ_ESTRATEGIA_SEL, ''):
        report['blocking_errors'].append('B2: OBJ_ESTRATEGIA_SEL esta vacio')

    # B3: Justificacion
    if not data.get(K.OBJ_ESTRATEGIA_JUSTIFICACION, ''):
        report['blocking_errors'].append('B3: OBJ_ESTRATEGIA_JUST esta vacio')

    if not report['blocking_errors']:
        report['passed'].append(f'Paso 2 completo: {strat_count} estrategias evaluadas')

    return report


def validate_paso3(data: dict) -> dict:
    """Valida el paso 3: OG/OEs/supuestos/transversales."""
    report = {'blocking_errors': [], 'warnings': [], 'passed': []}

    # ── OG ──
    og = data.get(K.OBJ_OG, '')
    if not og:
        report['blocking_errors'].append('B1: OBJ_OG esta vacio')
    else:
        if not og.lower().startswith('contribuir a'):
            report['blocking_errors'].append(
                f'B2: OG debe comenzar con "Contribuir a". Actual: "{og[:60]}..."'
            )
        og_words = len(og.split())
        if og_words > 25:
            report['blocking_errors'].append(
                f'B3: OG tiene {og_words} palabras (maximo 25)'
            )
        elif og_words > 20:
            report['warnings'].append(
                f'W1: OG tiene {og_words} palabras (cerca del limite de 25)'
            )

    # ── OEs ──
    oe_count = 0
    for i in range(1, 6):
        oe_key = f'OBJ_OE_0{i}'
        oe = data.get(oe_key, '')
        if not oe:
            continue
        oe_count += 1

        # Extension
        oe_words = len(oe.split())
        if oe_words > 25:
            report['blocking_errors'].append(
                f'B4: {oe_key} tiene {oe_words} palabras (maximo 25)'
            )
        elif oe_words > 20:
            report['warnings'].append(
                f'W2: {oe_key} tiene {oe_words} palabras (cerca del limite de 25)'
            )

        # Verbos de actividad prohibidos
        oe_lower = oe.lower()
        for verb in K.ACTIVITY_VERBS:
            if verb in oe_lower:
                report['blocking_errors'].append(
                    f'B5: {oe_key} usa verbo de actividad prohibido: "{verb}"'
                )

    if oe_count < 2:
        report['blocking_errors'].append(
            f'B6: Se requieren al menos 2 OEs, se encontraron {oe_count}'
        )

    # ── Trazabilidad ──
    for i in range(1, 6):
        oe = data.get(f'OBJ_OE_0{i}', '')
        traza = data.get(f'OBJ_TRAZA_OE_0{i}', '')
        if oe and not traza:
            report['warnings'].append(f'W3: OBJ_TRAZA_OE_0{i} vacio (OE_0{i} existe)')

    # ── Supuestos ──
    sup_count = sum(1 for i in range(1, 6) if data.get(f'OBJ_SUPUESTO_0{i}', ''))
    if sup_count == 0:
        report['warnings'].append('W4: No se identifico ningun supuesto')
    elif sup_count < 3:
        report['warnings'].append(f'W5: Solo {sup_count} supuestos (ideal: 3-5)')

    # ── Transversales ──
    for key, label in [
        (K.OBJ_TRANSVERSAL_GENERO, 'genero'),
        (K.OBJ_TRANSVERSAL_AMBIENTE, 'ambiente'),
        (K.OBJ_TRANSVERSAL_INCLUSION, 'inclusion'),
    ]:
        if not data.get(key, ''):
            report['warnings'].append(f'W6: Tema transversal {label} ({key}) esta vacio')

    if not report['blocking_errors']:
        report['passed'].append(f'Paso 3 completo: OG + {oe_count} OEs + {sup_count} supuestos')

    return report


def validate_full(data: dict) -> dict:
    """Valida todos los pasos juntos."""
    r1 = validate_paso1(data)
    r2 = validate_paso2(data)
    r3 = validate_paso3(data)

    return {
        'blocking_errors': r1['blocking_errors'] + r2['blocking_errors'] + r3['blocking_errors'],
        'warnings': r1['warnings'] + r2['warnings'] + r3['warnings'],
        'passed': r1['passed'] + r2['passed'] + r3['passed'],
    }
