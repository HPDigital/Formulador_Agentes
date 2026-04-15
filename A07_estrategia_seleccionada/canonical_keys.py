"""Claves canonicas del Agente A05b — Estrategia Seleccionada.

Analisis y seleccion de estrategias de intervencion a partir del arbol
de objetivos (A05). Produce clusters, matriz multicriterio, estrategia
seleccionada con justificacion, scope y borrador de logica de intervencion.
"""


class K:
    # ── Clusters identificados ──
    EST_CLUSTER_01 = 'EST_CLUSTER_01'
    EST_CLUSTER_02 = 'EST_CLUSTER_02'
    EST_CLUSTER_03 = 'EST_CLUSTER_03'
    EST_CLUSTER_04 = 'EST_CLUSTER_04'
    EST_CLUSTER_05 = 'EST_CLUSTER_05'

    # ── Estrategias alternativas ──
    EST_ALTERNATIVA_01 = 'EST_ALTERNATIVA_01'
    EST_ALTERNATIVA_02 = 'EST_ALTERNATIVA_02'
    EST_ALTERNATIVA_03 = 'EST_ALTERNATIVA_03'

    # ── Matriz multicriterio ──
    EST_MATRIZ_CRITERIOS = 'EST_MATRIZ_CRITERIOS'
    EST_MATRIZ_EVALUACION = 'EST_MATRIZ_EVALUACION'
    EST_MATRIZ_RANKING = 'EST_MATRIZ_RANKING'
    EST_SENSIBILIDAD = 'EST_SENSIBILIDAD'

    # ── Estrategia seleccionada ──
    EST_SELECCIONADA_ID = 'EST_SELECCIONADA_ID'
    EST_SELECCIONADA_NOMBRE = 'EST_SELECCIONADA_NOMBRE'
    EST_SELECCIONADA_RESUMEN = 'EST_SELECCIONADA_RESUMEN'
    EST_SELECCIONADA_JUSTIFICACION = 'EST_SELECCIONADA_JUST'
    EST_RIESGOS = 'EST_RIESGOS'
    EST_SUPUESTOS = 'EST_SUPUESTOS'

    # ── Scope (alcance) ──
    EST_SCOPE_DENTRO = 'EST_SCOPE_DENTRO'
    EST_SCOPE_FUERA = 'EST_SCOPE_FUERA'
    EST_SCOPE_SUPUESTOS = 'EST_SCOPE_SUPUESTOS'

    # ── Estrategias no seleccionadas (registro) ──
    EST_EXCLUIDA_01 = 'EST_EXCLUIDA_01'
    EST_EXCLUIDA_02 = 'EST_EXCLUIDA_02'

    # ── Borrador de logica de intervencion ──
    EST_LOGICA_OG = 'EST_LOGICA_OG'
    EST_LOGICA_OE = 'EST_LOGICA_OE'
    EST_LOGICA_R1 = 'EST_LOGICA_R1'
    EST_LOGICA_R2 = 'EST_LOGICA_R2'
    EST_LOGICA_R3 = 'EST_LOGICA_R3'
    EST_LOGICA_R4 = 'EST_LOGICA_R4'
    EST_LOGICA_R5 = 'EST_LOGICA_R5'
    EST_LOGICA_SUPUESTOS = 'EST_LOGICA_SUPUESTOS'

    # ── Agregaciones ──
    CLUSTER_KEYS = [
        EST_CLUSTER_01, EST_CLUSTER_02, EST_CLUSTER_03,
        EST_CLUSTER_04, EST_CLUSTER_05,
    ]

    ALTERNATIVAS_KEYS = [
        EST_ALTERNATIVA_01, EST_ALTERNATIVA_02, EST_ALTERNATIVA_03,
    ]

    MATRIZ_KEYS = [
        EST_MATRIZ_CRITERIOS, EST_MATRIZ_EVALUACION,
        EST_MATRIZ_RANKING, EST_SENSIBILIDAD,
    ]

    SELECCION_KEYS = [
        EST_SELECCIONADA_ID, EST_SELECCIONADA_NOMBRE,
        EST_SELECCIONADA_RESUMEN, EST_SELECCIONADA_JUSTIFICACION,
        EST_RIESGOS, EST_SUPUESTOS,
    ]

    SCOPE_KEYS = [
        EST_SCOPE_DENTRO, EST_SCOPE_FUERA, EST_SCOPE_SUPUESTOS,
        EST_EXCLUIDA_01, EST_EXCLUIDA_02,
    ]

    LOGICA_KEYS = [
        EST_LOGICA_OG, EST_LOGICA_OE,
        EST_LOGICA_R1, EST_LOGICA_R2, EST_LOGICA_R3,
        EST_LOGICA_R4, EST_LOGICA_R5,
        EST_LOGICA_SUPUESTOS,
    ]

    ALL_KEYS = (CLUSTER_KEYS + ALTERNATIVAS_KEYS + MATRIZ_KEYS +
                SELECCION_KEYS + SCOPE_KEYS + LOGICA_KEYS)

    # Requiere el arbol de objetivos completo de A05
    REQUIRES = []

    OPTIONAL = [
        'CONV_013', 'CONV_016', 'PROY_005', 'DEL_005', 'DEL_007', 'DEL_008',
        'ONG_RAZON_SOCIAL', 'ONG_EXPERIENCIA',
        'PROB_PC', 'PROB_PC_AMPLIADO',
    ]

    REQUIRES_SEMANTIC = [
        {'necesita': 'Objetivo central del arbol de objetivos', 'descripcion': 'Inversion positiva del problema central', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_001'},
        {'necesita': 'Medios directos del arbol de objetivos', 'descripcion': '5 medios directos (inversiones de causas directas)', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['OBJ_MD_01', 'OBJ_MD_02', 'OBJ_MD_03', 'OBJ_MD_04', 'OBJ_MD_05']},
        {'necesita': 'Medios indirectos del arbol de objetivos', 'descripcion': '5 medios indirectos (inversiones de causas estructurales)', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['OBJ_MI_01', 'OBJ_MI_02', 'OBJ_MI_03', 'OBJ_MI_04', 'OBJ_MI_05']},
        {'necesita': 'Fines directos del arbol', 'descripcion': '5 fines directos (inversiones de consecuencias directas)', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['OBJ_FD_01', 'OBJ_FD_02', 'OBJ_FD_03', 'OBJ_FD_04', 'OBJ_FD_05']},
        {'necesita': 'Fines indirectos del arbol', 'descripcion': '5 fines indirectos (inversiones de consecuencias sistemicas)', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['OBJ_FI_01', 'OBJ_FI_02', 'OBJ_FI_03', 'OBJ_FI_04', 'OBJ_FI_05']},
        {'necesita': 'Problema central del proyecto', 'descripcion': 'Enunciado del problema central', 'tipo': 'texto_corto', 'obligatorio': False, 'codigo_preferido': 'PROB_PC'},
    ]

    METADATA = {
        'EST_CLUSTER_01': {'descripcion': 'Primer cluster tematico de medios agrupados del arbol de objetivos', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_CLUSTER_02': {'descripcion': 'Segundo cluster tematico de medios agrupados', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_CLUSTER_03': {'descripcion': 'Tercer cluster tematico de medios agrupados', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_CLUSTER_04': {'descripcion': 'Cuarto cluster tematico de medios agrupados', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_CLUSTER_05': {'descripcion': 'Quinto cluster tematico de medios agrupados', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_ALTERNATIVA_01': {'descripcion': 'Primera alternativa de intervencion formulada a partir de clusters', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_ALTERNATIVA_02': {'descripcion': 'Segunda alternativa de intervencion', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_ALTERNATIVA_03': {'descripcion': 'Tercera alternativa de intervencion', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_MATRIZ_CRITERIOS': {'descripcion': 'Criterios de evaluacion multicriterio para comparar alternativas', 'tipo': 'tabla_json', 'inmutable': True},
        'EST_MATRIZ_EVALUACION': {'descripcion': 'Matriz de evaluacion multicriterio con puntajes por alternativa', 'tipo': 'tabla_json', 'inmutable': True},
        'EST_MATRIZ_RANKING': {'descripcion': 'Ranking final de alternativas por puntaje multicriterio', 'tipo': 'tabla_json', 'inmutable': True},
        'EST_SENSIBILIDAD': {'descripcion': 'Analisis de sensibilidad: robustez del ranking ante cambios en pesos', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_SELECCIONADA_ID': {'descripcion': 'Identificador de la estrategia seleccionada como optima', 'tipo': 'dato_directo', 'inmutable': True},
        'EST_SELECCIONADA_NOMBRE': {'descripcion': 'Nombre descriptivo de la estrategia de intervencion seleccionada', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_SELECCIONADA_RESUMEN': {'descripcion': 'Resumen ejecutivo de la estrategia seleccionada, 100-150 palabras', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_SELECCIONADA_JUST': {'descripcion': 'Justificacion tecnica de por que se selecciono esta estrategia', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_RIESGOS': {'descripcion': 'Riesgos principales de la implementacion de la estrategia seleccionada', 'tipo': 'lista_textos', 'inmutable': True},
        'EST_SUPUESTOS': {'descripcion': 'Supuestos criticos para el exito de la estrategia seleccionada', 'tipo': 'lista_textos', 'inmutable': True},
        'EST_SCOPE_DENTRO': {'descripcion': 'Elementos dentro del alcance de la estrategia seleccionada', 'tipo': 'lista_textos', 'inmutable': True},
        'EST_SCOPE_FUERA': {'descripcion': 'Elementos fuera del alcance de la estrategia seleccionada', 'tipo': 'lista_textos', 'inmutable': True},
        'EST_SCOPE_SUPUESTOS': {'descripcion': 'Supuestos sobre el alcance y limites de la intervencion', 'tipo': 'lista_textos', 'inmutable': True},
        'EST_EXCLUIDA_01': {'descripcion': 'Primera alternativa descartada con justificacion', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_EXCLUIDA_02': {'descripcion': 'Segunda alternativa descartada con justificacion', 'tipo': 'texto_largo', 'inmutable': True},
        'EST_LOGICA_OG': {'descripcion': 'Borrador del objetivo general de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_OE': {'descripcion': 'Borrador del objetivo especifico de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_R1': {'descripcion': 'Resultado esperado 1 de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_R2': {'descripcion': 'Resultado esperado 2 de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_R3': {'descripcion': 'Resultado esperado 3 de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_R4': {'descripcion': 'Resultado esperado 4 de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_R5': {'descripcion': 'Resultado esperado 5 de la logica de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'EST_LOGICA_SUPUESTOS': {'descripcion': 'Supuestos de la logica de intervencion', 'tipo': 'lista_textos', 'inmutable': True},
    }
