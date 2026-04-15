"""Claves canonicas del Agente A08 — Marco Teorico y Acciones."""


class K:
    MT_ACCIONES_OE_01 = 'MT_ACT_OE_01'
    MT_ACCIONES_OE_02 = 'MT_ACT_OE_02'
    MT_ACCIONES_OE_03 = 'MT_ACT_OE_03'
    MT_ACCIONES_OE_04 = 'MT_ACT_OE_04'
    MT_ACCIONES_OE_05 = 'MT_ACT_OE_05'
    MT_REFERENCIAS = 'MT_REFERENCIAS'
    MT_COSTO_TOTAL = 'MT_COSTO_TOTAL'
    MT_VIABLE = 'MT_VIABLE'

    ALL_KEYS = [
        MT_ACCIONES_OE_01, MT_ACCIONES_OE_02, MT_ACCIONES_OE_03,
        MT_ACCIONES_OE_04, MT_ACCIONES_OE_05,
        MT_REFERENCIAS, MT_COSTO_TOTAL, MT_VIABLE,
    ]

    REQUIRES = ['OBJ_OE_01', 'VAR_VI_01', 'PROY_003', 'PROY_004']

    OPTIONAL = ['CONV_013', 'CONV_016', 'CONV_017']

    REQUIRES_SEMANTIC = [
        {'necesita': 'Primer objetivo especifico', 'descripcion': 'Objetivo especifico 01 del proyecto', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OE_01'},
        {'necesita': 'Primera variable independiente', 'descripcion': 'Variable independiente 01 de la operacionalizacion', 'tipo': 'texto_largo', 'obligatorio': True, 'codigo_preferido': 'VAR_VI_01'},
        {'necesita': 'Presupuesto maximo del proyecto', 'descripcion': 'Presupuesto maximo en moneda del financiador', 'tipo': 'moneda', 'obligatorio': True, 'codigo_preferido': 'PROY_003'},
        {'necesita': 'Duracion del proyecto', 'descripcion': 'Duracion estimada del proyecto en meses', 'tipo': 'numero', 'obligatorio': True, 'codigo_preferido': 'PROY_004'},
        {'necesita': 'Sectores prioritarios de la convocatoria', 'descripcion': 'Sectores tematicos priorizados por el financiador', 'tipo': 'lista_textos', 'obligatorio': False, 'codigo_preferido': 'CONV_013'},
        {'necesita': 'Acciones elegibles', 'descripcion': 'Tipos de acciones financiables segun convocatoria', 'tipo': 'lista_textos', 'obligatorio': False, 'codigo_preferido': 'CONV_016'},
        {'necesita': 'Acciones NO elegibles', 'descripcion': 'Acciones que no pueden financiarse', 'tipo': 'lista_textos', 'obligatorio': False, 'codigo_preferido': 'CONV_017'},
    ]

    METADATA = {
        'MT_ACT_OE_01': {'descripcion': 'Acciones basadas en evidencia para lograr el objetivo especifico 01 con referencias academicas', 'tipo': 'texto_largo', 'inmutable': True},
        'MT_ACT_OE_02': {'descripcion': 'Acciones basadas en evidencia para lograr el objetivo especifico 02', 'tipo': 'texto_largo', 'inmutable': True},
        'MT_ACT_OE_03': {'descripcion': 'Acciones basadas en evidencia para lograr el objetivo especifico 03', 'tipo': 'texto_largo', 'inmutable': True},
        'MT_ACT_OE_04': {'descripcion': 'Acciones basadas en evidencia para lograr el objetivo especifico 04', 'tipo': 'texto_largo', 'inmutable': True},
        'MT_ACT_OE_05': {'descripcion': 'Acciones basadas en evidencia para lograr el objetivo especifico 05', 'tipo': 'texto_largo', 'inmutable': True},
        'MT_REFERENCIAS': {'descripcion': 'Lista de referencias bibliograficas en formato APA del marco teorico', 'tipo': 'lista_textos', 'inmutable': True},
        'MT_COSTO_TOTAL': {'descripcion': 'Costo total estimado de todas las acciones propuestas en el marco teorico', 'tipo': 'moneda', 'inmutable': True},
        'MT_VIABLE': {'descripcion': 'Evaluacion de viabilidad presupuestaria: SI si cabe en presupuesto, NO si excede', 'tipo': 'dato_directo', 'inmutable': True},
    }
