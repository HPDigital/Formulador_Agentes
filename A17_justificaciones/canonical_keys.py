"""Claves canonicas del Agente A11 — Justificaciones."""


class K:
    JUST_TECNICA = 'JUST_TECNICA'
    JUST_SOCIAL = 'JUST_SOCIAL'
    JUST_ECONOMICA = 'JUST_ECONOMICA'
    JUST_AMBIENTAL = 'JUST_AMBIENTAL'
    JUST_GENERO = 'JUST_GENERO'
    JUST_ODS = 'JUST_ODS'

    ALL_KEYS = [
        JUST_TECNICA, JUST_SOCIAL, JUST_ECONOMICA,
        JUST_AMBIENTAL, JUST_GENERO, JUST_ODS,
    ]

    REQUIRES = [
        'PROB_001', 'OBJ_OG', 'OBJ_OE_01', 'MT_ACT_OE_01',
        'DEL_007', 'DEL_008', 'PROY_007',
    ]

    OPTIONAL = ['PROY_008', 'CONV_013']

    REQUIRES_SEMANTIC = [
        {'necesita': 'Problema central del proyecto', 'descripcion': 'Enunciado del problema central como estado negativo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'PROB_001'},
        {'necesita': 'Objetivo general del proyecto', 'descripcion': 'Objetivo general: cambio positivo de largo plazo', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OG'},
        {'necesita': 'Primer objetivo especifico', 'descripcion': 'Objetivo especifico 01 del proyecto', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_OE_01'},
        {'necesita': 'Acciones del marco teorico OE 01', 'descripcion': 'Acciones basadas en evidencia para OE 01', 'tipo': 'texto_largo', 'obligatorio': True, 'codigo_preferido': 'MT_ACT_OE_01'},
        {'necesita': 'Poblacion del area de intervencion', 'descripcion': 'Numero de habitantes del area', 'tipo': 'numero', 'obligatorio': True, 'codigo_preferido': 'DEL_007'},
        {'necesita': 'Beneficiarios directos', 'descripcion': 'Numero de beneficiarios directos', 'tipo': 'numero', 'obligatorio': True, 'codigo_preferido': 'DEL_008'},
        {'necesita': 'Sector tematico del proyecto', 'descripcion': 'Sector principal: salud, educacion, WASH, etc.', 'tipo': 'dato_directo', 'obligatorio': True, 'codigo_preferido': 'PROY_007'},
        {'necesita': 'ODS principal', 'descripcion': 'Objetivo de Desarrollo Sostenible al que contribuye', 'tipo': 'dato_directo', 'obligatorio': False, 'codigo_preferido': 'PROY_008'},
    ]

    METADATA = {
        'JUST_TECNICA': {'descripcion': 'Justificacion tecnica del proyecto: pertinencia metodologica y enfoque', 'tipo': 'texto_largo', 'inmutable': True},
        'JUST_SOCIAL': {'descripcion': 'Justificacion social: impacto en beneficiarios y comunidades', 'tipo': 'texto_largo', 'inmutable': True},
        'JUST_ECONOMICA': {'descripcion': 'Justificacion economica: costo-efectividad y retorno social', 'tipo': 'texto_largo', 'inmutable': True},
        'JUST_AMBIENTAL': {'descripcion': 'Justificacion ambiental: sostenibilidad y mitigacion de impactos', 'tipo': 'texto_largo', 'inmutable': True},
        'JUST_GENERO': {'descripcion': 'Justificacion de genero e inclusion: equidad y participacion', 'tipo': 'texto_largo', 'inmutable': True},
        'JUST_ODS': {'descripcion': 'Justificacion de alineamiento con Objetivos de Desarrollo Sostenible', 'tipo': 'texto_largo', 'inmutable': True},
    }
