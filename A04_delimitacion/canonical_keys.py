"""Claves canonicas del Agente A03 — Delimitacion."""


class K:
    DEL_PAIS = 'DEL_001'
    DEL_DEPARTAMENTO = 'DEL_002'
    DEL_PROVINCIA = 'DEL_003'
    DEL_MUNICIPIO = 'DEL_004'
    DEL_ZONA = 'DEL_005'
    DEL_COORDENADAS = 'DEL_006'
    DEL_POBLACION = 'DEL_007'
    DEL_BENEF_DIRECTOS = 'DEL_008'
    DEL_BENEF_INDIRECTOS = 'DEL_009'
    DEL_PCT_MUJERES = 'DEL_010'
    DEL_RANGO_EDAD = 'DEL_011'
    DEL_CRITERIOS = 'DEL_012'
    DEL_PROBLEMA_USUARIO = 'DEL_013'
    DEL_PROBLEMA_CORTO = 'DEL_014'
    DEL_PROBLEMA_AMPLIADO = 'DEL_015'

    ALL_KEYS = [
        DEL_PAIS, DEL_DEPARTAMENTO, DEL_PROVINCIA, DEL_MUNICIPIO, DEL_ZONA,
        DEL_COORDENADAS, DEL_POBLACION, DEL_BENEF_DIRECTOS,
        DEL_BENEF_INDIRECTOS, DEL_PCT_MUJERES, DEL_RANGO_EDAD,
        DEL_CRITERIOS, DEL_PROBLEMA_USUARIO, DEL_PROBLEMA_CORTO, DEL_PROBLEMA_AMPLIADO,
    ]

    REQUIRES = []

    REQUIRES_SEMANTIC = [
        {'necesita': 'Pais de ejecucion del proyecto', 'descripcion': 'Nombre del pais principal donde se ejecutara el proyecto', 'tipo': 'dato_directo', 'obligatorio': True, 'codigo_preferido': 'PROY_005'},
        {'necesita': 'Region o departamento del proyecto', 'descripcion': 'Region, departamento o provincia principal de ejecucion', 'tipo': 'dato_directo', 'obligatorio': True, 'codigo_preferido': 'PROY_006'},
    ]

    METADATA = {
        'DEL_001': {'descripcion': 'Pais de ejecucion del proyecto confirmado tras delimitacion geografica', 'tipo': 'dato_directo', 'inmutable': True},
        'DEL_002': {'descripcion': 'Departamento o region principal de ejecucion del proyecto', 'tipo': 'dato_directo', 'inmutable': True},
        'DEL_003': {'descripcion': 'Provincia o municipio especifico de ejecucion del proyecto', 'tipo': 'dato_directo', 'inmutable': True},
        'DEL_004': {'descripcion': 'Municipio o localidad especifica donde se ejecutara el proyecto', 'tipo': 'dato_directo', 'inmutable': True},
        'DEL_005': {'descripcion': 'Zona o comunidades especificas del area de intervencion', 'tipo': 'texto_corto', 'inmutable': True},
        'DEL_006': {'descripcion': 'Coordenadas geograficas del area de intervencion', 'tipo': 'dato_directo', 'inmutable': True},
        'DEL_007': {'descripcion': 'Poblacion total del area de intervencion del proyecto (numero de habitantes)', 'tipo': 'numero', 'inmutable': True},
        'DEL_008': {'descripcion': 'Numero estimado de beneficiarios directos del proyecto', 'tipo': 'numero', 'inmutable': True},
        'DEL_009': {'descripcion': 'Numero estimado de beneficiarios indirectos del proyecto', 'tipo': 'numero', 'inmutable': True},
        'DEL_010': {'descripcion': 'Porcentaje de mujeres entre los beneficiarios del proyecto', 'tipo': 'porcentaje', 'inmutable': True},
        'DEL_011': {'descripcion': 'Rango de edad predominante de la poblacion beneficiaria', 'tipo': 'texto_corto', 'inmutable': True},
        'DEL_012': {'descripcion': 'Criterios de seleccion de beneficiarios del proyecto', 'tipo': 'texto_largo', 'inmutable': True},
        'DEL_013': {'descripcion': 'Problema principal identificado por el usuario en formato libre', 'tipo': 'texto_largo', 'inmutable': True},
        'DEL_014': {'descripcion': 'Enunciado corto del problema principal refinado por el agente (15-25 palabras)', 'tipo': 'texto_corto', 'inmutable': True},
        'DEL_015': {'descripcion': 'Version ampliada del problema con datos cuantitativos y contexto (60-100 palabras)', 'tipo': 'texto_largo', 'inmutable': True},
    }
