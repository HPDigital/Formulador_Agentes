"""Claves canonicas del Agente A12 — Riesgos."""


class K:
    # Registro de riesgos
    RISK_REGISTER = 'RISK_001'
    # Matriz P×I con posiciones
    RISK_MATRIX = 'RISK_002'
    # Plan de respuestas a riesgos
    RISK_RESPONSE_PLAN = 'RISK_003'
    # Análisis EMV (si aplica)
    RISK_EMV_ANALYSIS = 'RISK_004'
    # Plan de monitoreo
    RISK_MONITORING_PLAN = 'RISK_005'
    # Resumen ejecutivo narrativo
    RISK_EXECUTIVE_SUMMARY = 'RISK_006'
    # Índice de Exposición al Riesgo
    RISK_EXPOSURE_INDEX = 'RISK_007'
    # Correspondencia supuestos-riesgos
    RISK_ASSUMPTIONS_MAP = 'RISK_008'

    ALL_KEYS = [
        RISK_REGISTER, RISK_MATRIX, RISK_RESPONSE_PLAN,
        RISK_EMV_ANALYSIS, RISK_MONITORING_PLAN,
        RISK_EXECUTIVE_SUMMARY, RISK_EXPOSURE_INDEX,
        RISK_ASSUMPTIONS_MAP,
    ]

    # Dependencias de otros agentes (códigos preferidos)
    REQUIRES = []

    REQUIRES_SEMANTIC = [
        # Grupo A — Contexto (obligatorios)
        {'necesita': 'Contexto del proyecto',
         'descripcion': 'Descripcion general, sector, pais/region de ejecucion',
         'tipo': 'texto_largo', 'obligatorio': True,
         'codigo_preferido': ['PROY_001', 'DEL_001', 'DEL_002']},
        {'necesita': 'Objetivos del proyecto',
         'descripcion': 'Objetivo general y objetivos especificos del proyecto',
         'tipo': 'texto_largo', 'obligatorio': True,
         'codigo_preferido': ['OBJ_001', 'OBJ_002']},
        {'necesita': 'Poblacion beneficiaria',
         'descripcion': 'Poblacion objetivo y actores clave del proyecto',
         'tipo': 'texto_largo', 'obligatorio': True,
         'codigo_preferido': ['DEL_007', 'DEL_008', 'DEL_009']},
        {'necesita': 'Duracion del proyecto',
         'descripcion': 'Duracion planificada en meses del proyecto',
         'tipo': 'numero', 'obligatorio': True,
         'codigo_preferido': 'PROY_010'},
        {'necesita': 'Actividades del proyecto',
         'descripcion': 'Listado de actividades principales del proyecto',
         'tipo': 'lista_textos', 'obligatorio': True,
         'codigo_preferido': ['MT_001', 'MT_002']},
        # Grupo A — Contexto (opcionales)
        {'necesita': 'Presupuesto del proyecto',
         'descripcion': 'Presupuesto total y desglose por componentes',
         'tipo': 'moneda', 'obligatorio': False,
         'codigo_preferido': ['PRES_001', 'PRES_002']},
        {'necesita': 'Fuente de financiamiento',
         'descripcion': 'Financiador o convocatoria (UE, BID, USAID, etc.)',
         'tipo': 'dato_directo', 'obligatorio': False,
         'codigo_preferido': 'CONV_001'},
        # Grupo B — Estructura lógica (opcionales, desde A08)
        {'necesita': 'Supuestos del objetivo especifico',
         'descripcion': 'Supuestos criticos a nivel de OE',
         'tipo': 'lista_textos', 'obligatorio': False,
         'codigo_preferido': 'ORA_SUPUESTOS_OE'},
        {'necesita': 'Supuestos de los resultados',
         'descripcion': 'Supuestos a nivel de resultados del proyecto',
         'tipo': 'lista_textos', 'obligatorio': False,
         'codigo_preferido': 'ORA_SUPUESTOS_R'},
        # Grupo C — Entorno (opcionales)
        {'necesita': 'Analisis de actores',
         'descripcion': 'Analisis de partes interesadas del proyecto',
         'tipo': 'tabla_json', 'obligatorio': False,
         'codigo_preferido': 'ACT_001'},
    ]

    METADATA = {
        'RISK_001': {
            'descripcion': 'Registro completo de riesgos del proyecto con ID, categoria, probabilidad, impacto, severidad, estrategia de respuesta y acciones de mitigacion',
            'tipo': 'tabla_json',
            'inmutable': False,
        },
        'RISK_002': {
            'descripcion': 'Matriz de probabilidad-impacto 5x5 con posicion de cada riesgo por zona (critica, alta, media, baja)',
            'tipo': 'tabla_json',
            'inmutable': False,
        },
        'RISK_003': {
            'descripcion': 'Plan de respuesta a riesgos con estrategia, acciones de mitigacion, responsable, plazo y severidad residual',
            'tipo': 'tabla_json',
            'inmutable': False,
        },
        'RISK_004': {
            'descripcion': 'Analisis cuantitativo EMV (Valor Monetario Esperado) y reserva de contingencia sugerida',
            'tipo': 'tabla_json',
            'inmutable': False,
        },
        'RISK_005': {
            'descripcion': 'Plan de monitoreo de riesgos con frecuencia, indicadores de alerta, protocolo de escalamiento',
            'tipo': 'texto_largo',
            'inmutable': False,
        },
        'RISK_006': {
            'descripcion': 'Resumen ejecutivo narrativo del analisis de riesgos (1-2 paginas)',
            'tipo': 'texto_largo',
            'inmutable': False,
        },
        'RISK_007': {
            'descripcion': 'Indice de Exposicion al Riesgo (IER) del proyecto con interpretacion',
            'tipo': 'tabla_json',
            'inmutable': False,
        },
        'RISK_008': {
            'descripcion': 'Tabla de correspondencia entre supuestos del marco logico y riesgos identificados',
            'tipo': 'tabla_json',
            'inmutable': False,
        },
    }
