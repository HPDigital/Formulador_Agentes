---
name: skill-f03-problema
description: >
  Subfase F0.3 - Problema Central. Dos campos: problema central (10-20 palabras) y
  problema ampliado (50-100 palabras). La IA refina el problema y genera la version
  ampliada con contexto geografico e historico. Incluye validacion anti-soluciones.
interaction_type: confirmation_required
---

# Skill F0.3 — Problema Central

## 1. Proposito

Definir el problema central del proyecto como una situacion negativa observable y medible,
y generar una version ampliada que contextualice el problema con informacion geografica,
dimensional e historica. Este paso es critico porque el problema central se convierte en la
"columna vertebral" de todo el proyecto: de el derivan la VDP, el arbol de problemas,
los objetivos y la solucion.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Delimitaciones espaciales del proyecto (de F0.1) |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo con cuantificacion (de F0.2) |

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central refinado (10-20 palabras) |
| `Keys.PROBLEMA_AMPLIADO` (`datos.f0.problema_ampliado`) | `str` | Descripcion contextualizada del problema (50-100 palabras) |

## 3. Fuentes RAG

- **Colecciones**: `["pcm_knowledge", "project_history"]`
- **Query RAG** (`build_rag_query`):
  ```
  diagnostico problema desarrollo {donde} {quien_que} PCM
  ```
  Se construye concatenando las delimitaciones geograficas y la poblacion objetivo.

## 4. Prompt de IA

### PROMPT_REFINAR_PROBLEMA (usado para refinar el enunciado del usuario)

```
Lee el siguiente enunciado de problema escrito por un usuario:

ENUNCIADO ORIGINAL: {problema_original}
DONDE: {donde}
POBLACION: {quien_que}

Tu tarea es REFINAR el enunciado en UNA SOLA ORACION de entre 25 y 40 PALABRAS que:
1. Describa UNICAMENTE el problema (situacion negativa observable y medible)
2. Sea concisa pero suficientemente descriptiva para capturar la esencia del problema
3. Sirva para derivar una variable dependiente de investigacion
4. NO contenga soluciones, causas raiz, ni propuestas de intervencion
5. NO use "falta de", "ausencia de", "no hay" (esas son soluciones disfrazadas)
6. Use lenguaje tecnico pero comprensible, en tercera persona
7. Sea UNA ORACION COMPLETA que no se corte abruptamente

REGLA DE LONGITUD:
- MINIMO 25 palabras, MAXIMO 40 palabras.
- Debe ser UNA SOLA oracion COMPLETA y con sentido.
- Cuenta las palabras antes de responder. Si excedes 40, recorta SIN cortar a la mitad.

EJEMPLOS CORRECTOS:
- "Las mujeres rurales vinculadas al tejido tradicional enfrentan una desigualdad estructural que limita su autonomia economica y su participacion en cadenas de valor inclusivas." (24 palabras)
- "El rendimiento productivo agricola en cultivos de subsistencia presenta niveles criticos que comprometen la seguridad alimentaria de las familias campesinas." (19 palabras)
- "Las comunidades rurales de Tapacari presentan una baja valorizacion economica del oficio textil tradicional que restringe la autonomia productiva de las mujeres tejedoras." (23 palabras)

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "problema_refinado": "una sola oracion de 25 a 40 palabras -- completa, sin cortar",
    "palabras": 0,
    "explicacion": "breve explicacion de por que esta version es mejor para derivar la VD"
}}
```

### PROMPT_PROBLEMA_AMPLIADO (usado en `build_ai_prompt()`)

```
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
1. CONTEXTO GEOGRAFICO: Caracteristicas relevantes del lugar (region, ecosistema, condiciones locales)
2. EL PROBLEMA CENTRAL en toda su dimension y magnitud actual
3. HISTORICO DEL PROBLEMA: Tendencia o evolucion del problema en ese territorio (cuando aparecio, si empeoro, causas historicas estructurales)

RESTRICCIONES:
- Entre 50 y 100 palabras exactamente
- En tercera persona, lenguaje tecnico pero comprensible
- NO incluir soluciones, propuestas ni intervenciones
- NO repetir literalmente el Problema Central, sino describirlo en contexto

{condiciones_eu}
EJEMPLO:
- Problema central: "Bajo acceso efectivo a servicios de salud primaria"
- Lugar: "[MUNICIPIO/REGION]"
- Problema Ampliado: "En [MUNICIPIO/REGION], la poblacion objetivo enfrenta acceso limitado a servicios de salud primaria por brechas de cobertura, barreras de desplazamiento y capacidad operativa insuficiente. Esta situacion se intensifico en los ultimos anos por crecimiento de demanda y restricciones institucionales acumuladas, ampliando la desigualdad territorial en la atencion."

Devuelve SOLO JSON:
{{
    "problema_ampliado": "Texto del Problema Ampliado (50-100 palabras)",
    "palabras": 0,
    "contexto_geografico": "Elemento geografico incluido",
    "tendencia_historica": "Elemento historico incluido"
}}
```

## 5. System Prompt

No hay system prompt personalizado explicitamente en el bloque. Se usa el system prompt
por defecto del Orchestrator/AIService.

## 6. Logica de Validacion

### En `on_ai_response()`:
- Extrae `problema_ampliado` de la respuesta JSON.
- Si existe y el widget esta disponible, reemplaza el contenido del textbox de problema ampliado.
- Retorna `{"problema_ampliado": ampliado}`.

### En `on_complete()`:
1. **Longitud minima del problema**: El problema central debe tener al menos **5 caracteres**. Si no: `"El problema central debe tener al menos 5 caracteres."`
2. **Validacion anti-soluciones**: Ejecuta `validate_no_solutions(problema)` que busca verbos de solucion en el texto. Si encuentra alguno: `"El problema contiene verbos de solucion: {verbos}. Reformule como situacion negativa observable."`
3. **Guardado**: Guarda ambos campos al bus y ejecuta versionado.

### Funcion `validate_no_solutions()`:
Busca coincidencias de `SOLUTION_VERBS` (del modulo `prompts/fase0.py`) en el texto en minusculas.

### Funcion `word_count()`:
Cuenta palabras separadas por espacios. Retorna 0 si el texto esta vacio.

## 7. Reglas de Negocio

### Palabras prohibidas (SOLUTION_VERBS en `prompts/fase0.py`):
```python
["implementar", "construir", "capacitar", "instalar",
 "desarrollar", "ejecutar", "realizar"]
```

### Palabras prohibidas ampliadas (PALABRAS_SOLUCION en `validators.py`):
```python
[
    # Verbos de intervencion
    "implementar", "construir", "capacitar", "dotar", "instalar",
    "crear", "establecer", "desarrollar", "mejorar", "fortalecer",
    # Frases tipicas de solucion disfrazada
    "falta de", "ausencia de", "carencia de", "inexistencia de",
    "no hay", "no existe", "no tienen", "no cuentan con",
]
```

**Nota**: El bloque usa `SOLUTION_VERBS` (7 palabras) en su validacion interna.
El validador central `validators.py` tiene la lista ampliada de 14 entradas
(usada por otros componentes del sistema).

### Restricciones del Problema Central:
- Minimo 5 caracteres (validacion on_complete)
- Debe ser situacion negativa observable (instruccion al usuario)
- 10-20 palabras recomendadas (label del UI), 25-40 palabras (prompt de refinado en config)
- No debe contener soluciones, causas ni contexto

### Restricciones del Problema Ampliado:
- 50-100 palabras (controlado por el prompt de IA)
- Debe incluir: contexto geografico + dimension del problema + tendencia historica
- Tercera persona, lenguaje tecnico pero comprensible
- No incluir soluciones

### Condiciones EU:
Si existen condiciones EU formateadas (`Keys.EU_CONDICIONES_FORMATEADAS`), se inyectan
en el prompt como seccion adicional: `"CONDICIONES EU A CONSIDERAR:\n{cond}\n"`

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 300 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

### Respuesta esperada de PROMPT_REFINAR_PROBLEMA:
```json
{
    "problema_refinado": "string (una oracion de 25-40 palabras)",
    "palabras": "integer (conteo de palabras)",
    "explicacion": "string (justificacion de la mejora)"
}
```

### Respuesta esperada de PROMPT_PROBLEMA_AMPLIADO (usada en on_ai_response):
```json
{
    "problema_ampliado": "string (50-100 palabras)",
    "palabras": "integer (conteo de palabras)",
    "contexto_geografico": "string (elemento geografico incluido)",
    "tendencia_historica": "string (elemento historico incluido)"
}
```

El bloque solo consume la clave `problema_ampliado` del JSON de respuesta.

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario scrollable con dos textboxes)
- **Titulo mostrado**: "Paso 3 de 4 -- Problema Central"
- **Campos presentados**:

| Seccion | Label | Tipo | Altura | Instruccion |
|---|---|---|---|---|
| Problema Central | "Problema Central (10-20 palabras)" | CTkTextbox | 100px | "Describa la situacion negativa observable. NO incluya soluciones." |
| Problema Ampliado | "Problema Ampliado (50-100 palabras)" | CTkTextbox | 120px | "Descripcion contextualizada: contexto geografico + dimension del problema + tendencia historica." |

- **Pre-llenado**: Se cargan desde el bus o desde draft.
- **Boton de IA**: Disponible para generar el problema ampliado a partir del problema central ingresado.

## 10. Dependencias de Servicios

- **AIService** (via Orchestrator): Para generar el problema ampliado.
- **RAGService**: Para obtener contexto de `pcm_knowledge` y `project_history`.

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase0.PROMPT_PROBLEMA_AMPLIADO` (template del prompt ampliado)
- `formulador.prompts.fase0.PROMPT_REFINAR_PROBLEMA` (template del prompt de refinado)
- `formulador.prompts.fase0.SOLUTION_VERBS` (lista de verbos prohibidos)
