---
name: skill-f31-matriz-consistencia
description: >
  Construye la matriz de consistencia que vincula pregunta de investigacion,
  hipotesis, variables (VD, VIs, VMs, VCs) e indicadores medibles.
  Genera datos canonicos inmutables: PP_GRAL, PP_OE1..n, H_GRAL, H_OE1..n.
  Tipo autonomo. Prompt: FASE3_MATRIZ_PROMPT / PROMPT_MATRIZ_CONSISTENCIA.
interaction_type: autonomous
---

# Skill F3.1 — Matriz de Consistencia

## 1. Proposito
Generar la Matriz de Consistencia completa del proyecto: pregunta de investigacion principal y subpreguntas, operacionalizacion de variables (VD, VIs, VMs, VCs), hipotesis direccionales, matriz de medicion por componente, y validacion de consistencia interna. La matriz sera incluida como tabla formal en el Formulario A.1 de la UE.

**FUNCION CANONICA**: Esta celda es fuente de datos inmutables. Al ser validada, el sistema extrae automaticamente las siguientes definiciones con IDs unicos para inyeccion textual en TODOS los prompts downstream:

| ID Canonico | Clave en ContextMemory | Definicion |
|-------------|----------------------|------------|
| `PP_GRAL` | `canonical.pp_general` | Pregunta problematica general (interrogativa del OG) |
| `PP_OE1`..`PP_OEn` | `canonical.pp_oe1`..`canonical.pp_oen` | Preguntas problematicas especificas (una por OE) |
| `H_GRAL` | `canonical.h_general` | Hipotesis general (prediccion sobre la VD) |
| `H_OE1`..`H_OEn` | `canonical.h_oe1`..`canonical.h_oen` | Hipotesis especificas (una por VI/OE) |
| `OG_V` | `canonical.og_validated` | OG cross-validado desde la matriz |
| `OE1_V`..`OEn_V` | `canonical.oes_validated` | OEs cross-validados desde la matriz |

**REGLA C18**: Toda celda downstream que referencie estos datos DEBE copiarlos TEXTUALMENTE, sin parafrasear.

Block ID: `f3.matriz_consistencia`
Block class: `BlockF3Matriz` en `blocks/formulador/block_f3_matriz.py`
Tipo de bloque: `autonomo` (UI type: `form`)

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central definido en F0 |
| `Keys.PROBLEMA_AMPLIADO` (`"datos.f0.problema_ampliado"`) | `str` | Descripcion ampliada del problema |
| `Keys.VDP` (`"datos.f0.variable_dependiente_principal"`) | `str` | Variable dependiente observada |
| `Keys.CAUSAS_DIRECTAS` (`"datos.f1.causas_directas"`) | `list` | Causas directas del arbol del problema |
| `Keys.CAUSAS_ESTRUCTURALES` (`"datos.f1.causas_estructurales"`) | `list` | Causas estructurales del arbol |
| `Keys.CONSECUENCIAS_DIRECTAS` (`"datos.f1.consecuencias_directas"`) | `list` | Consecuencias directas |
| `Keys.CONSECUENCIAS_SISTEMICAS` (`"datos.f1.consecuencias_sistemicas"`) | `list` | Consecuencias sistemicas |
| `Keys.SOLUCION_FINAL_TEXTO` (`"datos.f2.solucion_final_texto"`) | `str` | Solucion seleccionada |
| `Keys.OG_FINAL` (`"datos.f2.og_final"`) | `str` | Objetivo General final |
| `Keys.OES_FINALES` (`"datos.f2.oes_finales"`) | `list[str]` | Objetivos Especificos finales |
| `Keys.VARIABLES_INDEPENDIENTES` (`"datos.f2.variables_independientes"`) | `list[dict]` | Variables independientes con nombre y definicion |

Inputs opcionales usados en `build_ai_prompt()`:
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Zona de intervencion |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Colectivo destinatario |
| `Keys.UNIDAD_MEDIDA` (`"datos.f0.unidad_medida"`) | `str` | Unidad de medida de la VDP |
| `Keys.UNIDAD_ANALISIS` (`"datos.f0.unidad_analisis"`) | `str` | Unidad de analisis |
| `Keys.FENOMENO_OBSERVABLE` (`"datos.f0.fenomeno_observable"`) | `str` | Fenomeno observable |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU formateadas |

### Provides (outputs al DataBus + ContextMemory canonica)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.MATRIZ_CONSISTENCIA` (`"datos.f3.matriz_consistencia"`) | `dict` | Diccionario completo con pregunta_investigacion, variables, hipotesis, matriz y validacion_consistencia |
| `canonical.pp_general` | `str` | Pregunta problematica general (PP_GRAL) — extraccion automatica |
| `canonical.pp_oe1`..`canonical.pp_oen` | `str` | Preguntas por OE (PP_OE1..n) — extraccion automatica |
| `canonical.h_general` | `str` | Hipotesis general (H_GRAL) — extraccion automatica |
| `canonical.h_oe1`..`canonical.h_oen` | `str` | Hipotesis por OE (H_OE1..n) — extraccion automatica |
| `canonical.og_validated` | `str` | OG tal como aparece en la matriz (cross-validacion) |
| `canonical.oes_validated` | `list[str]` | OEs tal como aparecen en la matriz (cross-validacion) |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"matriz consistencia investigacion Marco Logico {problema} PCM"
```

## 4. Prompt de IA

Prompt completo (fuente: `config/prompts/_fase3.py` — `FASE3_MATRIZ_PROMPT`):

```
Actua como metodlogo experto en investigacion cientifica aplicada y evaluacion de impacto.
Tu tarea: construir una MATRIZ DE CONSISTENCIA COMPLETA Y PROFESIONAL para la investigacion
descrita. Esta matriz sera incluida como tabla formal en el documento final de formulacion
del proyecto (Formulario A.1 de la UE), por lo tanto debe ser exhaustiva, rigurosa y
presentable como producto academico/profesional.

=== DATOS DEL CASO ===
CONTEXTO:
  Donde: {donde}
  Quien/Que: {quien_que}

PROBLEMA:
  Central: {problema}
  Ampliado: {problema_ampliado}

OPERACIONALIZACION:
  Variable dependiente observada: {vdp}
  Unidad de medida: {unidad_medida}
  Unidad de analisis: {unidad_analisis}
  Fenomeno observable: {fenomeno_observable}

ARBOL DEL PROBLEMA:
  Causas directas: {causas_directas}
  Causas estructurales: {causas_estructurales}
  Consecuencias directas: {consecuencias_directas}
  Consecuencias sistemicas: {consecuencias_sistemicas}

SOLUCION PROPUESTA: {solucion_final}
OBJETIVO GENERAL: {og_final}
OBJETIVOS ESPECIFICOS:
{oes_finales}
VARIABLES INDEPENDIENTES IDENTIFICADAS:
{vis}

=== REGLAS ESTRICTAS ===
1. CODIGOS DE VARIABLE: VD, VI1-VIn, VM1-VMn, VC1-VCn (solo para campos "id" y "variable").
2. NOMBRES DESCRIPTIVOS: nombre tecnico real y completo en todos los textos narrativos. Sin abreviaturas ni siglas.
3. PREGUNTA DE INVESTIGACION = transformacion directa del OG en forma interrogativa. Deben coincidir: metrica, direccion, medios, contexto.
4. VD operacionalizada: que se mide + como se mide + unidad.
5. Terminos abstractos (mejorar, fortalecer) -> formular en terminos medibles.
6. Cada OE mapeado a >=1 variable con >=1 indicador medible.
7. No inventar linea base -> "Se levantara linea base (T0)".
8. Indicadores preferentemente cuantitativos; si cualitativo, justificar.
9. Completitud: 1 fila VD + 1 fila por VI + 1 fila por VM + 1 fila por VC. 9 campos por fila.
10. Calidad profesional: SMART, instrumentos concretos, fuentes reales, T0/T1/T2.

{condiciones_eu}
```

Placeholders resueltos por `build_ai_prompt()` en el bloque:
- `{donde}` <- `bus.get(Keys.DONDE)`
- `{quien_que}` <- `bus.get(Keys.QUIEN_QUE)`
- `{problema}` <- `bus.get(Keys.PROBLEMA)`
- `{problema_ampliado}` <- `bus.get(Keys.PROBLEMA_AMPLIADO)`
- `{vdp}` <- `bus.get(Keys.VDP)`
- `{unidad_medida}` <- `bus.get(Keys.UNIDAD_MEDIDA)`
- `{unidad_analisis}` <- `bus.get(Keys.UNIDAD_ANALISIS)`
- `{fenomeno_observable}` <- `bus.get(Keys.FENOMENO_OBSERVABLE)`
- `{causas_directas}` <- JSON de `bus.get(Keys.CAUSAS_DIRECTAS)`
- `{causas_estructurales}` <- JSON de `bus.get(Keys.CAUSAS_ESTRUCTURALES)`
- `{consecuencias_directas}` <- JSON de `bus.get(Keys.CONSECUENCIAS_DIRECTAS)`
- `{consecuencias_sistemicas}` <- JSON de `bus.get(Keys.CONSECUENCIAS_SISTEMICAS)`
- `{solucion_final}` <- `bus.get(Keys.SOLUCION_FINAL_TEXTO)`
- `{og_final}` <- `bus.get(Keys.OG_FINAL)`
- `{oes_finales}` <- OEs formateados como `"  OE1: ...\n  OE2: ..."`
- `{vis}` <- JSON de `bus.get(Keys.VARIABLES_INDEPENDIENTES)`
- `{condiciones_eu}` <- `bus.get(Keys.EU_CONDICIONES_FORMATEADAS)`

## 5. System Prompt
System prompt por defecto del Orchestrator (respuesta JSON estricta, rol de metodologo).

## 6. Logica de Validacion

### `on_ai_response(response, bus)`
1. Extrae `pregunta_investigacion` del response y actualiza UI (textbox principal + subpreguntas).
2. Extrae claves: `variables`, `hipotesis`, `matriz`, `validacion_consistencia`.
3. Muestra la matriz completa como JSON formateado en el textbox de vista previa.
4. Retorna `{"matriz_data": result}`.

### `on_complete(bus, final_data)`
1. Obtiene `final_data` o llama a `self.get_data()`.
2. Extrae `matriz_data` del diccionario.
3. **Validacion critica**: Si `pregunta_investigacion.principal` esta vacia, lanza `ValueError("La pregunta de investigacion principal es requerida.")`.
4. Guarda en bus: `bus.set(Keys.MATRIZ_CONSISTENCIA, matriz_data)`.
5. Guarda version: `bus.save_version("f3.matriz_consistencia", data)`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- La pregunta de investigacion principal es obligatoria para completar el bloque.
- Los codigos de variable (VD, VI1, VM1, VC1) son solo para campos `id` y `variable` en la matriz; todo texto narrativo usa nombres descriptivos completos.
- La pregunta principal debe ser la transformacion interrogativa directa del OG, coincidiendo en metrica, direccion, medios y contexto.
- La linea base nunca se inventa: siempre "Se levantara linea base (T0)".
- La seccion `matriz` debe contener una fila por cada variable definida, con los 9 campos completos.
- Indicadores deben ser SMART y preferentemente cuantitativos.
- Subpreguntas se derivan 1:1 de los OEs.
- Variables mediadoras y de control son opcionales pero deben justificarse si se incluyen.
- OG y OEs incluidos en la matriz DEBEN ser copia textual de los datos canonicos del arbol de objetivos (canonical.obj_central → OG, canonical.medio_d1..d5 → OEs). Regla C18.

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 2000 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

### Tablas Word Nativas (Regla 4)
- TODAS las tablas DEBEN ser tablas Word reales (doc.add_table())
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por párrafo introductorio (80+ palabras)
- CADA tabla seguida por párrafo analítico (100+ palabras)
- NUNCA tablas de texto con "|" como separador

## 8. Formato de Salida (Markdown con headings explicitos)

IMPORTANTE: El LLM DEBE usar los headings exactos listados abajo. El sistema de extraccion canonica
(memory/services.py) usa regex sobre estos headings para extraer PP_GRAL, PP_OEn, H_GRAL, H_OEn.
Si los headings no coinciden, la extraccion falla silenciosamente.

```markdown
## Matriz de Consistencia

### Pregunta de investigacion principal

¿[Transformacion interrogativa directa del OG, manteniendo metrica, direccion, medios y contexto]?

### Subpreguntas de investigacion

1. ¿[Subpregunta derivada del OE1]?
2. ¿[Subpregunta derivada del OE2]?
3. ¿[Subpregunta derivada del OE3]?

### Objetivo General

[Copiar TEXTUALMENTE el OG validado en F2]

### Objetivos Especificos

- OE1: [Copiar TEXTUALMENTE el OE1 validado en F2]
- OE2: [Copiar TEXTUALMENTE el OE2 validado en F2]
- OE3: [Copiar TEXTUALMENTE el OE3 validado en F2]

### Hipotesis general

Se espera que [prediccion direccional sobre la VD con metrica especifica, p<0.05, % minimo de cambio].

### Hipotesis especificas

- H2: [Hipotesis especifica para VI1/OE1 con metrica cuantitativa]
- H3: [Hipotesis especifica para VI2/OE2 con metrica cuantitativa]
- H4: [Hipotesis especifica para VI3/OE3 con metrica cuantitativa]

### Esquema de variables

| Codigo | Tipo | Nombre | Definicion operacional | Unidad |
|--------|------|--------|----------------------|--------|
| VD | Dependiente | [nombre completo] | [que se mide + como] | [unidad] |
| VI1 | Independiente | [nombre completo] | [definicion] | [unidad] |
| VM1 | Mediadora | [nombre completo] | [definicion] | [unidad] |
| VC1 | Control | [nombre completo] | [definicion] | [unidad] |

### Matriz de medicion

| Componente | Variable | Indicadores | Unidad | Tecnica/Instrumento | Fuente | Momento | Observaciones |
|---|---|---|---|---|---|---|---|
| Problema/OG | VD: [nombre] | [indicador SMART] | [unidad] | [instrumento] | [fuente real] | T0, T1, T2 | [notas] |
| OE1 | VI1: [nombre] | [indicador SMART] | [unidad] | [instrumento] | [fuente real] | T0, T1 | [notas] |

### Validacion de consistencia

**Checks cumplidos:**
- [check 1]
- [check 2]

**Riesgos detectados:**
- [riesgo 1 y como corregirlo]
```

### Reglas de formato para extraccion canonica

- **PP_GRAL**: El extractor busca el texto bajo "### Pregunta de investigacion principal". DEBE ser interrogativa (¿...?).
- **PP_OE1..n**: El extractor busca items numerados bajo "### Subpreguntas". DEBE haber una subpregunta por cada OE.
- **H_GRAL**: El extractor busca texto bajo "### Hipotesis general". Debe iniciar con "Se espera que".
- **H_OE1..n**: El extractor busca items bajo "### Hipotesis especificas" con prefijo H2:, H3:, etc.
- **OG_V**: El extractor busca texto bajo "### Objetivo General".
- **OEs_V**: El extractor busca items bajo "### Objetivos Especificos" con prefijo OE1:, OE2:, etc.

## 9. Interaccion con Usuario
**Tipo**: `form`

Componentes UI:
- **Pregunta de investigacion principal**: CTkTextbox editable (altura 60px).
- **Subpreguntas**: 3+ CTkTextbox editables (altura 40px cada uno). Se crean tantos como subpreguntas existan o minimo 3.
- **Matriz completa (JSON)**: CTkTextbox de solo lectura (altura 200px) con las secciones `variables`, `hipotesis`, `matriz` y `validacion_consistencia` como JSON formateado.

Flujo de interaccion:
1. El usuario revisa datos precargados de fases anteriores.
2. Pulsa "Generar con IA" para obtener la matriz completa.
3. La IA rellena pregunta, subpreguntas y la matriz JSON.
4. El usuario puede editar la pregunta y subpreguntas manualmente.
5. Pulsa "Completar" para validar y guardar.

## 10. Dependencias de Servicios
- **AIService**: Llamada JSON via Orchestrator para generar la matriz.
- **RAGService**: Consulta `pcm_knowledge` para contexto de Marco Logico / PCM.
- **DataBus**: Lectura de 11 keys requeridas + escritura de `MATRIZ_CONSISTENCIA`.
