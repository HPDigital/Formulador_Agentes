"""Claves canonicas del Agente A05 — Arbol de Objetivos.

Arquitectura de 3 pasos:
  Paso 1: Inversion del arbol (medios, fines, objetivo central)
  Paso 2: Analisis de alternativas y seleccion de estrategia
  Paso 3: Formulacion OG/OEs + supuestos + temas transversales
"""


class K:
    # ── Paso 1: Inversion del arbol ──
    OBJ_CENTRAL = 'OBJ_001'

    # Medios directos (inversion de causas directas)
    OBJ_MD_01 = 'OBJ_MD_01'
    OBJ_MD_02 = 'OBJ_MD_02'
    OBJ_MD_03 = 'OBJ_MD_03'
    OBJ_MD_04 = 'OBJ_MD_04'
    OBJ_MD_05 = 'OBJ_MD_05'

    # Medios indirectos (inversion de causas estructurales)
    OBJ_MI_01 = 'OBJ_MI_01'
    OBJ_MI_02 = 'OBJ_MI_02'
    OBJ_MI_03 = 'OBJ_MI_03'
    OBJ_MI_04 = 'OBJ_MI_04'
    OBJ_MI_05 = 'OBJ_MI_05'

    # Fines directos (inversion de consecuencias directas)
    OBJ_FD_01 = 'OBJ_FD_01'
    OBJ_FD_02 = 'OBJ_FD_02'
    OBJ_FD_03 = 'OBJ_FD_03'
    OBJ_FD_04 = 'OBJ_FD_04'
    OBJ_FD_05 = 'OBJ_FD_05'

    # Fines indirectos (inversion de consecuencias sistemicas)
    OBJ_FI_01 = 'OBJ_FI_01'
    OBJ_FI_02 = 'OBJ_FI_02'
    OBJ_FI_03 = 'OBJ_FI_03'
    OBJ_FI_04 = 'OBJ_FI_04'
    OBJ_FI_05 = 'OBJ_FI_05'

    # ── Paso 1b: Validacion logica ──
    OBJ_VALIDACION_MEDIOS_FINES = 'OBJ_VALIDACION_MF'
    OBJ_SUFICIENCIA_EVAL = 'OBJ_SUFICIENCIA_EVAL'

    # ── Paso 2: Analisis de alternativas ──
    OBJ_ESTRATEGIA_01 = 'OBJ_ESTRATEGIA_01'
    OBJ_ESTRATEGIA_02 = 'OBJ_ESTRATEGIA_02'
    OBJ_ESTRATEGIA_03 = 'OBJ_ESTRATEGIA_03'
    OBJ_ESTRATEGIA_SEL = 'OBJ_ESTRATEGIA_SEL'
    OBJ_ESTRATEGIA_JUSTIFICACION = 'OBJ_ESTRATEGIA_JUST'

    # ── Paso 3: Formulacion OG/OEs ──
    OBJ_OG = 'OBJ_OG'
    OBJ_OE_01 = 'OBJ_OE_01'
    OBJ_OE_02 = 'OBJ_OE_02'
    OBJ_OE_03 = 'OBJ_OE_03'
    OBJ_OE_04 = 'OBJ_OE_04'
    OBJ_OE_05 = 'OBJ_OE_05'

    # Trazabilidad OE → MD
    OBJ_TRAZA_OE_01 = 'OBJ_TRAZA_OE_01'
    OBJ_TRAZA_OE_02 = 'OBJ_TRAZA_OE_02'
    OBJ_TRAZA_OE_03 = 'OBJ_TRAZA_OE_03'
    OBJ_TRAZA_OE_04 = 'OBJ_TRAZA_OE_04'
    OBJ_TRAZA_OE_05 = 'OBJ_TRAZA_OE_05'

    # ── Paso 3b: Supuestos y exclusiones ──
    OBJ_SUPUESTO_01 = 'OBJ_SUPUESTO_01'
    OBJ_SUPUESTO_02 = 'OBJ_SUPUESTO_02'
    OBJ_SUPUESTO_03 = 'OBJ_SUPUESTO_03'
    OBJ_SUPUESTO_04 = 'OBJ_SUPUESTO_04'
    OBJ_SUPUESTO_05 = 'OBJ_SUPUESTO_05'

    OBJ_EXCLUIDO_01 = 'OBJ_EXCLUIDO_01'
    OBJ_EXCLUIDO_02 = 'OBJ_EXCLUIDO_02'
    OBJ_EXCLUIDO_03 = 'OBJ_EXCLUIDO_03'

    # ── Paso 3c: Temas transversales ──
    OBJ_TRANSVERSAL_GENERO = 'OBJ_TRANSV_GENERO'
    OBJ_TRANSVERSAL_AMBIENTE = 'OBJ_TRANSV_AMBIENTE'
    OBJ_TRANSVERSAL_INCLUSION = 'OBJ_TRANSV_INCLUSION'

    # ── Agregaciones ──
    PASO1_KEYS = [
        OBJ_CENTRAL,
        OBJ_MD_01, OBJ_MD_02, OBJ_MD_03, OBJ_MD_04, OBJ_MD_05,
        OBJ_MI_01, OBJ_MI_02, OBJ_MI_03, OBJ_MI_04, OBJ_MI_05,
        OBJ_FD_01, OBJ_FD_02, OBJ_FD_03, OBJ_FD_04, OBJ_FD_05,
        OBJ_FI_01, OBJ_FI_02, OBJ_FI_03, OBJ_FI_04, OBJ_FI_05,
        OBJ_VALIDACION_MEDIOS_FINES, OBJ_SUFICIENCIA_EVAL,
    ]

    PASO2_KEYS = [
        OBJ_ESTRATEGIA_01, OBJ_ESTRATEGIA_02, OBJ_ESTRATEGIA_03,
        OBJ_ESTRATEGIA_SEL, OBJ_ESTRATEGIA_JUSTIFICACION,
    ]

    PASO3_KEYS = [
        OBJ_OG, OBJ_OE_01, OBJ_OE_02, OBJ_OE_03, OBJ_OE_04, OBJ_OE_05,
        OBJ_TRAZA_OE_01, OBJ_TRAZA_OE_02, OBJ_TRAZA_OE_03,
        OBJ_TRAZA_OE_04, OBJ_TRAZA_OE_05,
        OBJ_SUPUESTO_01, OBJ_SUPUESTO_02, OBJ_SUPUESTO_03,
        OBJ_SUPUESTO_04, OBJ_SUPUESTO_05,
        OBJ_EXCLUIDO_01, OBJ_EXCLUIDO_02, OBJ_EXCLUIDO_03,
        OBJ_TRANSVERSAL_GENERO, OBJ_TRANSVERSAL_AMBIENTE,
        OBJ_TRANSVERSAL_INCLUSION,
    ]

    ALL_KEYS = PASO1_KEYS + PASO2_KEYS + PASO3_KEYS

    REQUIRES = []

    OPTIONAL = ['CONV_013', 'CONV_016', 'DEL_005', 'DEL_007', 'DEL_008', 'PROY_005']

    REQUIRES_SEMANTIC = [
        {'necesita': 'Problema central del proyecto', 'descripcion': 'Enunciado del problema central en 25-40 palabras como estado negativo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'PROB_PC'},
        {'necesita': 'Problema central ampliado', 'descripcion': 'Version ampliada del problema central con cifras, 60-100 palabras', 'tipo': 'texto_largo', 'obligatorio': True, 'codigo_preferido': 'PROB_PC_AMPLIADO'},
        {'necesita': 'Causas directas del problema', 'descripcion': '5 causas directas del problema central, estado negativo, max 15 palabras c/u', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['PROB_CD_01', 'PROB_CD_02', 'PROB_CD_03', 'PROB_CD_04', 'PROB_CD_05']},
        {'necesita': 'Causas estructurales del problema', 'descripcion': '5 causas estructurales (raices profundas) vinculadas a causas directas', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['PROB_CE_01', 'PROB_CE_02', 'PROB_CE_03', 'PROB_CE_04', 'PROB_CE_05']},
        {'necesita': 'Consecuencias directas del problema', 'descripcion': '5 consecuencias directas (efectos inmediatos) del problema central', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['PROB_CSD_01', 'PROB_CSD_02', 'PROB_CSD_03', 'PROB_CSD_04', 'PROB_CSD_05']},
        {'necesita': 'Consecuencias sistemicas del problema', 'descripcion': '5 consecuencias sistemicas de largo plazo del problema', 'tipo': 'lista_textos', 'cantidad': 5, 'obligatorio': True, 'codigo_preferido': ['PROB_CSI_01', 'PROB_CSI_02', 'PROB_CSI_03', 'PROB_CSI_04', 'PROB_CSI_05']},
        {'necesita': 'Sectores prioritarios de la convocatoria', 'descripcion': 'Sectores tematicos priorizados por el financiador', 'tipo': 'lista_textos', 'obligatorio': False, 'codigo_preferido': 'CONV_013'},
        {'necesita': 'Pais de ejecucion', 'descripcion': 'Pais principal del proyecto', 'tipo': 'dato_directo', 'obligatorio': False, 'codigo_preferido': 'PROY_005'},
    ]

    METADATA = {
        'OBJ_001': {'descripcion': 'Objetivo central del arbol de objetivos, inversion positiva del problema central', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MD_01': {'descripcion': 'Primer medio directo: inversion positiva de la causa directa 01', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MD_02': {'descripcion': 'Segundo medio directo: inversion positiva de la causa directa 02', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MD_03': {'descripcion': 'Tercer medio directo: inversion positiva de la causa directa 03', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MD_04': {'descripcion': 'Cuarto medio directo: inversion positiva de la causa directa 04', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MD_05': {'descripcion': 'Quinto medio directo: inversion positiva de la causa directa 05', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MI_01': {'descripcion': 'Primer medio indirecto: inversion positiva de la causa estructural 01', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MI_02': {'descripcion': 'Segundo medio indirecto: inversion positiva de la causa estructural 02', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MI_03': {'descripcion': 'Tercer medio indirecto: inversion positiva de la causa estructural 03', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MI_04': {'descripcion': 'Cuarto medio indirecto: inversion positiva de la causa estructural 04', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_MI_05': {'descripcion': 'Quinto medio indirecto: inversion positiva de la causa estructural 05', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FD_01': {'descripcion': 'Primer fin directo: inversion positiva de la consecuencia directa 01', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FD_02': {'descripcion': 'Segundo fin directo: inversion positiva de la consecuencia directa 02', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FD_03': {'descripcion': 'Tercer fin directo: inversion positiva de la consecuencia directa 03', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FD_04': {'descripcion': 'Cuarto fin directo: inversion positiva de la consecuencia directa 04', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FD_05': {'descripcion': 'Quinto fin directo: inversion positiva de la consecuencia directa 05', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FI_01': {'descripcion': 'Primer fin indirecto: inversion positiva de la consecuencia sistemica 01', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FI_02': {'descripcion': 'Segundo fin indirecto: inversion positiva de la consecuencia sistemica 02', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FI_03': {'descripcion': 'Tercer fin indirecto: inversion positiva de la consecuencia sistemica 03', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FI_04': {'descripcion': 'Cuarto fin indirecto: inversion positiva de la consecuencia sistemica 04', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_FI_05': {'descripcion': 'Quinto fin indirecto: inversion positiva de la consecuencia sistemica 05', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_VALIDACION_MF': {'descripcion': 'Resultado de la validacion de coherencia medios-fines del arbol de objetivos', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_SUFICIENCIA_EVAL': {'descripcion': 'Evaluacion de suficiencia: los medios alcanzan para lograr el objetivo', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_ESTRATEGIA_01': {'descripcion': 'Primera estrategia alternativa de intervencion identificada', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_ESTRATEGIA_02': {'descripcion': 'Segunda estrategia alternativa de intervencion', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_ESTRATEGIA_03': {'descripcion': 'Tercera estrategia alternativa de intervencion', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_ESTRATEGIA_SEL': {'descripcion': 'Identificador de la estrategia seleccionada como optima', 'tipo': 'dato_directo', 'inmutable': True},
        'OBJ_ESTRATEGIA_JUST': {'descripcion': 'Justificacion tecnica de la seleccion de la estrategia optima', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_OG': {'descripcion': 'Objetivo general del proyecto: cambio positivo de largo plazo al que contribuye', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_OE_01': {'descripcion': 'Primer objetivo especifico del proyecto vinculado al objetivo general', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_OE_02': {'descripcion': 'Segundo objetivo especifico del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_OE_03': {'descripcion': 'Tercer objetivo especifico del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_OE_04': {'descripcion': 'Cuarto objetivo especifico del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_OE_05': {'descripcion': 'Quinto objetivo especifico del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_TRAZA_OE_01': {'descripcion': 'Trazabilidad del OE 01 hacia medios del arbol de objetivos', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_TRAZA_OE_02': {'descripcion': 'Trazabilidad del OE 02 hacia medios del arbol', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_TRAZA_OE_03': {'descripcion': 'Trazabilidad del OE 03 hacia medios del arbol', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_TRAZA_OE_04': {'descripcion': 'Trazabilidad del OE 04 hacia medios del arbol', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_TRAZA_OE_05': {'descripcion': 'Trazabilidad del OE 05 hacia medios del arbol', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_SUPUESTO_01': {'descripcion': 'Primer supuesto critico: condicion externa necesaria para el OE 01', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_SUPUESTO_02': {'descripcion': 'Segundo supuesto critico para el OE 02', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_SUPUESTO_03': {'descripcion': 'Tercer supuesto critico para el OE 03', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_SUPUESTO_04': {'descripcion': 'Cuarto supuesto critico para el OE 04', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_SUPUESTO_05': {'descripcion': 'Quinto supuesto critico para el OE 05', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_EXCLUIDO_01': {'descripcion': 'Primer medio excluido del alcance con justificacion', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_EXCLUIDO_02': {'descripcion': 'Segundo medio excluido del alcance con justificacion', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_EXCLUIDO_03': {'descripcion': 'Tercer medio excluido del alcance con justificacion', 'tipo': 'texto_corto', 'inmutable': True},
        'OBJ_TRANSV_GENERO': {'descripcion': 'Enfoque transversal de genero aplicado a los objetivos del proyecto', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_TRANSV_AMBIENTE': {'descripcion': 'Enfoque transversal ambiental aplicado a los objetivos del proyecto', 'tipo': 'texto_largo', 'inmutable': True},
        'OBJ_TRANSV_INCLUSION': {'descripcion': 'Enfoque transversal de inclusion social aplicado a los objetivos', 'tipo': 'texto_largo', 'inmutable': True},
    }

    ACTIVITY_VERBS = [
        'implementar', 'construir', 'ejecutar', 'realizar',
        'capacitar', 'instalar', 'desarrollar',
    ]

    CHANGE_VERBS = [
        'reducir', 'incrementar', 'aumentar', 'disminuir',
        'ampliar', 'mejorar', 'fortalecer', 'promover',
    ]
