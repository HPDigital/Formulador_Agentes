"""Prompts para Fase 0 — Delimitacion del Problema.

F0.1 (Donde) y F0.2 (Quien): sin IA.
F0.3 (Problema): refinar + ampliar.
F0.4 (Operacionalizacion): 6 pasos secuenciales.
"""

# ── F0.3: Problema ──────────────────────────────────────────────

PROMPT_REFINAR_PROBLEMA = """\
Lee el siguiente enunciado de problema escrito por un usuario:

ENUNCIADO ORIGINAL: {problema_original}
DONDE: {donde}
POBLACION: {quien_que}

Tu tarea es REFINAR el enunciado a una frase CONCRETA de entre 25 y 40 PALABRAS que:
1. Describa UNICAMENTE el problema (situacion negativa observable)
2. Sea MEDIBLE y sirva para derivar una variable dependiente
3. NO contenga soluciones, causas, contexto ni poblacion (eso ya esta en otros campos)
4. NO use "falta de", "ausencia de", "no hay" (esas son soluciones disfrazadas)
5. Use un sustantivo + adjetivo negativo o una condicion medible
6. Sea lo suficientemente descriptiva para capturar la complejidad del problema. MINIMO 25 palabras.
7. NO contenga ninguna de estas 18 palabras prohibidas: implementar, construir, capacitar,
   dotar, instalar, crear, establecer, desarrollar, mejorar, fortalecer, ejecutar, realizar,
   "falta de", "ausencia de", "carencia de", "inexistencia de", "no hay", "no existe".

EJEMPLOS (nota que tienen entre 25 y 40 palabras):
- "Altas tasas de exclusion economica y social de mujeres y jovenes rurales del municipio de Vila Vila caracterizadas por limitado acceso a recursos productivos y oportunidades de emprendimiento sostenible" (30 palabras)
- "Persistente degradacion de suelos agricolas en comunidades rurales del Altiplano boliviano que comprometen la seguridad alimentaria y los medios de vida de 2500 familias campesinas quechua-hablantes" (28 palabras)
- "Elevadas tasas de desercion escolar en nivel secundario de comunidades rurales dispersas del departamento de Cochabamba asociadas a barreras economicas de genero y distancia geografica" (26 palabras)

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "problema_refinado": "frase de maximo 20 palabras",
    "explicacion": "breve explicacion de por que esta version es mejor para derivar la VD"
}}"""


PROMPT_PROBLEMA_AMPLIADO = """\
Eres experto en diagnostico territorial y formulacion de proyectos de desarrollo.

Datos del caso (Fase 0.1 - Delimitacion geografica):
- PAIS: {f0_pais}
- DEPARTAMENTO: {f0_departamento}
- PROVINCIA: {f0_provincia}
- CANTON: {f0_canton}
- DELIMITACIONES ESPACIALES: {donde}

Datos del caso (Fase 0.2 - Poblacion objetivo y cuantificacion):
- POBLACION OBJETIVO (con cuantificacion): {quien_que}

Problema (Fase 0.3):
- PROBLEMA CENTRAL: {problema}
- DESCRIPCION ADICIONAL DEL FORMULADOR: {descripcion_adicional}

TAREA: Redacta el PROBLEMA AMPLIADO, una descripcion contextualizada del problema central.

El Problema Ampliado DEBE incluir los tres elementos siguientes:
1. CONTEXTO GEOGRAFICO: Caracteristicas relevantes del lugar
2. EL PROBLEMA CENTRAL en toda su dimension y magnitud actual
3. HISTORICO DEL PROBLEMA: Tendencia o evolucion del problema en ese territorio

RESTRICCIONES:
- Entre 50 y 100 palabras exactamente
- En tercera persona, lenguaje tecnico pero comprensible
- NO incluir soluciones, propuestas ni intervenciones

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "problema_ampliado": "Texto del Problema Ampliado (50-100 palabras)",
    "palabras": 0,
    "contexto_geografico": "Elemento geografico incluido",
    "tendencia_historica": "Elemento historico incluido"
}}"""


# ── F0.4: Operacionalizacion (6 pasos) ─────────────────────────

PROMPT_OP_PASO1_FENOMENO = """\
Eres experto en metodologia de proyectos de desarrollo.

Dado el siguiente diagnostico:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}

PASO 1 - Identifica el FENOMENO OBSERVABLE subyacente al problema.
El fenomeno observable es la manifestacion concreta y visible del problema.
NO es una solucion, NO es una causa, NO repite el problema palabra por palabra.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "fenomeno_observable": "Descripcion concreta del fenomeno subyacente (1-2 oraciones)",
    "explicacion": "Por que este es el fenomeno y no otro"
}}"""


PROMPT_OP_PASO2_VDP = """\
Eres experto en metodologia de proyectos de desarrollo e investigacion.

Diagnostico del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- FENOMENO OBSERVABLE (Paso 1): {fenomeno_observable}

PASO 2 - Define la VARIABLE DEPENDIENTE PRINCIPAL (VDP).
La VDP es el nombre tecnico y preciso de lo que se va a medir.
Debe ser una frase sustantiva (no verbo), cuantificable y especifica.
Es la "columna vertebral" de todo el proyecto.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "variable_dependiente_principal": "Nombre tecnico de la VDP (frase sustantiva medible)",
    "explicacion": "Por que esta variable captura la esencia del fenomeno y es medible"
}}"""


PROMPT_OP_PASO3_UNIDAD_MEDIDA = """\
Eres experto en metodologia cuantitativa de proyectos.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- FENOMENO OBSERVABLE: {fenomeno_observable}
- VDP: {variable_dependiente_principal}

PASO 3 - Define la UNIDAD DE MEDIDA de la VDP.
La unidad de medida es la escala numerica en que se expresa la VDP.
Debe ser ESPECIFICA y permitir calcular la brecha actual vs deseada.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "unidad_medida": "Unidad especifica (ej: %, casos/mes, puntos, unidades/periodo)",
    "justificacion": "Por que esta unidad permite medir el cambio en la VDP"
}}"""


PROMPT_OP_PASO4_UNIDAD_ANALISIS = """\
Eres experto en metodologia de investigacion y proyectos.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}

PASO 4 - Define la UNIDAD DE ANALISIS.
La unidad de analisis es la entidad CONCRETA sobre la cual se hara la medicion.
Es diferente de la "poblacion objetivo" (que es mas amplia).

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "unidad_analisis": "Descripcion concreta de la unidad de analisis",
    "justificacion": "Por que esta es la unidad adecuada para medir la VDP"
}}"""


PROMPT_OP_PASO5_OPCIONES = """\
Eres experto en disenio de indicadores y medicion de proyectos.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- UNIDAD DE ANALISIS: {unidad_analisis}

PASO 5 - Propone 2 a 4 OPCIONES DE MEDICION para la VDP.
Cada opcion describe como se recolectaran los datos en la practica.

{condiciones_eu}
Devuelve SOLO JSON con 2 a 4 opciones:
{{
    "opciones": [
        {{
            "nombre": "Nombre corto",
            "metodo": "Como se mide concretamente",
            "unidad": "{unidad_medida}",
            "ventaja": "Principal ventaja",
            "limitacion": "Principal limitacion",
            "recomendada": true
        }}
    ],
    "recomendacion_general": "Cual opcion usar y por que"
}}"""


PROMPT_OP_PASO6_JUSTIFICACION = """\
Eres experto senior en formulacion de proyectos y metodologia de investigacion.

Datos completos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- FENOMENO OBSERVABLE: {fenomeno_observable}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- UNIDAD DE ANALISIS: {unidad_analisis}
- OPCIONES DE MEDICION: {opciones_medicion}

PASO 6 - Redacta la JUSTIFICACION de la VDP.
La justificacion debe ser un parrafo coherente (4-6 oraciones) que demuestre que la VDP es:
cuantificable, medible, sensible a la intervencion, relevante y alcanzable.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "justificacion_variable": "Parrafo completo de justificacion (4-6 oraciones cohesivas)",
    "resumen_operacionalizacion": "Una sola frase que resume toda la operacionalizacion"
}}"""


# ── Campos de formulario F0.1 ───────────────────────────────────
DONDE_FIELDS = [
    {"name": "f0_pais", "label": "Pais", "type": "text", "required": True, "placeholder": "Ej: Bolivia"},
    {"name": "f0_departamento", "label": "Departamento", "type": "text", "required": True, "placeholder": "Ej: Cochabamba"},
    {"name": "f0_provincia", "label": "Provincia", "type": "text", "required": True, "placeholder": "Ej: Quillacollo"},
    {"name": "f0_canton", "label": "Canton / Municipio", "type": "text", "required": True, "placeholder": "Ej: Tiquipaya"},
    {"name": "donde", "label": "Delimitaciones Espaciales", "type": "textarea", "required": True, "height": 100,
     "placeholder": "Describa el ambito geografico especifico del proyecto"},
]

# Palabras prohibidas en problemas (son soluciones disfrazadas)
SOLUTION_VERBS = [
    "implementar", "construir", "capacitar", "instalar",
    "desarrollar", "ejecutar", "realizar",
]
