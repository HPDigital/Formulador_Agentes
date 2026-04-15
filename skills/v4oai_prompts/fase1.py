"""Prompts para Fase 1 — Arbol del Problema.

F1.1: Causas Directas (5)
F1.2: Causas Estructurales (5 pares)
F1.3: Consecuencias Directas (5)
F1.4: Consecuencias Sistemicas (5 pares)
F1.5: Checklist de Calidad
"""

PROMPT_CAUSAS_DIRECTAS = """\
Eres experto en formulacion de proyectos y metodologia del Marco Logico.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- FENOMENO OBSERVABLE: {fenomeno_observable}

TAREA: Lista EXACTAMENTE 5 CAUSAS DIRECTAS (inmediatas) que explican por que la VDP \
se encuentra en niveles problematicos.

Las causas responden: "Por que la VDP esta en niveles bajos/negativos?"
Cada causa debe ser concreta, observable, maximo 15 palabras.
NO incluyas soluciones ni verbos de accion.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "Causas_Directas": ["causa 1", "causa 2", "causa 3", "causa 4", "causa 5"]
}}"""


PROMPT_CAUSAS_ESTRUCTURALES = """\
Eres experto en formulacion de proyectos y analisis causal.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- CAUSAS DIRECTAS: {causas_directas}

TAREA: Para CADA causa directa, identifica UNA causa estructural (de fondo).
Son factores de largo plazo: gobernanza, politicas, capacidades institucionales, normas.

{condiciones_eu}
Devuelve SOLO JSON con exactamente 5 elementos:
{{
    "Causas_Estructurales": [
        {{"Causa_Directa": "...", "Causa_Estructural": "factor estructural"}},
        {{"Causa_Directa": "...", "Causa_Estructural": "..."}},
        {{"Causa_Directa": "...", "Causa_Estructural": "..."}},
        {{"Causa_Directa": "...", "Causa_Estructural": "..."}},
        {{"Causa_Directa": "...", "Causa_Estructural": "..."}}
    ]
}}"""


PROMPT_CONSECUENCIAS_DIRECTAS = """\
Eres experto en formulacion de proyectos y analisis de impacto.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- FENOMENO OBSERVABLE: {fenomeno_observable}

TAREA: Lista EXACTAMENTE 5 CONSECUENCIAS DIRECTAS producidas porque la VDP \
se encuentra en niveles problematicos.

Las consecuencias responden: "Que ocurre porque la VDP esta en niveles negativos?"
Efectos observables e inmediatos sobre la poblacion o el territorio.
Frases cortas, maximo 15 palabras.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "Consecuencias_Directas": ["efecto 1", "efecto 2", "efecto 3", "efecto 4", "efecto 5"]
}}"""


PROMPT_CONSECUENCIAS_SISTEMICAS = """\
Eres experto en formulacion de proyectos y analisis sistemico.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- CONSECUENCIAS DIRECTAS: {consecuencias_directas}

TAREA: Para CADA consecuencia directa, identifica UNA consecuencia sistemica \
(efectos de mediano y largo plazo sobre el sistema).

{condiciones_eu}
Devuelve SOLO JSON con exactamente 5 elementos:
{{
    "Consecuencias_Sistemicas": [
        {{"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "efecto sistemico"}},
        {{"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."}},
        {{"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."}},
        {{"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."}},
        {{"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."}}
    ]
}}"""


PROMPT_CHECKLIST = """\
Valida coherencia del arbol:
- PROBLEMA: {problema}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}
- CONSECUENCIAS DIRECTAS: {consecuencias_directas}
- CONSECUENCIAS SISTEMICAS: {consecuencias_sistemicas}

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "Checklist_Arbol": {{
        "Problema_sin_soluciones": "Si/No",
        "Causas_son_causas": "Si/No",
        "Consecuencias_son_consecuencias": "Si/No",
        "Consistencia_donde_poblacion": "Si/No",
        "Enunciados_observables_medibles": "Si/No"
    }}
}}"""
