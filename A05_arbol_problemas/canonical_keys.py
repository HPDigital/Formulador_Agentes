"""Claves canonicas del Agente A04 — Arbol de Problemas."""
import re


class K:
    PROB_PC = 'PROB_PC'
    PROB_PC_AMPLIADO = 'PROB_PC_AMPLIADO'
    PROB_CD_01 = 'PROB_CD_01'
    PROB_CD_02 = 'PROB_CD_02'
    PROB_CD_03 = 'PROB_CD_03'
    PROB_CD_04 = 'PROB_CD_04'
    PROB_CD_05 = 'PROB_CD_05'
    PROB_CE_01 = 'PROB_CE_01'
    PROB_CE_02 = 'PROB_CE_02'
    PROB_CE_03 = 'PROB_CE_03'
    PROB_CE_04 = 'PROB_CE_04'
    PROB_CE_05 = 'PROB_CE_05'
    PROB_CSD_01 = 'PROB_CSD_01'
    PROB_CSD_02 = 'PROB_CSD_02'
    PROB_CSD_03 = 'PROB_CSD_03'
    PROB_CSD_04 = 'PROB_CSD_04'
    PROB_CSD_05 = 'PROB_CSD_05'
    PROB_CSI_01 = 'PROB_CSI_01'
    PROB_CSI_02 = 'PROB_CSI_02'
    PROB_CSI_03 = 'PROB_CSI_03'
    PROB_CSI_04 = 'PROB_CSI_04'
    PROB_CSI_05 = 'PROB_CSI_05'

    ALL_KEYS = [
        PROB_PC, PROB_PC_AMPLIADO,
        PROB_CD_01, PROB_CD_02, PROB_CD_03, PROB_CD_04, PROB_CD_05,
        PROB_CE_01, PROB_CE_02, PROB_CE_03, PROB_CE_04, PROB_CE_05,
        PROB_CSD_01, PROB_CSD_02, PROB_CSD_03, PROB_CSD_04, PROB_CSD_05,
        PROB_CSI_01, PROB_CSI_02, PROB_CSI_03, PROB_CSI_04, PROB_CSI_05,
    ]

    ITEM_KEYS = [k for k in ALL_KEYS if k not in ('PROB_PC', 'PROB_PC_AMPLIADO')]

    REQUIRES = []

    OPTIONAL = ['CONV_013']

    REQUIRES_SEMANTIC = [
        {'necesita': 'Problema corto de la delimitacion', 'descripcion': 'Enunciado corto del problema principal, 15-25 palabras', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'DEL_014'},
        {'necesita': 'Problema ampliado con datos cuantitativos', 'descripcion': 'Version ampliada del problema con cifras y contexto, 60-100 palabras', 'tipo': 'texto_largo', 'obligatorio': True, 'codigo_preferido': 'DEL_015'},
        {'necesita': 'Poblacion del area de intervencion', 'descripcion': 'Numero total de habitantes del area de intervencion', 'tipo': 'numero', 'obligatorio': True, 'codigo_preferido': 'DEL_007'},
        {'necesita': 'Beneficiarios directos del proyecto', 'descripcion': 'Numero estimado de beneficiarios directos', 'tipo': 'numero', 'obligatorio': True, 'codigo_preferido': 'DEL_008'},
        {'necesita': 'Zona del area de intervencion', 'descripcion': 'Zona o comunidades del area de intervencion', 'tipo': 'texto_corto', 'obligatorio': True, 'codigo_preferido': 'DEL_005'},
        {'necesita': 'Pais de ejecucion del proyecto', 'descripcion': 'Nombre del pais donde se ejecuta el proyecto', 'tipo': 'dato_directo', 'obligatorio': True, 'codigo_preferido': 'PROY_005'},
        {'necesita': 'Sectores prioritarios de la convocatoria', 'descripcion': 'Sectores tematicos priorizados por el financiador', 'tipo': 'lista_textos', 'obligatorio': False, 'codigo_preferido': 'CONV_013'},
    ]

    METADATA = {
        'PROB_PC': {'descripcion': 'Problema central del proyecto formulado como estado negativo observable, entre 25-40 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_PC_AMPLIADO': {'descripcion': 'Version ampliada del problema central con datos cuantitativos y contexto geografico, 60-100 palabras', 'tipo': 'texto_largo', 'inmutable': True},
        'PROB_CD_01': {'descripcion': 'Primera causa directa del problema central, estado negativo observable, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CD_02': {'descripcion': 'Segunda causa directa del problema central, estado negativo observable, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CD_03': {'descripcion': 'Tercera causa directa del problema central, estado negativo observable, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CD_04': {'descripcion': 'Cuarta causa directa del problema central, estado negativo observable, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CD_05': {'descripcion': 'Quinta causa directa del problema central, estado negativo observable, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CE_01': {'descripcion': 'Primera causa estructural (raiz profunda) de la causa directa 01, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CE_02': {'descripcion': 'Segunda causa estructural de la causa directa 02, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CE_03': {'descripcion': 'Tercera causa estructural de la causa directa 03, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CE_04': {'descripcion': 'Cuarta causa estructural de la causa directa 04, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CE_05': {'descripcion': 'Quinta causa estructural de la causa directa 05, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSD_01': {'descripcion': 'Primera consecuencia directa del problema central, efecto inmediato, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSD_02': {'descripcion': 'Segunda consecuencia directa del problema central, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSD_03': {'descripcion': 'Tercera consecuencia directa del problema central, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSD_04': {'descripcion': 'Cuarta consecuencia directa del problema central, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSD_05': {'descripcion': 'Quinta consecuencia directa del problema central, max 15 palabras', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSI_01': {'descripcion': 'Primera consecuencia sistemica de largo plazo de la consecuencia directa 01', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSI_02': {'descripcion': 'Segunda consecuencia sistemica de largo plazo de la consecuencia directa 02', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSI_03': {'descripcion': 'Tercera consecuencia sistemica de largo plazo de la consecuencia directa 03', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSI_04': {'descripcion': 'Cuarta consecuencia sistemica de largo plazo de la consecuencia directa 04', 'tipo': 'texto_corto', 'inmutable': True},
        'PROB_CSI_05': {'descripcion': 'Quinta consecuencia sistemica de largo plazo de la consecuencia directa 05', 'tipo': 'texto_corto', 'inmutable': True},
    }

    # Regex patterns for anti-solution detection (C2 ampliado)
    PATRONES_ANTI_SOLUCION = [
        r'(?i)^falta\s+de\s+',
        r'(?i)^falta[n]?\s+',
        r'(?i)^no\s+existe[n]?\s+',
        r'(?i)^no\s+hay\s+',
        r'(?i)^ausencia\s+de\s+',
        r'(?i)^carencia\s+de\s+',
        r'(?i)^inexistencia\s+de\s+',
        r'(?i)^d[eé]ficit\s+de\s+(?!.*\d)',
        r'(?i)^no\s+se\s+cuenta\s+con\s+',
        r'(?i)^no\s+se\s+dispone\s+de\s+',
        r'(?i)^se\s+necesita[n]?\s+',
        r'(?i)^se\s+requiere[n]?\s+',
        r'(?i)^sin\s+acceso\s+a\s+',
        r'(?i)^limitad[oa]s?\s+(?!.*\d)',
        r'(?i)^escas[oa]s?\s+(?!.*\d)',
    ]

    # Palabras prohibidas legacy (verbos de actividad en cualquier posicion)
    PROHIBITED_WORDS = [
        'implementar', 'construir', 'capacitar', 'dotar', 'instalar',
        'crear', 'establecer', 'desarrollar', 'mejorar', 'fortalecer',
        'ejecutar', 'realizar',
    ]


def check_anti_solution(text: str) -> str | None:
    """Retorna el patron detectado si el texto es solucion disfrazada. None si limpio."""
    for pattern in K.PATRONES_ANTI_SOLUCION:
        match = re.search(pattern, text.strip())
        if match:
            return match.group()
    return None
