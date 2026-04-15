"""Prompts para Fase 2 — Solucion y Objetivos.

F2.1: Propuesta de Solucion
F2.2: Objetivos (OG + OEs)
F2.3: Variables (VD + VIs)
F2.4: Checklist de Calidad F2
"""

PROMPT_SOLUCION_PROPONER = """\
Eres experto en formulacion de proyectos segun estandares UE y Marco Logico (PCM).

Diagnostico completo:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}
- CONSECUENCIAS DIRECTAS: {consecuencias_directas}

CRITERIO: La solucion DEBE ser COMPREHENSIVA:
1. Resolver el PROBLEMA CENTRAL y el PROBLEMA AMPLIADO
2. Abordar al menos 3 de las CAUSAS DIRECTAS
3. Reducir al menos 3 de las CONSECUENCIAS DIRECTAS
4. Impactar la VDP de forma medible

Propone DOS tipos de solucion:

TIPO 1 - INVESTIGACION: Verbos: analizar, evaluar, determinar, identificar, medir
TIPO 2 - INTERVENCION: Verbos: mejorar, implementar, fortalecer. Positivo contrario del problema.

Propone 3 alternativas adicionales igualmente comprehensivas.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "solucion_investigacion": "...",
    "solucion_intervencion": "...",
    "alternativas": ["alt 1", "alt 2", "alt 3"],
    "causas_abordadas": ["causa 1", "causa 2", "..."],
    "consecuencias_reducidas": ["consecuencia 1", "..."],
    "recomendacion": "investigacion o intervencion",
    "justificacion_recomendacion": "..."
}}"""


PROMPT_SOLUCION_MEJORADA = """\
Con base en:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}
- CONSECUENCIAS DIRECTAS: {consecuencias_directas}
- SOLUCION PROPUESTA POR EL USUARIO: {solucion_humano}

Mejora la solucion para que sea COMPREHENSIVA (abarque mayoria de causas y consecuencias).
Sugiere 3 alternativas igualmente comprehensivas.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "solucion_mejorada": "...",
    "alternativas": ["alt 1", "alt 2", "alt 3"],
    "trazabilidad": {{
        "mejorada": ["D1", "D2", "E1"],
        "alternativa_1": ["D3", "E2"],
        "alternativa_2": ["D1", "D4"],
        "alternativa_3": ["D2", "E3"]
    }}
}}"""


PROMPT_JUSTIFICACION_SOLUCION = """\
Genera una JUSTIFICACION INTEGRAL DE LA SOLUCION en 6 secciones (40-80 palabras cada una).

Problema central: {problema}
Problema ampliado: {problema_ampliado}
VDP: {variable_dependiente_principal}
Ubicacion: {donde}
Poblacion: {quien_que}
Solucion seleccionada: {solucion_final}

Secciones: teorica, empirica, social, economica, metodologica, practica.
Tono tecnico-academico, tercera persona. NO menciones convocatoria ni UE.

{condiciones_eu}
Devuelve SOLO JSON:
{{"justificacion_teorica": "...", "justificacion_empirica": "...", \
"justificacion_social": "...", "justificacion_economica": "...", \
"justificacion_metodologica": "...", "justificacion_practica": "..."}}"""


PROMPT_TRAZABILIDAD_SOLUCION = """\
Analiza que causas aborda la solucion:

VDP: {variable_dependiente_principal}
CAUSAS DIRECTAS: {causas_directas}
CAUSAS ESTRUCTURALES: {causas_estructurales}
SOLUCION: {solucion}

Para cada causa, determina si la solucion la aborda. Devuelve codigos D1-D5, E1-E5.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "causas_abordadas": ["D1", "D3", "E1", "E4"],
    "justificacion": "Breve explicacion"
}}"""


PROMPT_OBJETIVOS_PROPONER = """\
Con base en:
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- SOLUCION: {solucion}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}

Propone un Objetivo General (OG) y 3-5 Objetivos Especificos (OEs).

REGLAS:
- OG formulado desde la VDP (NO del problema original)
- OG expresa cambio medible en la VDP
- OEs son RESULTADOS, no actividades
- EVITA verbos de actividad en OEs: implementar, construir, ejecutar, realizar, capacitar, instalar, desarrollar
- USA verbos de cambio medible: aumentar, reducir, disminuir, fortalecer
- Cada OE se traza a al menos una causa

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "og": "Objetivo general desde VDP...",
    "oes": ["OE1...", "OE2...", "OE3..."],
    "trazabilidad": {{"OE1": ["D1", "E1"], "OE2": ["D2"]}}
}}"""


PROMPT_OBJETIVOS_MEJORAR = """\
Con base en:
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- SOLUCION: {solucion}
- OG PROPUESTO: {og_humano}
- OEs PROPUESTOS: {oes_humano}
- CAUSAS DIRECTAS: {causas_directas}

Mejora el OG y los OEs. OG desde VDP, OEs como resultados.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "og_mejorado": "...",
    "oes_mejorados": ["OE1...", "OE2...", "OE3..."]
}}"""


PROMPT_OG_FORMULAR = """\
Eres experto en Marco Logico (UE/PCM).

- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- FENOMENO OBSERVABLE: {fenomeno_observable}
- SOLUCION: {solucion}

Formula el OBJETIVO GENERAL (OG) como puente entre problema y solucion.
Formula: [VERBO RESULTADO] + [VDP mejorada] + [enfoque solucion] + [poblacion/territorio]

REGLAS:
- Si investigacion: verbos de estudio (evaluar, determinar, medir)
- Si intervencion: verbos de cambio (aumentar, reducir, mejorar)
- El OG es positivo contrario del problema, medible via VDP
- NO usar verbos de actividad: implementar, construir, ejecutar, realizar, capacitar, instalar, desarrollar

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "og": "Objetivo general...",
    "coherencia_problema": "...",
    "coherencia_solucion": "...",
    "razonamiento": "..."
}}"""


PROMPT_OES_FORMULAR = """\
Eres experto en Marco Logico (UE/PCM).

- PROBLEMA: {problema}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- SOLUCION: {solucion}
- OBJETIVO GENERAL: {og_borrador}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}

Formula 3-5 Objetivos Especificos (OEs) trazables a causas.

REGLAS:
- OEs son RESULTADOS, no actividades
- EVITA: implementar, construir, ejecutar, realizar, capacitar
- USA: aumentar, reducir, mejorar, fortalecer, disminuir
- Cada OE traza a al menos una causa
- La suma de OEs explica COMO se logra el OG

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "oes": ["OE1...", "OE2...", "OE3..."],
    "trazabilidad": {{"OE1": ["D1", "E1"], "OE2": ["D2"]}},
    "nota": "Como los OEs conducen al OG"
}}"""


PROMPT_OG_REFINAR = """\
- PROBLEMA: {problema}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- SOLUCION: {solucion}
- OG BORRADOR: {og_borrador}
- OEs DEFINIDOS: {oes_texto}

Refina el OG a su VERSION FINAL, asegurando coherencia con los OEs.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "og_final": "OG final coherente con OEs y VDP...",
    "ajustes": "Descripcion de cambios realizados"
}}"""


PROMPT_JUSTIFICACION_OBJ = """\
- PROBLEMA: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- SOLUCION: {solucion}
- OG FINAL: {og_final}
- OEs: {oes_texto}

Redacta la JUSTIFICACION de la cadena de objetivos (4-6 oraciones).
Explica por que el OG responde al problema, como los OEs conducen al OG,
y el impacto esperado en la poblacion.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "justificacion": "Parrafo completo de justificacion..."
}}"""


PROMPT_VARIABLES = """\
Con base en:
- VDP OPERACIONALIZADA: {variable_dependiente_principal}
- UNIDAD DE MEDIDA VDP: {unidad_medida}
- UNIDAD DE ANALISIS: {unidad_analisis}
- SOLUCION: {solucion}
- OG: {og}
- OEs: {oes}

Sugiere VD y Variables Independientes (VIs).

REGLAS:
- VD DEBE ser la VDP operacionalizada (NO inventar nueva)
- VD misma unidad de medida que VDP
- Cada VI se asocia a un OE
- Incluir indicador, unidad y fuente de verificacion

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "vd": {{
        "nombre": "...",
        "definicion": "...",
        "indicador": "...",
        "unidad": "...",
        "fuente": "..."
    }},
    "vis": [
        {{
            "nombre": "...",
            "definicion": "...",
            "indicador": "...",
            "unidad": "...",
            "fuente": "...",
            "oe_asociado": "OE1"
        }}
    ]
}}"""


PROMPT_CHECKLIST_F2 = """\
Valida coherencia de la Fase 2:
- VDP: {variable_dependiente_principal}
- CAUSAS DIRECTAS: {causas_directas}
- SOLUCION: {solucion}
- OG: {og}
- OEs: {oes}
- VD: {vd_nombre} - {vd_definicion}
- VIs: {vis}

VALIDACIONES:
- OG formulado desde VDP (no del problema original)
- VD consistente con VDP operacionalizada
- Solucion orienta a impactar VDP

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "Checklist_F2": {{
        "OG_formulado_desde_VDP": "Si/No",
        "Solucion_aborda_causas": "Si/No",
        "OEs_son_resultados": "Si/No",
        "OEs_cubren_causas": "Si/No",
        "VD_coherente_con_VDP": "Si/No",
        "VIs_coherentes": "Si/No",
        "Medibilidad_definida": "Si/No"
    }}
}}"""
