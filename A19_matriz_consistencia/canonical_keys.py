"""Claves canonicas del Agente A06 — Matriz de Consistencia."""


class K:
    MC_PP_GRAL = 'MC_PP_GRAL'
    MC_PP_OE_01 = 'MC_PP_OE_01'
    MC_PP_OE_02 = 'MC_PP_OE_02'
    MC_PP_OE_03 = 'MC_PP_OE_03'
    MC_PP_OE_04 = 'MC_PP_OE_04'
    MC_PP_OE_05 = 'MC_PP_OE_05'
    MC_HG = 'MC_HG'
    MC_HE_01 = 'MC_HE_01'
    MC_HE_02 = 'MC_HE_02'
    MC_HE_03 = 'MC_HE_03'
    MC_HE_04 = 'MC_HE_04'
    MC_HE_05 = 'MC_HE_05'

    ALL_KEYS = [
        MC_PP_GRAL,
        MC_PP_OE_01, MC_PP_OE_02, MC_PP_OE_03, MC_PP_OE_04, MC_PP_OE_05,
        MC_HG,
        MC_HE_01, MC_HE_02, MC_HE_03, MC_HE_04, MC_HE_05,
    ]

    REQUIRES = ['OBJ_OG', 'OBJ_OE_01', 'PROB_001']

    REQUIRES_SEMANTIC = [
        {'necesita': 'Objetivo general del proyecto', 'descripcion': 'Objetivo general: cambio positivo de largo plazo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OG'},
        {'necesita': 'Primer objetivo especifico', 'descripcion': 'Objetivo especifico 01 del proyecto', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OE_01'},
        {'necesita': 'Problema central del proyecto', 'descripcion': 'Enunciado del problema central como estado negativo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'PROB_001'},
    ]

    METADATA = {
        'MC_PP_GRAL': {'descripcion': 'Pregunta de investigacion general derivada del objetivo general', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_PP_OE_01': {'descripcion': 'Pregunta de investigacion especifica derivada del OE 01', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_PP_OE_02': {'descripcion': 'Pregunta de investigacion especifica derivada del OE 02', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_PP_OE_03': {'descripcion': 'Pregunta de investigacion especifica derivada del OE 03', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_PP_OE_04': {'descripcion': 'Pregunta de investigacion especifica derivada del OE 04', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_PP_OE_05': {'descripcion': 'Pregunta de investigacion especifica derivada del OE 05', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_HG': {'descripcion': 'Hipotesis general de la investigacion derivada del objetivo general', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_HE_01': {'descripcion': 'Hipotesis especifica 01 derivada del OE 01', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_HE_02': {'descripcion': 'Hipotesis especifica 02 derivada del OE 02', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_HE_03': {'descripcion': 'Hipotesis especifica 03 derivada del OE 03', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_HE_04': {'descripcion': 'Hipotesis especifica 04 derivada del OE 04', 'tipo': 'texto_corto', 'inmutable': True},
        'MC_HE_05': {'descripcion': 'Hipotesis especifica 05 derivada del OE 05', 'tipo': 'texto_corto', 'inmutable': True},
    }
