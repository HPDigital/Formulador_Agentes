"""Claves canonicas del Agente A05c — Objetivos, Resultados y Actividades.

Transforma la estrategia seleccionada (A05b) en la logica de intervencion
completa: OG, OE, Resultados con IOV/FdV/metas, y Actividades con RRHH,
recursos, cronograma y presupuesto por actividad.
"""


class K:
    # ── Objetivo General ──
    ORA_OG = 'ORA_OG'
    ORA_OG_IOV = 'ORA_OG_IOV'
    ORA_OG_FDV = 'ORA_OG_FDV'

    # ── Objetivos Especificos (3-5 OEs) ──
    ORA_OE = 'ORA_OE'  # retrocompat: OE unico (legacy)
    ORA_OE_IOV = 'ORA_OE_IOV'
    ORA_OE_FDV = 'ORA_OE_FDV'
    ORA_OE_LINEA_BASE = 'ORA_OE_LINEA_BASE'
    ORA_OE_META = 'ORA_OE_META'

    # OEs individuales (nueva estructura: minimo 3, maximo 5)
    ORA_OE_01 = 'ORA_OE_01'
    ORA_OE_01_IOV = 'ORA_OE_01_IOV'
    ORA_OE_01_FDV = 'ORA_OE_01_FDV'
    ORA_OE_01_LINEA_BASE = 'ORA_OE_01_LINEA_BASE'
    ORA_OE_01_META = 'ORA_OE_01_META'

    ORA_OE_02 = 'ORA_OE_02'
    ORA_OE_02_IOV = 'ORA_OE_02_IOV'
    ORA_OE_02_FDV = 'ORA_OE_02_FDV'
    ORA_OE_02_LINEA_BASE = 'ORA_OE_02_LINEA_BASE'
    ORA_OE_02_META = 'ORA_OE_02_META'

    ORA_OE_03 = 'ORA_OE_03'
    ORA_OE_03_IOV = 'ORA_OE_03_IOV'
    ORA_OE_03_FDV = 'ORA_OE_03_FDV'
    ORA_OE_03_LINEA_BASE = 'ORA_OE_03_LINEA_BASE'
    ORA_OE_03_META = 'ORA_OE_03_META'

    ORA_OE_04 = 'ORA_OE_04'
    ORA_OE_04_IOV = 'ORA_OE_04_IOV'
    ORA_OE_04_FDV = 'ORA_OE_04_FDV'
    ORA_OE_04_LINEA_BASE = 'ORA_OE_04_LINEA_BASE'
    ORA_OE_04_META = 'ORA_OE_04_META'

    ORA_OE_05 = 'ORA_OE_05'
    ORA_OE_05_IOV = 'ORA_OE_05_IOV'
    ORA_OE_05_FDV = 'ORA_OE_05_FDV'
    ORA_OE_05_LINEA_BASE = 'ORA_OE_05_LINEA_BASE'
    ORA_OE_05_META = 'ORA_OE_05_META'

    # ── Resultados (R1-R5) ──
    ORA_R1 = 'ORA_R1'
    ORA_R1_IOV = 'ORA_R1_IOV'
    ORA_R1_FDV = 'ORA_R1_FDV'
    ORA_R1_LINEA_BASE = 'ORA_R1_LINEA_BASE'
    ORA_R1_META = 'ORA_R1_META'
    ORA_R1_HITOS = 'ORA_R1_HITOS'

    ORA_R2 = 'ORA_R2'
    ORA_R2_IOV = 'ORA_R2_IOV'
    ORA_R2_FDV = 'ORA_R2_FDV'
    ORA_R2_LINEA_BASE = 'ORA_R2_LINEA_BASE'
    ORA_R2_META = 'ORA_R2_META'
    ORA_R2_HITOS = 'ORA_R2_HITOS'

    ORA_R3 = 'ORA_R3'
    ORA_R3_IOV = 'ORA_R3_IOV'
    ORA_R3_FDV = 'ORA_R3_FDV'
    ORA_R3_LINEA_BASE = 'ORA_R3_LINEA_BASE'
    ORA_R3_META = 'ORA_R3_META'
    ORA_R3_HITOS = 'ORA_R3_HITOS'

    ORA_R4 = 'ORA_R4'
    ORA_R4_IOV = 'ORA_R4_IOV'
    ORA_R4_FDV = 'ORA_R4_FDV'
    ORA_R4_LINEA_BASE = 'ORA_R4_LINEA_BASE'
    ORA_R4_META = 'ORA_R4_META'
    ORA_R4_HITOS = 'ORA_R4_HITOS'

    ORA_R5 = 'ORA_R5'
    ORA_R5_IOV = 'ORA_R5_IOV'
    ORA_R5_FDV = 'ORA_R5_FDV'
    ORA_R5_LINEA_BASE = 'ORA_R5_LINEA_BASE'
    ORA_R5_META = 'ORA_R5_META'
    ORA_R5_HITOS = 'ORA_R5_HITOS'

    # ── Actividades por resultado (codificacion A[R].[N]) ──
    ORA_ACT_1_1 = 'ORA_ACT_1_1'
    ORA_ACT_1_2 = 'ORA_ACT_1_2'
    ORA_ACT_1_3 = 'ORA_ACT_1_3'
    ORA_ACT_1_4 = 'ORA_ACT_1_4'

    ORA_ACT_2_1 = 'ORA_ACT_2_1'
    ORA_ACT_2_2 = 'ORA_ACT_2_2'
    ORA_ACT_2_3 = 'ORA_ACT_2_3'
    ORA_ACT_2_4 = 'ORA_ACT_2_4'

    ORA_ACT_3_1 = 'ORA_ACT_3_1'
    ORA_ACT_3_2 = 'ORA_ACT_3_2'
    ORA_ACT_3_3 = 'ORA_ACT_3_3'
    ORA_ACT_3_4 = 'ORA_ACT_3_4'

    ORA_ACT_4_1 = 'ORA_ACT_4_1'
    ORA_ACT_4_2 = 'ORA_ACT_4_2'

    ORA_ACT_5_1 = 'ORA_ACT_5_1'
    ORA_ACT_5_2 = 'ORA_ACT_5_2'

    # ── RRHH y recursos ──
    ORA_RRHH_ESTRUCTURA = 'ORA_RRHH_ESTRUCTURA'
    ORA_RRHH_CONSULTORES = 'ORA_RRHH_CONSULTORES'

    # ── Cronograma y presupuesto ──
    ORA_CRONOGRAMA = 'ORA_CRONOGRAMA'
    ORA_PRESUPUESTO_POR_RESULTADO = 'ORA_PRESUPUESTO_R'
    ORA_PRESUPUESTO_TOTAL = 'ORA_PRESUPUESTO_TOTAL'

    # ── Supuestos y condiciones previas ──
    ORA_SUPUESTOS_OE = 'ORA_SUPUESTOS_OE'
    ORA_SUPUESTOS_R = 'ORA_SUPUESTOS_R'
    ORA_CONDICIONES_PREVIAS = 'ORA_CONDICIONES_PREVIAS'

    # ── Coherencia logica ──
    ORA_TEST_IF_THEN = 'ORA_TEST_IF_THEN'

    # ── Agregaciones ──
    OG_KEYS = [ORA_OG, ORA_OG_IOV, ORA_OG_FDV]

    OE_KEYS = [ORA_OE, ORA_OE_IOV, ORA_OE_FDV, ORA_OE_LINEA_BASE, ORA_OE_META]

    def _oe_keys(n):
        return [f'ORA_OE_{n:02d}', f'ORA_OE_{n:02d}_IOV', f'ORA_OE_{n:02d}_FDV',
                f'ORA_OE_{n:02d}_LINEA_BASE', f'ORA_OE_{n:02d}_META']

    OE_MULTI_KEYS = (_oe_keys(1) + _oe_keys(2) + _oe_keys(3) +
                     _oe_keys(4) + _oe_keys(5))

    def _r_keys(n):
        return [f'ORA_R{n}', f'ORA_R{n}_IOV', f'ORA_R{n}_FDV',
                f'ORA_R{n}_LINEA_BASE', f'ORA_R{n}_META', f'ORA_R{n}_HITOS']

    R_KEYS = (_r_keys(1) + _r_keys(2) + _r_keys(3) + _r_keys(4) + _r_keys(5))

    ACT_KEYS = [
        ORA_ACT_1_1, ORA_ACT_1_2, ORA_ACT_1_3, ORA_ACT_1_4,
        ORA_ACT_2_1, ORA_ACT_2_2, ORA_ACT_2_3, ORA_ACT_2_4,
        ORA_ACT_3_1, ORA_ACT_3_2, ORA_ACT_3_3, ORA_ACT_3_4,
        ORA_ACT_4_1, ORA_ACT_4_2,
        ORA_ACT_5_1, ORA_ACT_5_2,
    ]

    OPERATIVO_KEYS = [
        ORA_RRHH_ESTRUCTURA, ORA_RRHH_CONSULTORES,
        ORA_CRONOGRAMA, ORA_PRESUPUESTO_POR_RESULTADO, ORA_PRESUPUESTO_TOTAL,
        ORA_SUPUESTOS_OE, ORA_SUPUESTOS_R, ORA_CONDICIONES_PREVIAS,
        ORA_TEST_IF_THEN,
    ]

    ALL_KEYS = OG_KEYS + OE_KEYS + OE_MULTI_KEYS + R_KEYS + ACT_KEYS + OPERATIVO_KEYS

    # Requiere la estrategia seleccionada (A05b) + arbol de objetivos (A05)
    REQUIRES = []

    OPTIONAL = [
        'OBJ_MD_04', 'OBJ_MD_05',
        'OBJ_FD_01', 'OBJ_FD_02', 'OBJ_FD_03', 'OBJ_FD_04', 'OBJ_FD_05',
        'EST_LOGICA_R2', 'EST_LOGICA_R3', 'EST_LOGICA_R4', 'EST_LOGICA_R5',
        'EST_SUPUESTOS', 'EST_RIESGOS',
        'CONV_013', 'CONV_016', 'CONV_018',
        'PROY_003', 'PROY_004', 'PROY_005',
        'DEL_005', 'DEL_007', 'DEL_008',
        'PROB_PC', 'PROB_PC_AMPLIADO',
    ]

    REQUIRES_SEMANTIC = [
        {'necesita': 'Nombre de la estrategia seleccionada', 'descripcion': 'Nombre descriptivo de la estrategia optima', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'EST_SELECCIONADA_NOMBRE'},
        {'necesita': 'Justificacion de la estrategia', 'descripcion': 'Justificacion tecnica de la seleccion', 'tipo': 'texto_largo', 'obligatorio': True, 'codigo_preferido': 'EST_SELECCIONADA_JUST'},
        {'necesita': 'Objetivo general de la logica de intervencion', 'descripcion': 'Borrador del OG derivado de la estrategia', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'EST_LOGICA_OG'},
        {'necesita': 'Objetivo especifico de la logica', 'descripcion': 'Borrador del OE derivado de la estrategia', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'EST_LOGICA_OE'},
        {'necesita': 'Resultado esperado 1', 'descripcion': 'Primer resultado de la logica de intervencion', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'EST_LOGICA_R1'},
        {'necesita': 'Alcance de la estrategia', 'descripcion': 'Elementos dentro del alcance', 'tipo': 'lista_textos', 'obligatorio': True, 'codigo_preferido': 'EST_SCOPE_DENTRO'},
        {'necesita': 'Objetivo central del arbol', 'descripcion': 'Inversion positiva del problema central', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'OBJ_001'},
        {'necesita': 'Medios directos principales', 'descripcion': 'Primeros 3 medios directos del arbol', 'tipo': 'lista_textos', 'obligatorio': True, 'codigo_preferido': ['OBJ_MD_01', 'OBJ_MD_02', 'OBJ_MD_03']},
        {'necesita': 'Resultados adicionales', 'descripcion': 'Resultados R2-R5 de la logica', 'tipo': 'lista_textos', 'obligatorio': False, 'codigo_preferido': ['EST_LOGICA_R2', 'EST_LOGICA_R3', 'EST_LOGICA_R4', 'EST_LOGICA_R5']},
        {'necesita': 'Presupuesto maximo', 'descripcion': 'Presupuesto maximo del proyecto', 'tipo': 'moneda', 'obligatorio': False, 'codigo_preferido': 'PROY_003'},
        {'necesita': 'Duracion del proyecto', 'descripcion': 'Duracion en meses', 'tipo': 'numero', 'obligatorio': False, 'codigo_preferido': 'PROY_004'},
    ]

    METADATA = {
        'ORA_OG': {'descripcion': 'Objetivo general del proyecto con formulacion definitiva', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OG_IOV': {'descripcion': 'Indicador objetivamente verificable del objetivo general', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OG_FDV': {'descripcion': 'Fuente de verificacion del indicador del objetivo general', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE': {'descripcion': 'Objetivo especifico unico (legacy, retrocompat)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_IOV': {'descripcion': 'IOV del OE unico (legacy)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_FDV': {'descripcion': 'FdV del OE unico (legacy)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_LINEA_BASE': {'descripcion': 'Linea base del OE unico (legacy)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_META': {'descripcion': 'Meta del OE unico (legacy)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_01': {'descripcion': 'Objetivo especifico 1 del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_01_IOV': {'descripcion': 'Indicador verificable del OE1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_01_FDV': {'descripcion': 'Fuente de verificacion del OE1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_01_LINEA_BASE': {'descripcion': 'Linea base del OE1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_01_META': {'descripcion': 'Meta del OE1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_02': {'descripcion': 'Objetivo especifico 2 del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_02_IOV': {'descripcion': 'Indicador verificable del OE2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_02_FDV': {'descripcion': 'Fuente de verificacion del OE2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_02_LINEA_BASE': {'descripcion': 'Linea base del OE2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_02_META': {'descripcion': 'Meta del OE2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_03': {'descripcion': 'Objetivo especifico 3 del proyecto', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_03_IOV': {'descripcion': 'Indicador verificable del OE3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_03_FDV': {'descripcion': 'Fuente de verificacion del OE3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_03_LINEA_BASE': {'descripcion': 'Linea base del OE3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_03_META': {'descripcion': 'Meta del OE3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_04': {'descripcion': 'Objetivo especifico 4 del proyecto (opcional)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_04_IOV': {'descripcion': 'Indicador verificable del OE4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_04_FDV': {'descripcion': 'Fuente de verificacion del OE4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_04_LINEA_BASE': {'descripcion': 'Linea base del OE4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_04_META': {'descripcion': 'Meta del OE4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_05': {'descripcion': 'Objetivo especifico 5 del proyecto (opcional)', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_05_IOV': {'descripcion': 'Indicador verificable del OE5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_05_FDV': {'descripcion': 'Fuente de verificacion del OE5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_05_LINEA_BASE': {'descripcion': 'Linea base del OE5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_OE_05_META': {'descripcion': 'Meta del OE5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R1': {'descripcion': 'Resultado esperado 1 con formulacion definitiva', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R1_IOV': {'descripcion': 'Indicador verificable del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R1_FDV': {'descripcion': 'Fuente de verificacion del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R1_LINEA_BASE': {'descripcion': 'Linea base del indicador del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R1_META': {'descripcion': 'Meta cuantitativa del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R1_HITOS': {'descripcion': 'Hitos intermedios del resultado 1 con fechas', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_R2': {'descripcion': 'Resultado esperado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R2_IOV': {'descripcion': 'Indicador verificable del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R2_FDV': {'descripcion': 'Fuente de verificacion del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R2_LINEA_BASE': {'descripcion': 'Linea base del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R2_META': {'descripcion': 'Meta del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R2_HITOS': {'descripcion': 'Hitos del resultado 2', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_R3': {'descripcion': 'Resultado esperado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R3_IOV': {'descripcion': 'Indicador verificable del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R3_FDV': {'descripcion': 'Fuente de verificacion del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R3_LINEA_BASE': {'descripcion': 'Linea base del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R3_META': {'descripcion': 'Meta del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R3_HITOS': {'descripcion': 'Hitos del resultado 3', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_R4': {'descripcion': 'Resultado esperado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R4_IOV': {'descripcion': 'Indicador verificable del resultado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R4_FDV': {'descripcion': 'Fuente de verificacion del resultado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R4_LINEA_BASE': {'descripcion': 'Linea base del resultado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R4_META': {'descripcion': 'Meta del resultado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R4_HITOS': {'descripcion': 'Hitos del resultado 4', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_R5': {'descripcion': 'Resultado esperado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R5_IOV': {'descripcion': 'Indicador verificable del resultado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R5_FDV': {'descripcion': 'Fuente de verificacion del resultado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R5_LINEA_BASE': {'descripcion': 'Linea base del resultado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R5_META': {'descripcion': 'Meta del resultado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_R5_HITOS': {'descripcion': 'Hitos del resultado 5', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_ACT_1_1': {'descripcion': 'Actividad 1.1 del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_1_2': {'descripcion': 'Actividad 1.2 del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_1_3': {'descripcion': 'Actividad 1.3 del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_1_4': {'descripcion': 'Actividad 1.4 del resultado 1', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_2_1': {'descripcion': 'Actividad 2.1 del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_2_2': {'descripcion': 'Actividad 2.2 del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_2_3': {'descripcion': 'Actividad 2.3 del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_2_4': {'descripcion': 'Actividad 2.4 del resultado 2', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_3_1': {'descripcion': 'Actividad 3.1 del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_3_2': {'descripcion': 'Actividad 3.2 del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_3_3': {'descripcion': 'Actividad 3.3 del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_3_4': {'descripcion': 'Actividad 3.4 del resultado 3', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_4_1': {'descripcion': 'Actividad 4.1 del resultado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_4_2': {'descripcion': 'Actividad 4.2 del resultado 4', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_5_1': {'descripcion': 'Actividad 5.1 del resultado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_ACT_5_2': {'descripcion': 'Actividad 5.2 del resultado 5', 'tipo': 'texto_corto', 'inmutable': True},
        'ORA_RRHH_ESTRUCTURA': {'descripcion': 'Estructura de recursos humanos: equipo tecnico, perfiles, funciones', 'tipo': 'tabla_json', 'inmutable': True},
        'ORA_RRHH_CONSULTORES': {'descripcion': 'Consultores externos: perfiles, duracion, productos', 'tipo': 'tabla_json', 'inmutable': True},
        'ORA_CRONOGRAMA': {'descripcion': 'Cronograma de actividades con fechas de inicio y fin', 'tipo': 'tabla_json', 'inmutable': True},
        'ORA_PRESUPUESTO_R': {'descripcion': 'Presupuesto desglosado por resultado esperado', 'tipo': 'tabla_json', 'inmutable': True},
        'ORA_PRESUPUESTO_TOTAL': {'descripcion': 'Presupuesto total consolidado del proyecto', 'tipo': 'moneda', 'inmutable': True},
        'ORA_SUPUESTOS_OE': {'descripcion': 'Supuestos criticos a nivel de objetivo especifico', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_SUPUESTOS_R': {'descripcion': 'Supuestos criticos a nivel de resultados', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_CONDICIONES_PREVIAS': {'descripcion': 'Condiciones previas antes de iniciar el proyecto', 'tipo': 'lista_textos', 'inmutable': True},
        'ORA_TEST_IF_THEN': {'descripcion': 'Test SI-ENTONCES para validar la cadena de resultados', 'tipo': 'texto_largo', 'inmutable': True},
    }
