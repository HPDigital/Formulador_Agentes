"""Claves canonicas del Agente A11 — BudgetLogic v2."""


class K:
    # ── Totales ──
    PRES_TOTAL_EUR = 'PRES_TOTAL_EUR'
    PRES_TOTAL_LOCAL = 'PRES_TOTAL_LOCAL'
    PRES_MONEDA_LOCAL = 'PRES_MONEDA_LOCAL'
    PRES_TIPO_CAMBIO = 'PRES_TIPO_CAMBIO'

    # ── Desglose ──
    PRES_POR_RUBRO = 'PRES_POR_RUBRO'
    PRES_LINEAS = 'PRES_LINEAS'
    PRES_CONTRATACIONES = 'PRES_CONTRAT'
    PRES_ADQUISICIONES = 'PRES_ADQUIS'
    PRES_OVERHEAD = 'PRES_OVERHEAD'
    PRES_CONTINGENCIA = 'PRES_CONTING'
    PRES_VIABLE = 'PRES_VIABLE'
    PRES_EXCESO = 'PRES_EXCESO'

    # ── Vistas derivadas ──
    PRES_GANTT = 'PRES_GANTT'
    PRES_RRHH = 'PRES_RRHH'
    PRES_FLUJO_CAJA = 'PRES_FLUJO'
    PRES_ESTADO_RES = 'PRES_EST_RES'
    PRES_BALANCE = 'PRES_BALANCE'

    # ── v2: Pipeline data ──
    PRES_ACCIONES = 'PRES_ACCIONES'
    PRES_RECURSOS = 'PRES_RECURSOS'
    PRES_ITEMS_COSTEADOS = 'PRES_ITEMS_COST'
    PRES_RESUMEN = 'PRES_RESUMEN'
    PRES_VALIDACION = 'PRES_VALIDACION'

    ALL_KEYS = [
        PRES_TOTAL_EUR, PRES_TOTAL_LOCAL,
        PRES_MONEDA_LOCAL, PRES_TIPO_CAMBIO,
        PRES_POR_RUBRO, PRES_LINEAS,
        PRES_CONTRATACIONES, PRES_ADQUISICIONES,
        PRES_OVERHEAD, PRES_CONTINGENCIA,
        PRES_VIABLE, PRES_EXCESO,
        PRES_GANTT, PRES_RRHH,
        PRES_FLUJO_CAJA, PRES_ESTADO_RES, PRES_BALANCE,
        PRES_ACCIONES, PRES_RECURSOS,
        PRES_ITEMS_COSTEADOS, PRES_RESUMEN, PRES_VALIDACION,
    ]

    REQUIRES = []

    OPTIONAL = [
        'PROY_003', 'PROY_004', 'PROY_009', 'PROY_010',
        'CONV_008', 'CONV_009', 'CONV_010', 'CONV_019', 'CONV_021',
        'DEL_001', 'DEL_002',
        'ORA_OG', 'ORA_OE', 'ORA_R1', 'ORA_R2', 'ORA_R3',
        'ORA_ACT_1_1', 'ORA_ACT_2_1', 'ORA_ACT_3_1',
        'ORA_RRHH_ESTRUCTURA', 'ORA_CRONOGRAMA',
        'ORA_PRESUPUESTO_TOTAL',
    ]

    REQUIRES_SEMANTIC = [
        {
            'necesita': 'Objetivo general del proyecto',
            'descripcion': 'Objetivo general formulado',
            'tipo': 'texto_largo', 'obligatorio': True,
            'codigo_preferido': 'ORA_OG',
        },
        {
            'necesita': 'Objetivos especificos y resultados',
            'descripcion': 'OEs y REs del marco logico',
            'tipo': 'texto_largo', 'obligatorio': True,
            'codigo_preferido': ['ORA_OE', 'ORA_R1', 'ORA_R2', 'ORA_R3'],
        },
        {
            'necesita': 'Presupuesto maximo del proyecto',
            'descripcion': 'Presupuesto maximo en moneda del financiador',
            'tipo': 'moneda', 'obligatorio': True,
            'codigo_preferido': 'PROY_003',
        },
        {
            'necesita': 'Duracion del proyecto en meses',
            'descripcion': 'Duracion estimada en meses',
            'tipo': 'numero', 'obligatorio': True,
            'codigo_preferido': 'PROY_004',
        },
        {
            'necesita': 'Actividades del proyecto',
            'descripcion': 'Acciones detalladas por OE/RE',
            'tipo': 'lista_textos', 'obligatorio': False,
            'codigo_preferido': ['ORA_ACT_1_1', 'ORA_ACT_2_1', 'ORA_ACT_3_1'],
        },
        {
            'necesita': 'Estructura de RRHH',
            'descripcion': 'Equipo del proyecto y perfiles',
            'tipo': 'texto_largo', 'obligatorio': False,
            'codigo_preferido': 'ORA_RRHH_ESTRUCTURA',
        },
        {
            'necesita': 'Pais y zona del proyecto',
            'descripcion': 'Ubicacion geografica para contexto de precios',
            'tipo': 'dato_directo', 'obligatorio': False,
            'codigo_preferido': ['DEL_001', 'DEL_002'],
        },
    ]

    METADATA = {
        'PRES_TOTAL_EUR': {
            'descripcion': 'Presupuesto total del proyecto en EUR',
            'tipo': 'moneda', 'inmutable': True,
        },
        'PRES_TOTAL_LOCAL': {
            'descripcion': 'Presupuesto total en moneda local',
            'tipo': 'moneda', 'inmutable': True,
        },
        'PRES_MONEDA_LOCAL': {
            'descripcion': 'Codigo ISO de la moneda del presupuesto',
            'tipo': 'dato_directo', 'inmutable': True,
        },
        'PRES_TIPO_CAMBIO': {
            'descripcion': 'Tipo de cambio aplicado',
            'tipo': 'numero', 'inmutable': True,
        },
        'PRES_POR_RUBRO': {
            'descripcion': 'Presupuesto por categoria de costo',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_LINEAS': {
            'descripcion': 'Lineas presupuestarias con cantidad, PU y total',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_CONTRAT': {
            'descripcion': 'Contrataciones de personal',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_ADQUIS': {
            'descripcion': 'Adquisiciones de bienes y equipos',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_OVERHEAD': {
            'descripcion': 'Costos indirectos (overhead)',
            'tipo': 'moneda', 'inmutable': True,
        },
        'PRES_CONTING': {
            'descripcion': 'Contingencia presupuestaria',
            'tipo': 'moneda', 'inmutable': True,
        },
        'PRES_VIABLE': {
            'descripcion': 'Viabilidad presupuestaria SI/NO',
            'tipo': 'dato_directo', 'inmutable': True,
        },
        'PRES_EXCESO': {
            'descripcion': 'Exceso sobre presupuesto maximo',
            'tipo': 'moneda', 'inmutable': True,
        },
        'PRES_GANTT': {
            'descripcion': 'Cronograma Gantt con dependencias',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_RRHH': {
            'descripcion': 'Detalle de RRHH: perfiles, dedicacion, costos',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_FLUJO': {
            'descripcion': 'Flujo de caja mensual con modelo de desembolsos',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_EST_RES': {
            'descripcion': 'Estado de resultados proyectado',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_BALANCE': {
            'descripcion': 'Balance general proyectado',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_ACCIONES': {
            'descripcion': 'Acciones extraidas del proyecto por OE/RE',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_RECURSOS': {
            'descripcion': 'Recursos derivados por accion con regla de calculo',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_ITEMS_COST': {
            'descripcion': 'Items costeados con PU, fuentes y confiabilidad',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_RESUMEN': {
            'descripcion': 'Resumen por OE, categoria y trimestre',
            'tipo': 'tabla_json', 'inmutable': True,
        },
        'PRES_VALIDACION': {
            'descripcion': 'Log de validacion: errores, warnings, completitud',
            'tipo': 'tabla_json', 'inmutable': True,
        },
    }
