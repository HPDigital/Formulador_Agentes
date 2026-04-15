---
name: skill-f21-solucion
description: >
  Subfase F2.1 - Propuesta de Solucion. El usuario propone una solucion al problema,
  la IA la mejora y sugiere alternativas comprehensivas. Se selecciona la solucion final
  y se genera justificacion (6 secciones) + trazabilidad a causas. Tipo: decision.
interaction_type: confirmation_required
---

# Skill F2.1 — Solucion

## 1. Proposito

Proponer, mejorar y seleccionar la solucion del proyecto de forma comprehensiva. La solucion debe
abordar la mayoria de causas directas (al menos 3), reducir consecuencias, y ser medible via la VDP.

NOTA: La solucion se formula ANTES del arbol de objetivos, pero el OG y OEs finales se derivan del arbol de objetivos (OBJ_CENTRAL, MEDIO_D1..D5), no directamente de la solucion.
El bloque ofrece dos tipos de solucion (investigacion e intervencion), genera 3 alternativas,
justificacion en 6 secciones y trazabilidad explicita a causas. El usuario selecciona la solucion
final entre su propuesta, la mejorada por IA, o una de las 3 alternativas.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central formulado en F0 |
| `Keys.PROBLEMA_AMPLIADO` (`datos.f0.problema_ampliado`) | `str` | Problema ampliado con contexto geografico e historico |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable Dependiente Principal operacionalizada |
| `Keys.CAUSAS_DIRECTAS` (`datos.f1.causas_directas`) | `list[str]` | Causas directas del arbol de problemas (F1) |
| `Keys.CAUSAS_ESTRUCTURALES` (`datos.f1.causas_estructurales`) | `list[str]` | Causas estructurales de fondo (F1) |
| `Keys.CONSECUENCIAS_DIRECTAS` (`datos.f1.consecuencias_directas`) | `list[str]` | Consecuencias directas del problema (F1) |

Adicionalmente consume (para los prompts):
- `Keys.DONDE` (`datos.f0.donde`) - Delimitacion geografica
- `Keys.QUIEN_QUE` (`datos.f0.quien_que`) - Poblacion objetivo
- `Keys.UNIDAD_MEDIDA` (`datos.f0.unidad_medida`) - Unidad de medida de la VDP
- `Keys.EU_CONDICIONES_FORMATEADAS` (`datos.eu.condiciones_formateadas`) - Condiciones EU (opcional)

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.SOLUCION_HUMANO` (`datos.f2.solucion_humano`) | `str` | Solucion propuesta por el usuario |
| `Keys.SOLUCION_IA_MEJORADA` (`datos.f2.solucion_ia_mejorada`) | `str` | Solucion mejorada por IA (comprehensiva) |
| `Keys.SOLUCIONES_ALTERNATIVAS` (`datos.f2.soluciones_alternativas`) | `list[str]` | 3 alternativas de diferente enfoque |
| `Keys.SOLUCION_FINAL_SELECCION` (`datos.f2.solucion_final_seleccion`) | `str` | Seleccion: "humano", "ia_mejorada", "alternativa_1/2/3" |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Texto completo de la solucion seleccionada |
| `Keys.SOLUCION_JUSTIFICACION` (`datos.f2.solucion_justificacion`) | `str/dict` | Justificacion integral en 6 secciones |
| `Keys.SOLUCION_TRAZABILIDAD` (`datos.f2.solucion_trazabilidad`) | `list` | Codigos de causas abordadas (D1-D5, E1-E5) |

## 3. Fuentes RAG

- `pcm_knowledge` - Conocimiento PCM / Marco Logico
- `project_history` - Historial de proyectos similares

Query RAG: `"solucion proyecto {PROBLEMA} PCM Marco Logico"`

## 4. Prompt de IA

Este bloque usa **4 prompts** distintos segun la etapa del flujo:

### PROMPT_SOLUCION_PROPONER (cuando no hay solucion humana aun)

```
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
}}
```

### PROMPT_SOLUCION_MEJORADA (cuando ya existe solucion humana)

```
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
}}
```

### PROMPT_JUSTIFICACION_SOLUCION (genera justificacion en 6 secciones)

```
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
{{"justificacion_teorica": "...", "justificacion_empirica": "...",
"justificacion_social": "...", "justificacion_economica": "...",
"justificacion_metodologica": "...", "justificacion_practica": "..."}}
```

### PROMPT_TRAZABILIDAD_SOLUCION (analiza causas abordadas)

```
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
}}
```

## 5. System Prompt

```
Eres un asistente experto en metodologia de formulacion de proyectos.

CONTEXTO: Estamos en la FASE 2, donde SE REQUIEREN soluciones.

REGLAS:
1. Las soluciones DEBEN trazarse a las causas identificadas
2. Los objetivos especificos deben ser RESULTADOS, no actividades
3. Las variables deben ser MEDIBLES con indicadores claros
4. SIEMPRE responde SOLO con JSON valido
5. Frases cortas y precisas (maximo 20 palabras)
6. Usa verbos de resultado: reducir, aumentar, mejorar, disminuir
7. EVITA verbos de actividad en OEs: implementar, realizar, construir, ejecutar
```

## 6. Logica de Validacion

En `on_complete()`:

1. **Solucion humana obligatoria**: `solucion_humano` debe tener al menos 10 caracteres. Si no, lanza `ValueError("Debe proponer una solucion (minimo 10 caracteres).")`.
2. **Solucion final no vacia**: La solucion seleccionada (resuelta via `_resolve_final_text()`) debe tener al menos 10 caracteres. Si no, lanza `ValueError("La solucion seleccionada esta vacia o es muy corta.")`.
3. **Resolucion de seleccion**: `_resolve_final_text()` mapea la seleccion del usuario:
   - `"humano"` -> texto de `solucion_humano`
   - `"ia_mejorada"` -> texto de `solucion_mejorada`
   - `"alternativa_N"` -> texto de `alternativas[N-1]`
   - Fallback -> `solucion_humano`
4. **Guardado al bus**: Todos los 7 outputs se guardan al DataBus.
5. **Versionado**: `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

## 7. Reglas de Negocio

- La solucion debe ser **COMPREHENSIVA**: abordar al menos 3 de las causas directas y 3 de las consecuencias directas.
- Dos tipos de solucion: **investigacion** (verbos de estudio) e **intervencion** (positivo contrario del problema).
- Se generan **3 alternativas** de diferente enfoque pero igualmente comprehensivas.
- **Trazabilidad explicita**: cada solucion indica que causas aborda (codigos D1-D5, E1-E5).
- **Justificacion en 6 secciones**: teorica, empirica, social, economica, metodologica, practica (40-80 palabras c/u).
- La justificacion NO debe mencionar la convocatoria EU; el alineamiento debe ser **implicito**.
- La solucion debe orientarse a cambiar/mejorar la VDP de forma medible.
- Si hay condiciones EU, la solucion debe ser coherente con sectores tematicos prioritarios y acciones elegibles.
- Bloque **no opcional** (`optional = False`).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 1500 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

### Respuesta PROMPT_SOLUCION_PROPONER:
```json
{
  "solucion_investigacion": "string",
  "solucion_intervencion": "string",
  "alternativas": ["string", "string", "string"],
  "causas_abordadas": ["string"],
  "consecuencias_reducidas": ["string"],
  "recomendacion": "investigacion | intervencion",
  "justificacion_recomendacion": "string"
}
```

### Respuesta PROMPT_SOLUCION_MEJORADA:
```json
{
  "solucion_mejorada": "string",
  "alternativas": ["string", "string", "string"],
  "trazabilidad": {
    "mejorada": ["D1", "D2", "E1"],
    "alternativa_1": ["D3", "E2"],
    "alternativa_2": ["D1", "D4"],
    "alternativa_3": ["D2", "E3"]
  }
}
```

### Respuesta PROMPT_JUSTIFICACION_SOLUCION:
```json
{
  "justificacion_teorica": "string (40-80 palabras)",
  "justificacion_empirica": "string (40-80 palabras)",
  "justificacion_social": "string (40-80 palabras)",
  "justificacion_economica": "string (40-80 palabras)",
  "justificacion_metodologica": "string (40-80 palabras)",
  "justificacion_practica": "string (40-80 palabras)"
}
```

### Respuesta PROMPT_TRAZABILIDAD_SOLUCION:
```json
{
  "causas_abordadas": ["D1", "D3", "E1", "E4"],
  "justificacion": "string"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario custom con textboxes y radiobuttons)
- **Tipo de interaccion**: **Decision** - el usuario selecciona la solucion final
- **Campos presentados**:

| Campo | Tipo | Descripcion |
|---|---|---|
| Solucion humana | `CTkTextbox` (h=80) | Propuesta del usuario (obligatoria) |
| Solucion mejorada IA | `CTkTextbox` (h=80, readonly style) | Solucion mejorada por IA |
| Alternativa 1/2/3 | `CTkTextbox` (h=50) x3 | 3 alternativas sugeridas |
| Seleccion final | `CTkRadioButton` x5 | "Mi propuesta", "Propuesta mejorada por IA", "Alternativa 1/2/3" |
| Justificacion | `CTkTextbox` (h=80) | Justificacion generada por IA |

- **Flujo de decision**:
  1. El usuario escribe su propuesta de solucion
  2. La IA genera solucion mejorada + 3 alternativas
  3. El usuario selecciona una de las 5 opciones via radio buttons
  4. Se genera justificacion y trazabilidad para la solucion seleccionada

- **Pre-llenado**: Se carga desde draft guardado o desde el DataBus (valores previos).

## 10. Dependencias de Servicios

- `AIService` - Para generar solucion mejorada, alternativas, justificacion y trazabilidad
- `RAGService` - Consulta conocimiento PCM y historial de proyectos

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase2` (PROMPT_SOLUCION_PROPONER, PROMPT_SOLUCION_MEJORADA, PROMPT_JUSTIFICACION_SOLUCION, PROMPT_TRAZABILIDAD_SOLUCION)
- `formulador.ui.theme` (COLORS, FONTS, PADDING - solo en build_ui)
