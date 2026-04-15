"""Validacion del Agente A05b — Estrategia Seleccionada.

Validacion con separacion blocking_errors vs warnings.
"""

from canonical_keys import K


def validate(data: dict) -> dict:
    """Valida el output completo del agente."""
    report = {'blocking_errors': [], 'warnings': [], 'passed': []}

    # ── BLOQUEANTES ──

    # B1: Al menos 2 clusters identificados
    cl_count = sum(1 for k in K.CLUSTER_KEYS if data.get(k, ''))
    if cl_count < 2:
        report['blocking_errors'].append(
            f'B1: Se requieren al menos 2 clusters, se encontraron {cl_count}'
        )

    # B2: Al menos 2 estrategias alternativas
    alt_count = sum(1 for k in K.ALTERNATIVAS_KEYS if data.get(k, ''))
    if alt_count < 2:
        report['blocking_errors'].append(
            f'B2: Se requieren al menos 2 estrategias alternativas, se encontraron {alt_count}'
        )

    # B3: Matriz de criterios presente
    if not data.get(K.EST_MATRIZ_CRITERIOS, ''):
        report['blocking_errors'].append('B3: EST_MATRIZ_CRITERIOS esta vacio')

    # B4: Evaluacion presente
    if not data.get(K.EST_MATRIZ_EVALUACION, ''):
        report['blocking_errors'].append('B4: EST_MATRIZ_EVALUACION esta vacio')

    # B5: Ranking presente
    if not data.get(K.EST_MATRIZ_RANKING, ''):
        report['blocking_errors'].append('B5: EST_MATRIZ_RANKING esta vacio')

    # B6: Estrategia seleccionada declarada
    if not data.get(K.EST_SELECCIONADA_ID, ''):
        report['blocking_errors'].append('B6: EST_SELECCIONADA_ID esta vacio')
    if not data.get(K.EST_SELECCIONADA_NOMBRE, ''):
        report['blocking_errors'].append('B7: EST_SELECCIONADA_NOMBRE esta vacio')

    # B8: Justificacion presente y sustancial
    just = data.get(K.EST_SELECCIONADA_JUSTIFICACION, '')
    if not just:
        report['blocking_errors'].append('B8: EST_SELECCIONADA_JUST esta vacio')
    elif len(just.split()) < 30:
        report['blocking_errors'].append(
            f'B9: Justificacion demasiado breve ({len(just.split())} palabras, minimo 30)'
        )

    # B10: Logica de intervencion — OG y OE obligatorios
    if not data.get(K.EST_LOGICA_OG, ''):
        report['blocking_errors'].append('B10: EST_LOGICA_OG esta vacio')
    if not data.get(K.EST_LOGICA_OE, ''):
        report['blocking_errors'].append('B11: EST_LOGICA_OE esta vacio')

    # B12: Al menos 1 resultado
    r_count = sum(1 for k in [K.EST_LOGICA_R1, K.EST_LOGICA_R2, K.EST_LOGICA_R3,
                               K.EST_LOGICA_R4, K.EST_LOGICA_R5] if data.get(k, ''))
    if r_count == 0:
        report['blocking_errors'].append('B12: No se genero ningun resultado (EST_LOGICA_R*)')

    # ── WARNINGS ──

    # W1: Sensibilidad no analizada
    if not data.get(K.EST_SENSIBILIDAD, ''):
        report['warnings'].append('W1: Analisis de sensibilidad no realizado')

    # W2: Pocos supuestos
    if not data.get(K.EST_SUPUESTOS, ''):
        report['warnings'].append('W2: No se identificaron supuestos de la estrategia')

    # W3: Riesgos no identificados
    if not data.get(K.EST_RIESGOS, ''):
        report['warnings'].append('W3: No se identificaron riesgos')

    # W4: Scope no definido
    if not data.get(K.EST_SCOPE_DENTRO, ''):
        report['warnings'].append('W4: Scope (objetivos dentro) no definido')

    # W5: Estrategias excluidas no documentadas
    excl_count = sum(1 for k in [K.EST_EXCLUIDA_01, K.EST_EXCLUIDA_02] if data.get(k, ''))
    if excl_count == 0 and alt_count > 1:
        report['warnings'].append('W5: Estrategias no seleccionadas sin documentar exclusion')

    # W6: Pocos resultados en logica de intervencion
    if 0 < r_count < 2:
        report['warnings'].append(f'W6: Solo {r_count} resultado(s) en logica de intervencion (ideal: 2-5)')

    # W7: Supuestos de logica vacios
    if not data.get(K.EST_LOGICA_SUPUESTOS, ''):
        report['warnings'].append('W7: Supuestos iniciales de logica de intervencion no identificados')

    # ── PASSED ──
    if not report['blocking_errors']:
        report['passed'].append(
            f'Estructura completa: {cl_count} clusters, {alt_count} alternativas, '
            f'{r_count} resultados'
        )
        if not any('W1' in w for w in report['warnings']):
            report['passed'].append('Analisis de sensibilidad realizado')
        if not any('W2' in w or 'W3' in w for w in report['warnings']):
            report['passed'].append('Riesgos y supuestos identificados')

    return report
