"""Claves canonicas del Agente A01 — Datos del Proyecto + Convocatoria.

v2.1 — METADATA enriquecido con 'alias' para busqueda semantica ampliada.
       REQUIRES_SEMANTIC opcional para conectar con A01-buscador.
"""


class K:
    # Datos del proyecto (10)
    PROY_NOMBRE = 'PROY_001'
    PROY_FINANCIADOR = 'PROY_002'
    PROY_PRESUPUESTO_MAX = 'PROY_003'
    PROY_DURACION = 'PROY_004'
    PROY_PAIS = 'PROY_005'
    PROY_REGION = 'PROY_006'
    PROY_SECTOR = 'PROY_007'
    PROY_ODS = 'PROY_008'
    PROY_MONEDA_LOCAL = 'PROY_009'
    PROY_TIPO_CAMBIO = 'PROY_010'

    # Datos de convocatoria (25)
    CONV_REFERENCIA = 'CONV_001'
    CONV_TITULO = 'CONV_002'
    CONV_FINANCIADOR_FULL = 'CONV_003'
    CONV_PROGRAMA = 'CONV_004'
    CONV_LOTE = 'CONV_005'
    CONV_FECHAS = 'CONV_006'
    CONV_SUBVENCION_MIN = 'CONV_007'
    CONV_SUBVENCION_MAX = 'CONV_008'
    CONV_COFIN_EU_PCT = 'CONV_009'
    CONV_COFIN_LOCAL_PCT = 'CONV_010'
    CONV_DURACION_MIN = 'CONV_011'
    CONV_DURACION_MAX = 'CONV_012'
    CONV_SECTORES_PRIORITARIOS = 'CONV_013'
    CONV_ZONA_GEOGRAFICA = 'CONV_014'
    CONV_ELEGIBILIDAD = 'CONV_015'
    CONV_ACCIONES_ELEGIBLES = 'CONV_016'
    CONV_ACCIONES_NO_ELEGIBLES = 'CONV_017'
    CONV_COSTES_ELEGIBLES = 'CONV_018'
    CONV_COSTES_NO_ELEGIBLES = 'CONV_019'
    CONV_CRITERIOS_EVAL = 'CONV_020'
    CONV_CONDICIONES_EJECUCION = 'CONV_021'
    CONV_PRIORIDADES_TRANSV = 'CONV_022'
    CONV_REQUISITOS_PROPUESTA = 'CONV_023'
    CONV_ML_REQUERIDO = 'CONV_024'
    CONV_FUENTE_TEXTO = 'CONV_025'

    ALL_KEYS = [
        PROY_NOMBRE, PROY_FINANCIADOR, PROY_PRESUPUESTO_MAX, PROY_DURACION,
        PROY_PAIS, PROY_REGION, PROY_SECTOR, PROY_ODS,
        PROY_MONEDA_LOCAL, PROY_TIPO_CAMBIO,
        CONV_REFERENCIA, CONV_TITULO, CONV_FINANCIADOR_FULL, CONV_PROGRAMA,
        CONV_LOTE, CONV_FECHAS,
        CONV_SUBVENCION_MIN, CONV_SUBVENCION_MAX, CONV_COFIN_EU_PCT,
        CONV_COFIN_LOCAL_PCT, CONV_DURACION_MIN, CONV_DURACION_MAX,
        CONV_SECTORES_PRIORITARIOS, CONV_ZONA_GEOGRAFICA, CONV_ELEGIBILIDAD,
        CONV_ACCIONES_ELEGIBLES, CONV_ACCIONES_NO_ELEGIBLES,
        CONV_COSTES_ELEGIBLES, CONV_COSTES_NO_ELEGIBLES,
        CONV_CRITERIOS_EVAL, CONV_CONDICIONES_EJECUCION, CONV_PRIORIDADES_TRANSV,
        CONV_REQUISITOS_PROPUESTA, CONV_ML_REQUERIDO, CONV_FUENTE_TEXTO,
    ]

    REQUIRES = []

    # Inputs opcionales desde A01-buscador (si se ejecuto previamente)
    REQUIRES_SEMANTIC = [
        {
            'necesita': 'Datos de convocatoria del buscador',
            'descripcion': 'Datos extraidos por el agente buscador de convocatorias '
                           '(titulo, entidad, montos, fechas, elegibilidad)',
            'tipo': 'tabla_json',
            'obligatorio': False,
            'codigo_preferido': ['CONV_002', 'CONV_008'],
        },
    ]

    METADATA = {
        'PROY_001': {
            'descripcion': 'Nombre oficial completo del proyecto tal como aparece en el formulario de solicitud',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['project name', 'titulo del proyecto', 'nombre del proyecto',
                      'project title', 'denominacion del proyecto'],
        },
        'PROY_002': {
            'descripcion': 'Nombre del financiador o donante principal del proyecto',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['donor', 'funder', 'financiador', 'donante', 'entidad financiadora',
                      'organismo financiador', 'financing source', 'fuente de financiamiento'],
        },
        'PROY_003': {
            'descripcion': 'Presupuesto maximo del proyecto en moneda del financiador',
            'tipo': 'monto_eur',
            'inmutable': True,
            'alias': ['budget', 'presupuesto', 'monto total', 'total budget',
                      'project budget', 'presupuesto total', 'costo del proyecto',
                      'project cost', 'monto del proyecto'],
        },
        'PROY_004': {
            'descripcion': 'Duracion estimada del proyecto en meses',
            'tipo': 'numero',
            'inmutable': True,
            'alias': ['duration', 'duracion', 'plazo', 'tiempo de ejecucion',
                      'project duration', 'periodo de ejecucion', 'meses',
                      'implementation period', 'timeframe'],
        },
        'PROY_005': {
            'descripcion': 'Pais principal donde se ejecutara el proyecto',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['country', 'pais', 'pais de ejecucion', 'target country',
                      'pais objetivo', 'pais de intervencion', 'implementation country'],
        },
        'PROY_006': {
            'descripcion': 'Region, departamento o provincia principal de ejecucion del proyecto',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['region', 'departamento', 'provincia', 'estado',
                      'zona de ejecucion', 'area geografica', 'target region',
                      'implementation region'],
        },
        'PROY_007': {
            'descripcion': 'Sector tematico principal del proyecto (salud, educacion, WASH, seguridad alimentaria, etc.)',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['sector', 'tema', 'tematica', 'area tematica', 'thematic area',
                      'sector tematico', 'ambito', 'field', 'domain'],
        },
        'PROY_008': {
            'descripcion': 'Objetivo de Desarrollo Sostenible (ODS) principal al que contribuye el proyecto (1-17)',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['ODS', 'SDG', 'sustainable development goal',
                      'objetivo de desarrollo sostenible', 'agenda 2030'],
        },
        'PROY_009': {
            'descripcion': 'Codigo ISO de la moneda local del pais de ejecucion (PEN, COP, BOB, GTQ, etc.)',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['local currency', 'moneda local', 'divisa local', 'currency code'],
        },
        'PROY_010': {
            'descripcion': 'Tipo de cambio entre la moneda del financiador y la moneda local (1 unidad financiador = X local)',
            'tipo': 'numero',
            'inmutable': True,
            'alias': ['exchange rate', 'tipo de cambio', 'tasa de cambio',
                      'conversion rate', 'forex rate'],
        },
        'CONV_001': {
            'descripcion': 'Codigo de referencia oficial de la convocatoria de financiacion',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['call reference', 'referencia convocatoria', 'call ID',
                      'numero de convocatoria', 'reference number'],
        },
        'CONV_002': {
            'descripcion': 'Titulo completo oficial de la convocatoria de financiacion',
            'tipo': 'texto_corto',
            'inmutable': True,
            'alias': ['call title', 'titulo convocatoria', 'call for proposals title',
                      'nombre de la convocatoria'],
        },
        'CONV_003': {
            'descripcion': 'Nombre completo del organismo financiador de la convocatoria',
            'tipo': 'texto_corto',
            'inmutable': True,
            'alias': ['funding body', 'organismo financiador', 'contracting authority',
                      'autoridad contratante', 'entidad convocante'],
        },
        'CONV_004': {
            'descripcion': 'Programa o instrumento de financiacion al que pertenece la convocatoria',
            'tipo': 'texto_corto',
            'inmutable': True,
            'alias': ['funding programme', 'programa de financiacion', 'instrument',
                      'instrumento', 'funding instrument', 'NDICI', 'Horizon', 'Erasmus'],
        },
        'CONV_005': {
            'descripcion': 'Lote o componente especifico de la convocatoria al que se postula',
            'tipo': 'texto_corto',
            'inmutable': True,
            'alias': ['lot', 'lote', 'component', 'componente', 'priority', 'prioridad'],
        },
        'CONV_006': {
            'descripcion': 'Fechas clave de la convocatoria: apertura, cierre, evaluacion, adjudicacion',
            'tipo': 'texto_corto',
            'inmutable': True,
            'alias': ['deadlines', 'fechas limite', 'plazos', 'submission deadline',
                      'fecha de cierre', 'closing date', 'timeline'],
        },
        'CONV_007': {
            'descripcion': 'Monto minimo de subvencion permitido por la convocatoria en moneda del financiador',
            'tipo': 'monto_eur',
            'inmutable': True,
            'alias': ['minimum grant', 'subvencion minima', 'grant floor',
                      'monto minimo', 'minimum amount'],
        },
        'CONV_008': {
            'descripcion': 'Monto maximo de subvencion permitido por la convocatoria en moneda del financiador',
            'tipo': 'monto_eur',
            'inmutable': True,
            'alias': ['maximum grant', 'subvencion maxima', 'grant ceiling',
                      'monto maximo', 'maximum amount', 'techo presupuestario'],
        },
        'CONV_009': {
            'descripcion': 'Porcentaje maximo de cofinanciacion que aporta el financiador (ej: 80%)',
            'tipo': 'porcentaje',
            'inmutable': True,
            'alias': ['EU co-financing', 'cofinanciacion EU', 'donor share',
                      'porcentaje financiador', 'funding rate', 'co-financing rate'],
        },
        'CONV_010': {
            'descripcion': 'Porcentaje minimo de cofinanciacion local requerido por la convocatoria',
            'tipo': 'porcentaje',
            'inmutable': True,
            'alias': ['local co-financing', 'cofinanciacion local', 'contrapartida',
                      'aporte local', 'matching funds', 'own contribution'],
        },
        'CONV_011': {
            'descripcion': 'Duracion minima permitida para el proyecto segun la convocatoria, en meses',
            'tipo': 'numero',
            'inmutable': True,
            'alias': ['minimum duration', 'duracion minima', 'min months'],
        },
        'CONV_012': {
            'descripcion': 'Duracion maxima permitida para el proyecto segun la convocatoria, en meses',
            'tipo': 'numero',
            'inmutable': True,
            'alias': ['maximum duration', 'duracion maxima', 'max months'],
        },
        'CONV_013': {
            'descripcion': 'Lista de sectores tematicos prioritarios establecidos por el financiador en la convocatoria',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['priority sectors', 'sectores prioritarios', 'thematic priorities',
                      'prioridades tematicas', 'areas prioritarias', 'focus areas'],
        },
        'CONV_014': {
            'descripcion': 'Zona geografica elegible para la ejecucion del proyecto segun la convocatoria',
            'tipo': 'texto_corto',
            'inmutable': True,
            'alias': ['eligible area', 'zona elegible', 'target geography',
                      'paises elegibles', 'geographic scope', 'cobertura geografica'],
        },
        'CONV_015': {
            'descripcion': 'Criterios de elegibilidad del solicitante: tipo de organizacion, nacionalidad, experiencia requerida',
            'tipo': 'texto_largo',
            'inmutable': True,
            'alias': ['eligibility criteria', 'criterios de elegibilidad', 'who can apply',
                      'requisitos del solicitante', 'applicant requirements',
                      'quienes pueden aplicar'],
        },
        'CONV_016': {
            'descripcion': 'Lista de tipos de acciones elegibles que pueden financiarse con la subvencion',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['eligible actions', 'acciones elegibles', 'eligible activities',
                      'actividades elegibles', 'what can be funded'],
        },
        'CONV_017': {
            'descripcion': 'Lista de acciones NO elegibles que no pueden financiarse con la subvencion',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['ineligible actions', 'acciones no elegibles', 'excluded activities',
                      'actividades excluidas'],
        },
        'CONV_018': {
            'descripcion': 'Lista de tipos de costes elegibles aceptados por el financiador',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['eligible costs', 'costes elegibles', 'gastos elegibles',
                      'allowable costs', 'costos permitidos'],
        },
        'CONV_019': {
            'descripcion': 'Lista de costes NO elegibles rechazados por el financiador',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['ineligible costs', 'costes no elegibles', 'excluded costs',
                      'gastos no elegibles'],
        },
        'CONV_020': {
            'descripcion': 'Criterios de evaluacion de propuestas con sus pesos porcentuales',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['evaluation criteria', 'criterios de evaluacion', 'scoring grid',
                      'grilla de evaluacion', 'assessment criteria', 'award criteria'],
        },
        'CONV_021': {
            'descripcion': 'Condiciones especiales de ejecucion exigidas por la convocatoria',
            'tipo': 'texto_largo',
            'inmutable': True,
            'alias': ['implementation conditions', 'condiciones de ejecucion',
                      'special conditions', 'condiciones especiales'],
        },
        'CONV_022': {
            'descripcion': 'Prioridades transversales obligatorias de la convocatoria (genero, ambiente, inclusion)',
            'tipo': 'lista_textos',
            'inmutable': True,
            'alias': ['cross-cutting issues', 'prioridades transversales', 'temas transversales',
                      'genero', 'medio ambiente', 'inclusion', 'gender', 'environment'],
        },
        'CONV_023': {
            'descripcion': 'Requisitos formales de la propuesta: documentos, formatos, idiomas, numero de paginas',
            'tipo': 'texto_largo',
            'inmutable': True,
            'alias': ['proposal requirements', 'requisitos de la propuesta',
                      'submission requirements', 'formato de presentacion',
                      'documentos requeridos', 'application format'],
        },
        'CONV_024': {
            'descripcion': 'Indica si la convocatoria exige presentar un Marco Logico como parte de la propuesta',
            'tipo': 'booleano',
            'inmutable': True,
            'alias': ['logframe required', 'marco logico requerido',
                      'logical framework required', 'requiere marco logico'],
        },
        'CONV_025': {
            'descripcion': 'URL o referencia de la fuente original del texto de la convocatoria',
            'tipo': 'dato_directo',
            'inmutable': True,
            'alias': ['source URL', 'fuente', 'origen del texto', 'URL convocatoria',
                      'source document'],
        },
    }
