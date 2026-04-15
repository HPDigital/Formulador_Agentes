"""Claves canonicas del Agente A06 — Analisis de Actores."""


class K:
    # Claves de salida AMPLIADAS (7 claves)
    ACT_LISTA = 'ACT_LISTA'           # list[dict] — lista completa de actores con todas las dimensiones
    ACT_MAPA_PI = 'ACT_MAPA_PI'       # dict — mapa poder-interes por cuadrante
    ACT_RELACIONES = 'ACT_RELACIONES'  # list[dict] — relaciones inter-actores par-a-par
    ACT_VINC_OE = 'ACT_VINC_OE'       # dict — mapeo OE a actores vinculados
    ACT_RIESGOS = 'ACT_RIESGOS'       # list[dict] — riesgos de conflicto entre actores
    ACT_SUPUESTOS = 'ACT_SUPUESTOS'   # list[dict] — supuestos candidatos para el ML
    ACT_NARRATIVA = 'ACT_NARRATIVA'   # str — texto narrativo completo para el documento

    ALL_KEYS = [ACT_LISTA, ACT_MAPA_PI, ACT_RELACIONES, ACT_VINC_OE,
                ACT_RIESGOS, ACT_SUPUESTOS, ACT_NARRATIVA]

    # Requires — claves upstream obligatorias (A01, A03, A04, A05)
    REQUIRES = []

    # Optional — claves que enriquecen el analisis si estan disponibles
    OPTIONAL = [
        'DEL_008', 'DEL_014', 'DEL_015',
        'PROY_006', 'PROY_007',
        'PROB_PC_AMPLIADO',
        'PROB_CD_01', 'PROB_CD_02', 'PROB_CD_03', 'PROB_CD_04', 'PROB_CD_05',
        'PROB_CE_01', 'PROB_CE_02', 'PROB_CE_03', 'PROB_CE_04', 'PROB_CE_05',
        'PROB_CSD_01', 'PROB_CSD_02', 'PROB_CSD_03', 'PROB_CSD_04', 'PROB_CSD_05',
        'PROB_CSI_01', 'PROB_CSI_02', 'PROB_CSI_03', 'PROB_CSI_04', 'PROB_CSI_05',
        'OBJ_OE_02', 'OBJ_OE_03', 'OBJ_OE_04', 'OBJ_OE_05',
        'OBJ_MD_01', 'OBJ_MD_02', 'OBJ_MD_03', 'OBJ_MD_04', 'OBJ_MD_05',
        'OBJ_SUPUESTO_01', 'OBJ_SUPUESTO_02', 'OBJ_SUPUESTO_03',
        'OBJ_TRAZA_OE_01', 'OBJ_TRAZA_OE_02', 'OBJ_TRAZA_OE_03',
        'ONG_001', 'ONG_002',
        'PROY_001',
    ]

    REQUIRES_SEMANTIC = [
        {'necesita': 'Zona del area de intervencion', 'descripcion': 'Zona o comunidades del area', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'DEL_005'},
        {'necesita': 'Poblacion del area', 'descripcion': 'Numero de habitantes del area de intervencion', 'tipo': 'numero', 'obligatorio': True, 'codigo_preferido': 'DEL_007'},
        {'necesita': 'Problema central del proyecto', 'descripcion': 'Enunciado del problema central como estado negativo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'PROB_PC'},
        {'necesita': 'Objetivo general', 'descripcion': 'Objetivo general del proyecto', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OG'},
        {'necesita': 'Primer objetivo especifico', 'descripcion': 'OE 01 del proyecto', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OE_01'},
        {'necesita': 'Pais de ejecucion', 'descripcion': 'Pais donde se ejecuta el proyecto', 'tipo': 'dato_directo', 'obligatorio': True, 'codigo_preferido': 'PROY_005'},
        {'necesita': 'Nombre de la ONG', 'descripcion': 'Razon social de la ONG solicitante', 'tipo': 'dato_directo', 'obligatorio': False, 'codigo_preferido': 'ONG_001'},
        {'necesita': 'Nombre del proyecto', 'descripcion': 'Nombre oficial del proyecto', 'tipo': 'dato_directo', 'obligatorio': False, 'codigo_preferido': 'PROY_001'},
    ]

    METADATA = {
        'ACT_LISTA': {'descripcion': 'Lista de actores clave con nombre, tipo, rol e interes en el proyecto', 'tipo': 'tabla_json', 'inmutable': True},
        'ACT_MAPA_PI': {'descripcion': 'Mapa de poder-interes de actores con cuadrantes estrategicos', 'tipo': 'tabla_json', 'inmutable': True},
        'ACT_RELACIONES': {'descripcion': 'Mapa de relaciones entre actores: alianzas, conflictos, dependencias', 'tipo': 'tabla_json', 'inmutable': True},
        'ACT_VINC_OE': {'descripcion': 'Vinculacion de cada actor con objetivos especificos del proyecto', 'tipo': 'tabla_json', 'inmutable': True},
        'ACT_RIESGOS': {'descripcion': 'Riesgos de conflicto o resistencia de actores', 'tipo': 'lista_textos', 'inmutable': True},
        'ACT_SUPUESTOS': {'descripcion': 'Supuestos sobre comportamiento y cooperacion de actores', 'tipo': 'lista_textos', 'inmutable': True},
        'ACT_NARRATIVA': {'descripcion': 'Texto narrativo del analisis de actores para el documento', 'tipo': 'texto_largo', 'inmutable': True},
    }
