---
name: skill-f04-operacionalizacion
description: >
  Subfase F0.4 - Operacionalizacion del Problema. Convierte el problema central en una
  Variable Dependiente Principal (VDP) medible a traves de 6 pasos secuenciales con IA:
  fenomeno observable, VDP, unidad de medida, unidad de analisis, opciones de medicion
  y justificacion.
interaction_type: confirmation_required
---

# Skill F0.4 — Operacionalizacion

## 1. Proposito

Convertir el problema central definido en F0.3 en una Variable Dependiente Principal (VDP)
completamente operacionalizada y medible. Este proceso de 6 pasos secuenciales transforma
una situacion negativa abstracta en un constructo cuantificable que servira como "columna
vertebral" del proyecto: el Objetivo General, los indicadores y la evaluacion girarán en
torno a la VDP resultante.

Los 6 pasos son:
1. **Fenomeno Observable**: Manifestacion concreta y visible del problema
2. **Variable Dependiente Principal (VDP)**: Nombre tecnico y medible
3. **Unidad de Medida**: Escala numerica de la VDP
4. **Unidad de Analisis**: Entidad concreta sobre la que se mide
5. **Opciones de Medicion**: 2-4 metodos de recoleccion de datos
6. **Justificacion de la VDP**: Parrafo demostrando que la VDP es cuantificable, medible, sensible, relevante y alcanzable

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central (de F0.3) |
| `Keys.PROBLEMA_AMPLIADO` (`datos.f0.problema_ampliado`) | `str` | Problema ampliado contextualizado (de F0.3) |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Delimitaciones espaciales (de F0.1) |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo (de F0.2) |

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.FENOMENO_OBSERVABLE` (`datos.f0.fenomeno_observable`) | `str` | Manifestacion concreta del problema |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Nombre tecnico de la variable dependiente principal |
| `Keys.UNIDAD_MEDIDA` (`datos.f0.unidad_medida`) | `str` | Escala numerica (%, casos/mes, puntos, etc.) |
| `Keys.UNIDAD_ANALISIS` (`datos.f0.unidad_analisis`) | `str` | Entidad concreta que se mide |
| `Keys.OPCIONES_MEDICION` (`datos.f0.opciones_medicion`) | `str` (JSON) | Array de 2-4 opciones de medicion serializadas |
| `Keys.JUSTIFICACION_VARIABLE` (`datos.f0.justificacion_variable`) | `str` | Parrafo de justificacion (4-6 oraciones) |

## 3. Fuentes RAG

- **Colecciones**: `["pcm_knowledge"]`
- **Query RAG** (`build_rag_query`):
  ```
  operacionalizacion variable dependiente indicadores {problema} {donde} PCM
  ```

## 4. Prompt de IA

El bloque tiene 6 prompts secuenciales, uno por paso. Cada paso se ejecuta cuando el paso
anterior ya tiene datos confirmados. El metodo `build_ai_prompt()` busca el primer paso
sin datos y genera su prompt.

### PROMPT_OP_PASO1_FENOMENO

```
Eres experto en metodologia de proyectos de desarrollo y cooperacion internacional.

Dado el siguiente diagnostico:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}

PASO 1 - Identifica el FENOMENO OBSERVABLE subyacente al problema.
Usa el Problema Ampliado para enriquecer el contexto geografico e historico del fenomeno.

El fenomeno observable es:
- La manifestacion concreta y visible del problema en la realidad
- Algo que se puede ver, medir o registrar directamente
- Una descripcion del proceso fisico, social o economico que genera el problema
- NO es una solucion, NO es una causa, NO repite el problema palabra por palabra

ALINEAMIENTO CON SECTORES TEMATICOS EU (CRITICO):
Si se proporcionan condiciones EU abajo, el fenomeno observable DEBE estar alineado con los
SECTORES TEMATICOS PRIORITARIOS de la convocatoria. Esto significa que:
1. El fenomeno debe describir una manifestacion del problema que sea RELEVANTE para los sectores
   tematicos de la convocatoria (ej: si el sector es "desarrollo rural", el fenomeno debe reflejar
   una dimension rural observable; si es "equidad de genero", debe capturar una brecha de genero medible).
2. El fenomeno debe ser formulado de modo que la Variable Dependiente que se derive de el
   pueda vincularse naturalmente con los indicadores y resultados esperados por la convocatoria.
3. NO fuerces la alineacion si resulta artificial -- el fenomeno debe seguir siendo una
   manifestacion REAL del problema, pero elige la dimension del problema que mejor conecte
   con las prioridades tematicas EU.

EJEMPLOS:
- Problema: "Baja cobertura de atencion primaria" -> Fenomeno: "Numero insuficiente de atenciones efectivas por periodo en poblacion priorizada"
- Problema: "Alta desercion escolar" -> Fenomeno: "Abandono temprano del ciclo escolar por alumnos de nivel secundario"
- Problema: "Bajo desempeno productivo estacional" -> Fenomeno: "Produccion inferior al promedio esperado durante periodos criticos"
- Problema: "Baja valorizacion del tejido tradicional" (sector EU: desarrollo economico inclusivo) -> Fenomeno: "Ingreso economico insuficiente de productoras textiles respecto al umbral de autonomia economica local"

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "fenomeno_observable": "Descripcion concreta del fenomeno subyacente (1-2 oraciones)",
    "explicacion": "Por que este es el fenomeno y no otro",
    "alineamiento_eu": "Como se alinea el fenomeno con los sectores tematicos EU (si aplica)"
}}
```

### PROMPT_OP_PASO2_VDP

```
Eres experto en metodologia de proyectos de desarrollo e investigacion.

Diagnostico del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- FENOMENO OBSERVABLE (Paso 1): {fenomeno_observable}

PASO 2 - Define la VARIABLE DEPENDIENTE PRINCIPAL (VDP).

La VDP es:
- El nombre tecnico y preciso de lo que se va a medir para evaluar el problema
- Una frase sustantiva (no verbo), cuantificable y especifica
- Debe derivarse directamente del fenomeno observable
- Debe ser SENSIBLE a la intervencion: si el proyecto funciona, la VDP debe cambiar
- Es la "columna vertebral" de todo el proyecto: OG, indicadores y evaluacion giran en torno a ella

DIFERENCIA CRITICA:
- PROBLEMA: situacion negativa ("baja cobertura de atencion")
- VDP: variable medible derivada del problema ("Tasa de cobertura efectiva del servicio en poblacion objetivo")

EJEMPLOS:
- Fenomeno: "Numero insuficiente de atenciones efectivas" -> VDP: "Tasa mensual de atencion efectiva en poblacion objetivo"
- Fenomeno: "Abandono escolar temprano" -> VDP: "Tasa de retencion escolar en nivel secundario"
- Fenomeno: "Bajo desempeno productivo estacional" -> VDP: "Productividad promedio por unidad de analisis"

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "variable_dependiente_principal": "Nombre tecnico de la VDP (frase sustantiva medible)",
    "explicacion": "Por que esta variable captura la esencia del fenomeno y es medible"
}}
```

### PROMPT_OP_PASO3_UNIDAD_MEDIDA

```
Eres experto en metodologia cuantitativa de proyectos.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- FENOMENO OBSERVABLE: {fenomeno_observable}
- VARIABLE DEPENDIENTE PRINCIPAL (VDP): {variable_dependiente_principal}

PASO 3 - Define la UNIDAD DE MEDIDA de la VDP.

La unidad de medida:
- Es la escala numerica en que se expresa la VDP (%, casos/mes, puntos, unidades, etc.)
- Debe ser ESPECIFICA y no ambigua
- Debe permitir calcular la "brecha" entre situacion actual y situacion deseada
- Determinara el indicador del Objetivo General del proyecto

CRITERIOS:
1. Si la VDP mide cantidad -> usar unidades absolutas (kg, L, m3, numero)
2. Si la VDP mide proporcion -> usar % o razon (por 1000, por 100, etc.)
3. Si la VDP mide nivel/intensidad -> usar escala o puntuacion
4. Especifica el denominador cuando aplique: por hogar, por hectarea, por dia, etc.

EJEMPLOS:
- VDP: "Tasa de cobertura efectiva del servicio" -> Unidad: "% de poblacion objetivo atendida"
- VDP: "Tasa de retencion escolar" -> Unidad: "% de alumnos que completan el ciclo"
- VDP: "Productividad promedio" -> Unidad: "unidades por periodo"

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "unidad_medida": "Unidad especifica (ej: %, casos/mes, puntos, unidades/periodo)",
    "justificacion": "Por que esta unidad permite medir el cambio en la VDP"
}}
```

### PROMPT_OP_PASO4_UNIDAD_ANALISIS

```
Eres experto en metodologia de investigacion y proyectos.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}

PASO 4 - Define la UNIDAD DE ANALISIS.

La unidad de analisis es:
- La entidad CONCRETA sobre la cual se hara la medicion
- Responde: EN QUIEN o EN QUE se medira la VDP?
- Debe ser especifica, identificable y accesible para la medicion
- Es diferente de la "poblacion objetivo" (que es mas amplia)

DIFERENCIA:
- Poblacion objetivo: "Usuarios del servicio priorizado" (conjunto general)
- Unidad de analisis: "Persona usuaria registrada con expediente activo" (unidad concreta que se mide)

TIPOS COMUNES:
- Persona: estudiante, paciente, trabajador, usuario
- Hogar: hogar beneficiario, familia usuaria
- Institucion/lugar: aula, establecimiento de salud, punto de atencion
- Comunidad: comunidad rural, barrio, municipio

EJEMPLOS:
- VDP: "Cobertura efectiva del servicio", Poblacion: "Usuarios priorizados" -> UA: "Persona usuaria registrada con expediente activo"
- VDP: "Tasa de retencion escolar", Poblacion: "Estudiantes de secundaria" -> UA: "Estudiante inscrito en nivel secundario en establecimiento publico"

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "unidad_analisis": "Descripcion concreta de la unidad de analisis",
    "justificacion": "Por que esta es la unidad adecuada para medir la VDP"
}}
```

### PROMPT_OP_PASO5_OPCIONES

```
Eres experto en disenio de indicadores y medicion de proyectos.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- UNIDAD DE ANALISIS: {unidad_analisis}

PASO 5 - Propone 2 a 4 OPCIONES DE MEDICION para la VDP.

Cada opcion de medicion describe:
- Como se recolectaran los datos en la practica (instrumento/metodo)
- Cuales son sus ventajas y limitaciones
- Cual es la mas recomendada para el contexto del proyecto

CRITERIOS para buenas opciones de medicion:
1. FACTIBILIDAD: el instrumento existe o puede implementarse en el contexto
2. CONFIABILIDAD: genera datos consistentes entre observadores
3. VALIDEZ: mide realmente lo que queremos medir
4. COSTO/BENEFICIO: viable para el presupuesto tipico de un proyecto de desarrollo
5. SENSIBILIDAD: detecta cambios producidos por la intervencion

TIPOS DE INSTRUMENTOS:
- Medicion directa: sensor, laboratorio, conteo fisico
- Encuesta: cuestionario estructurado, entrevista
- Registro administrativo: planillas, fichas existentes
- Observacion sistematica: lista de cotejo, escala de observacion

{condiciones_eu}
Devuelve SOLO JSON con exactamente 2 a 4 opciones:
{{
    "opciones": [
        {{
            "nombre": "Nombre corto de la opcion",
            "metodo": "Como se mide concretamente",
            "unidad": "{unidad_medida}",
            "ventaja": "Principal ventaja",
            "limitacion": "Principal limitacion",
            "recomendada": true
        }},
        {{
            "nombre": "...",
            "metodo": "...",
            "unidad": "...",
            "ventaja": "...",
            "limitacion": "...",
            "recomendada": false
        }}
    ],
    "recomendacion_general": "Cual opcion usar y por que en el contexto de este proyecto"
}}
```

### PROMPT_OP_PASO6_JUSTIFICACION

```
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

La justificacion debe demostrar que la VDP es:
1. CUANTIFICABLE: se puede expresar en numeros con la unidad definida
2. MEDIBLE: existe un metodo practico para recolectar los datos
3. SENSIBLE A LA INTERVENCION: si el proyecto funciona, la VDP cambiara de forma observable
4. RELEVANTE: la VDP captura el nucleo del problema central
5. ALCANZABLE: se puede mejorar con una intervencion realista

La justificacion debe ser un parrafo coherente (4-6 oraciones) que conecte todos los elementos.

ESTRUCTURA RECOMENDADA:
"La VDP '[nombre]' medida en '[unidad_medida]' por '[unidad_analisis]' es cuantificable porque [razon].
Es medible mediante [metodo de las opciones].
Es sensible a la intervencion porque [relacion con causas].
Es relevante porque captura [relacion con fenomeno/problema]."

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "justificacion_variable": "Parrafo completo de justificacion (4-6 oraciones cohesivas)",
    "resumen_operacionalizacion": "Una sola frase que resume toda la operacionalizacion: VDP + unidad + unidad de analisis"
}}
```

## 5. System Prompt

No hay system prompt personalizado explicitamente en el bloque. Se usa el system prompt
por defecto del Orchestrator/AIService.

## 6. Logica de Validacion

### En `on_ai_response()`:
- Itera sobre todos los `STEPS` y busca claves coincidentes en la respuesta JSON.
- Para cada clave encontrada, actualiza el widget UI correspondiente.
- **Manejo especial de opciones**: Si la respuesta contiene `"opciones"` (clave anidada) pero no `"opciones_medicion"`, serializa el array a JSON string y lo coloca en el widget del paso 5.
- Retorna diccionario con las claves actualizadas.

### En `on_complete()`:
1. **Validacion por paso**: Para cada uno de los 6 pasos, verifica que el contenido tenga al menos `min_chars` caracteres:

| Paso | Clave | min_chars |
|---|---|---|
| Paso 1 - Fenomeno Observable | `fenomeno_observable` | 10 |
| Paso 2 - VDP | `variable_dependiente_principal` | 3 |
| Paso 3 - Unidad de Medida | `unidad_medida` | 2 |
| Paso 4 - Unidad de Analisis | `unidad_analisis` | 5 |
| Paso 5 - Opciones de Medicion | `opciones_medicion` | 15 |
| Paso 6 - Justificacion | `justificacion_variable` | 30 |

Si algun paso no cumple: `"{label}: contenido insuficiente (minimo {min_chars} caracteres)."`

2. **Guardado al bus**: Cada paso se guarda con su clave de bus especifica.
3. **Versionado**: `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

### En `build_ai_prompt()`:
- Busca el primer paso sin datos en el bus (iterando `STEPS`).
- Genera el prompt para ese paso.
- Si todos los pasos tienen datos, regenera el ultimo paso (Paso 6).

### En `build_prompt_for_step()`:
- Construye variables de contexto mezclando `_get_context()` (datos generales) con `_get_step_data()` (datos de pasos previos).
- Formatea el template del prompt con todas las variables disponibles.
- Manejo de `KeyError`: Si una variable falta, se usa string vacio como fallback.

## 7. Reglas de Negocio

- Los 6 pasos son **secuenciales**: cada paso depende del anterior para construir su prompt con el contexto acumulado.
- El bloque es **no opcional** (`optional = False`).
- **Condiciones EU**: Si existen `Keys.EU_CONDICIONES_FORMATEADAS`, se inyectan en cada prompt via `{condiciones_eu}`.
- **Opciones de medicion**: Se almacenan como JSON string en el bus (serializadas con `json.dumps`).
- **Justificacion**: Debe ser un parrafo coherente de 4-6 oraciones, minimo 30 caracteres.
- La VDP debe ser una **frase sustantiva** (no verbo), cuantificable y especifica.
- La Unidad de Analisis debe ser **diferente** de la poblacion objetivo (mas especifica).
- Al menos una opcion de medicion debe estar marcada como `"recomendada": true`.

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 3000 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

### Paso 1 - Fenomeno Observable:
```json
{
    "fenomeno_observable": "string (1-2 oraciones)",
    "explicacion": "string",
    "alineamiento_eu": "string (si aplica)"
}
```

### Paso 2 - VDP:
```json
{
    "variable_dependiente_principal": "string (frase sustantiva medible)",
    "explicacion": "string"
}
```

### Paso 3 - Unidad de Medida:
```json
{
    "unidad_medida": "string (ej: %, casos/mes, puntos)",
    "justificacion": "string"
}
```

### Paso 4 - Unidad de Analisis:
```json
{
    "unidad_analisis": "string (descripcion concreta)",
    "justificacion": "string"
}
```

### Paso 5 - Opciones de Medicion:
```json
{
    "opciones": [
        {
            "nombre": "string",
            "metodo": "string",
            "unidad": "string",
            "ventaja": "string",
            "limitacion": "string",
            "recomendada": "boolean"
        }
    ],
    "recomendacion_general": "string"
}
```

### Paso 6 - Justificacion:
```json
{
    "justificacion_variable": "string (4-6 oraciones cohesivas)",
    "resumen_operacionalizacion": "string (una frase resumen)"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario scrollable con 6 tarjetas de texto)
- **Titulo mostrado**: "Paso 4 de 4 -- Operacionalizacion" (implicitamente, como ultimo paso de Fase 0)
- **Widgets por paso**:

| Paso | Label en UI | Altura Textbox |
|---|---|---|
| 1 | "Paso 1 -- Fenomeno Observable" | 70px |
| 2 | "Paso 2 -- Variable Dependiente Principal (VDP)" | 70px |
| 3 | "Paso 3 -- Unidad de Medida" | 70px |
| 4 | "Paso 4 -- Unidad de Analisis" | 70px |
| 5 | "Paso 5 -- Opciones de Medicion" | 100px |
| 6 | "Paso 6 -- Justificacion de la VDP" | 100px |

- **Pre-llenado**: Se cargan desde el bus (datos confirmados de pasos previos) o desde draft.
- **Boton de IA**: Disponible. Genera el prompt para el primer paso sin datos y permite al usuario solicitar asistencia de IA paso a paso.
- **Edicion manual**: El usuario puede editar manualmente cualquier paso incluso despues de que la IA lo genere.

## 10. Dependencias de Servicios

- **AIService** (via Orchestrator): Para generar contenido de cada uno de los 6 pasos.
- **RAGService**: Para obtener contexto de `pcm_knowledge`.

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase0.PROMPT_OP_PASO1_FENOMENO`
- `formulador.prompts.fase0.PROMPT_OP_PASO2_VDP`
- `formulador.prompts.fase0.PROMPT_OP_PASO3_UNIDAD_MEDIDA`
- `formulador.prompts.fase0.PROMPT_OP_PASO4_UNIDAD_ANALISIS`
- `formulador.prompts.fase0.PROMPT_OP_PASO5_OPCIONES`
- `formulador.prompts.fase0.PROMPT_OP_PASO6_JUSTIFICACION`
- `json` (para serializar/deserializar opciones de medicion)
