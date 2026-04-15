"""Claves canonicas del Agente A02 — Datos de la ONG."""


class K:
    ONG_NOMBRE = 'ONG_001'
    ONG_SIGLAS = 'ONG_002'
    ONG_NIT = 'ONG_003'
    ONG_TIPO_ENTIDAD = 'ONG_004'
    ONG_FECHA_CONST = 'ONG_005'
    ONG_PERSONERIA = 'ONG_006'
    ONG_DIRECCION = 'ONG_007'
    ONG_CIUDAD = 'ONG_008'
    ONG_DEPARTAMENTO = 'ONG_009'
    ONG_TELEFONO = 'ONG_010'
    ONG_EMAIL = 'ONG_011'
    ONG_WEB = 'ONG_012'
    ONG_MISION = 'ONG_013'
    ONG_VISION = 'ONG_014'
    ONG_AREAS = 'ONG_015'
    ONG_AMBITO_GEO = 'ONG_016'
    ONG_EXPERIENCIA = 'ONG_017'
    ONG_REGISTRO_VIPFE = 'ONG_018'
    ONG_CUENTA_BANCARIA = 'ONG_019'
    ONG_REP_NOMBRE = 'ONG_020'
    ONG_REP_CARGO = 'ONG_021'
    ONG_REP_CI = 'ONG_022'
    ONG_REP_CI_EXP = 'ONG_023'
    ONG_REP_NACIONALIDAD = 'ONG_024'
    ONG_REP_PROFESION = 'ONG_025'
    ONG_REP_DOMICILIO = 'ONG_026'
    ONG_REP_TELEFONO = 'ONG_027'
    ONG_REP_EMAIL = 'ONG_028'
    ONG_REP_PODER = 'ONG_029'
    ONG_REP_FECHA_NOMB = 'ONG_030'
    ONG_FUENTE_TEXTO = 'ONG_031'

    ALL_KEYS = [
        ONG_NOMBRE, ONG_SIGLAS, ONG_NIT, ONG_TIPO_ENTIDAD, ONG_FECHA_CONST,
        ONG_PERSONERIA, ONG_DIRECCION, ONG_CIUDAD, ONG_DEPARTAMENTO,
        ONG_TELEFONO, ONG_EMAIL, ONG_WEB, ONG_MISION, ONG_VISION,
        ONG_AREAS, ONG_AMBITO_GEO, ONG_EXPERIENCIA, ONG_REGISTRO_VIPFE,
        ONG_CUENTA_BANCARIA,
        ONG_REP_NOMBRE, ONG_REP_CARGO, ONG_REP_CI, ONG_REP_CI_EXP,
        ONG_REP_NACIONALIDAD, ONG_REP_PROFESION, ONG_REP_DOMICILIO,
        ONG_REP_TELEFONO, ONG_REP_EMAIL, ONG_REP_PODER, ONG_REP_FECHA_NOMB,
        ONG_FUENTE_TEXTO,
    ]

    REQUIRES = []

    REQUIRES_SEMANTIC = []

    METADATA = {
        'ONG_001': {'descripcion': 'Razon social o nombre legal completo de la ONG solicitante', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_002': {'descripcion': 'Siglas o acronimo de la ONG solicitante', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_003': {'descripcion': 'Numero de identificacion tributaria (NIT) de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_004': {'descripcion': 'Tipo de entidad juridica: asociacion, fundacion, ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_005': {'descripcion': 'Fecha de constitucion o fundacion de la ONG', 'tipo': 'fecha', 'inmutable': True},
        'ONG_006': {'descripcion': 'Numero de personeria juridica de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_007': {'descripcion': 'Direccion postal de la sede principal de la ONG', 'tipo': 'texto_corto', 'inmutable': True},
        'ONG_008': {'descripcion': 'Ciudad donde esta la sede principal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_009': {'descripcion': 'Departamento o region de la sede de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_010': {'descripcion': 'Telefono de contacto principal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_011': {'descripcion': 'Correo electronico institucional de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_012': {'descripcion': 'Sitio web oficial de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_013': {'descripcion': 'Mision institucional de la ONG: proposito y razon de ser', 'tipo': 'texto_largo', 'inmutable': True},
        'ONG_014': {'descripcion': 'Vision institucional de la ONG: aspiracion a largo plazo', 'tipo': 'texto_largo', 'inmutable': True},
        'ONG_015': {'descripcion': 'Areas tematicas de intervencion de la ONG (salud, educacion, WASH, etc.)', 'tipo': 'lista_textos', 'inmutable': True},
        'ONG_016': {'descripcion': 'Ambito geografico de operacion de la ONG: paises y regiones', 'tipo': 'texto_corto', 'inmutable': True},
        'ONG_017': {'descripcion': 'Experiencia institucional de la ONG: anios y proyectos ejecutados', 'tipo': 'texto_largo', 'inmutable': True},
        'ONG_018': {'descripcion': 'Numero de registro VIPFE de la ONG (Bolivia)', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_019': {'descripcion': 'Datos de cuenta bancaria institucional de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_020': {'descripcion': 'Nombre completo del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_021': {'descripcion': 'Cargo del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_022': {'descripcion': 'Numero de cedula de identidad del representante legal', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_023': {'descripcion': 'Lugar de expedicion de la cedula del representante legal', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_024': {'descripcion': 'Nacionalidad del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_025': {'descripcion': 'Profesion u oficio del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_026': {'descripcion': 'Domicilio del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_027': {'descripcion': 'Telefono del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_028': {'descripcion': 'Correo electronico del representante legal de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_029': {'descripcion': 'Numero de poder notarial del representante legal', 'tipo': 'dato_directo', 'inmutable': True},
        'ONG_030': {'descripcion': 'Fecha del ultimo nombramiento del representante legal', 'tipo': 'fecha', 'inmutable': True},
        'ONG_031': {'descripcion': 'URL o referencia de la fuente del texto institucional de la ONG', 'tipo': 'dato_directo', 'inmutable': True},
    }
