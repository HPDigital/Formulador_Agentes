"""Validacion del Agente A05c — Objetivos, Resultados y Actividades."""

from canonical_keys import K


def validate(data: dict) -> dict:
    report = {'blocking_errors': [], 'warnings': [], 'passed': []}

    # ── BLOQUEANTES ──

    # B1: OG obligatorio
    if not data.get(K.ORA_OG, ''):
        report['blocking_errors'].append('B1: ORA_OG (Objetivo General) esta vacio')

    # B2: OEs obligatorios (minimo 3 con nueva estructura, o 1 legacy)
    oe_count = sum(1 for n in range(1, 6) if data.get(f'ORA_OE_{n:02d}', ''))
    has_legacy_oe = bool(data.get(K.ORA_OE, ''))
    if oe_count == 0 and not has_legacy_oe:
        report['blocking_errors'].append('B2: No hay Objetivos Especificos (se requieren minimo 3)')
    elif oe_count > 0 and oe_count < 3:
        report['blocking_errors'].append(
            f'B2: Se requieren minimo 3 OEs, se encontraron {oe_count}'
        )

    # B3: Al menos 2 resultados
    r_count = sum(1 for i in range(1, 6) if data.get(f'ORA_R{i}', ''))
    if r_count < 2:
        report['blocking_errors'].append(
            f'B3: Se requieren al menos 2 resultados, se encontraron {r_count}'
        )

    # B4: Cada resultado con IOV
    for i in range(1, 6):
        r = data.get(f'ORA_R{i}', '')
        iov = data.get(f'ORA_R{i}_IOV', '')
        if r and not iov:
            report['blocking_errors'].append(f'B4: ORA_R{i} existe pero ORA_R{i}_IOV esta vacio')

    # B5: Al menos 2 actividades por cada resultado que existe
    for i in range(1, 6):
        r = data.get(f'ORA_R{i}', '')
        if not r:
            continue
        act_count = sum(1 for j in range(1, 5) if data.get(f'ORA_ACT_{i}_{j}', ''))
        if act_count < 2:
            report['blocking_errors'].append(
                f'B5: R{i} tiene solo {act_count} actividad(es) (minimo 2)'
            )

    # B6: OG IOV
    if data.get(K.ORA_OG, '') and not data.get(K.ORA_OG_IOV, ''):
        report['blocking_errors'].append('B6: ORA_OG_IOV esta vacio')

    # B7: OE IOV (multiples o legacy)
    for n in range(1, 6):
        oe_key = f'ORA_OE_{n:02d}'
        iov_key = f'ORA_OE_{n:02d}_IOV'
        if data.get(oe_key, '') and not data.get(iov_key, ''):
            report['blocking_errors'].append(f'B7: {iov_key} esta vacio')
    if data.get(K.ORA_OE, '') and not data.get(K.ORA_OE_IOV, '') and oe_count == 0:
        report['blocking_errors'].append('B7: ORA_OE_IOV esta vacio')

    # B8: Test IF-THEN
    if not data.get(K.ORA_TEST_IF_THEN, ''):
        report['blocking_errors'].append('B8: ORA_TEST_IF_THEN (coherencia logica) esta vacio')

    # ── WARNINGS ──

    # W1: FdV faltantes
    for key_base, label in [(K.ORA_OG, 'OG'), (K.ORA_OE, 'OE')]:
        if data.get(key_base, '') and not data.get(f'{key_base}_FDV', ''):
            report['warnings'].append(f'W1: Fuente de verificacion de {label} esta vacia')

    for i in range(1, 6):
        if data.get(f'ORA_R{i}', '') and not data.get(f'ORA_R{i}_FDV', ''):
            report['warnings'].append(f'W1: ORA_R{i}_FDV esta vacia')

    # W2: Linea base / meta faltantes
    if data.get(K.ORA_OE, '') and not data.get(K.ORA_OE_LINEA_BASE, ''):
        report['warnings'].append('W2: Linea base del OE no definida')
    for i in range(1, 6):
        if data.get(f'ORA_R{i}', '') and not data.get(f'ORA_R{i}_LINEA_BASE', ''):
            report['warnings'].append(f'W2: Linea base de R{i} no definida')

    # W3: RRHH no definidos
    if not data.get(K.ORA_RRHH_ESTRUCTURA, ''):
        report['warnings'].append('W3: Estructura de RRHH no definida')

    # W4: Cronograma vacio
    if not data.get(K.ORA_CRONOGRAMA, ''):
        report['warnings'].append('W4: Cronograma no definido')

    # W5: Presupuesto vacio
    if not data.get(K.ORA_PRESUPUESTO_TOTAL, ''):
        report['warnings'].append('W5: Presupuesto total no definido')

    # W6: Supuestos vacios
    if not data.get(K.ORA_SUPUESTOS_OE, ''):
        report['warnings'].append('W6: Supuestos del OE no definidos')
    if not data.get(K.ORA_SUPUESTOS_R, ''):
        report['warnings'].append('W7: Supuestos de resultados no definidos')

    # ── PASSED ──
    if not report['blocking_errors']:
        act_total = sum(1 for k in K.ACT_KEYS if data.get(k, ''))
        report['passed'].append(
            f'Estructura completa: OG + OE + {r_count} resultados + {act_total} actividades'
        )
        if not any('W3' in w or 'W4' in w or 'W5' in w for w in report['warnings']):
            report['passed'].append('RRHH, cronograma y presupuesto definidos')

    return report
