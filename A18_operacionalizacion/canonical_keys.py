"""Claves canonicas del Agente A07 — Operacionalizacion de Variables."""


class K:
    VAR_VD = 'VAR_VD'
    VAR_VI_01 = 'VAR_VI_01'
    VAR_VI_02 = 'VAR_VI_02'
    VAR_VI_03 = 'VAR_VI_03'
    VAR_VI_04 = 'VAR_VI_04'
    VAR_VI_05 = 'VAR_VI_05'
    VAR_DIM_VI_01 = 'VAR_DIM_VI_01'
    VAR_DIM_VI_02 = 'VAR_DIM_VI_02'
    VAR_DIM_VI_03 = 'VAR_DIM_VI_03'
    VAR_DIM_VI_04 = 'VAR_DIM_VI_04'
    VAR_DIM_VI_05 = 'VAR_DIM_VI_05'

    ALL_KEYS = [
        VAR_VD,
        VAR_VI_01, VAR_VI_02, VAR_VI_03, VAR_VI_04, VAR_VI_05,
        VAR_DIM_VI_01, VAR_DIM_VI_02, VAR_DIM_VI_03, VAR_DIM_VI_04, VAR_DIM_VI_05,
    ]

    REQUIRES = ['OBJ_OG', 'OBJ_OE_01', 'MC_HG', 'MC_HE_01', 'PROB_001']

    REQUIRES_SEMANTIC = [
        {'necesita': 'Objetivo general del proyecto', 'descripcion': 'Objetivo general: cambio positivo de largo plazo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OG'},
        {'necesita': 'Primer objetivo especifico', 'descripcion': 'Objetivo especifico 01 del proyecto', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OE_01'},
        {'necesita': 'Hipotesis general de investigacion', 'descripcion': 'Hipotesis general derivada del objetivo general', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'MC_HG'},
        {'necesita': 'Primera hipotesis especifica', 'descripcion': 'Hipotesis especifica 01 de la investigacion', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'MC_HE_01'},
        {'necesita': 'Problema central del proyecto', 'descripcion': 'Enunciado del problema central como estado negativo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'PROB_001'},
    ]

    METADATA = {
        'VAR_VD': {'descripcion': 'Variable dependiente de la investigacion derivada del objetivo general', 'tipo': 'texto_largo', 'inmutable': True},
        'VAR_VI_01': {'descripcion': 'Primera variable independiente derivada del objetivo especifico 01', 'tipo': 'texto_largo', 'inmutable': True},
        'VAR_VI_02': {'descripcion': 'Segunda variable independiente derivada del objetivo especifico 02', 'tipo': 'texto_largo', 'inmutable': True},
        'VAR_VI_03': {'descripcion': 'Tercera variable independiente derivada del objetivo especifico 03', 'tipo': 'texto_largo', 'inmutable': True},
        'VAR_VI_04': {'descripcion': 'Cuarta variable independiente derivada del objetivo especifico 04', 'tipo': 'texto_largo', 'inmutable': True},
        'VAR_VI_05': {'descripcion': 'Quinta variable independiente derivada del objetivo especifico 05', 'tipo': 'texto_largo', 'inmutable': True},
        'VAR_DIM_VI_01': {'descripcion': 'Dimensiones, indicadores y escalas de medicion de la variable independiente 01', 'tipo': 'tabla_json', 'inmutable': True},
        'VAR_DIM_VI_02': {'descripcion': 'Dimensiones, indicadores y escalas de medicion de la variable independiente 02', 'tipo': 'tabla_json', 'inmutable': True},
        'VAR_DIM_VI_03': {'descripcion': 'Dimensiones, indicadores y escalas de medicion de la variable independiente 03', 'tipo': 'tabla_json', 'inmutable': True},
        'VAR_DIM_VI_04': {'descripcion': 'Dimensiones, indicadores y escalas de medicion de la variable independiente 04', 'tipo': 'tabla_json', 'inmutable': True},
        'VAR_DIM_VI_05': {'descripcion': 'Dimensiones, indicadores y escalas de medicion de la variable independiente 05', 'tipo': 'tabla_json', 'inmutable': True},
    }
