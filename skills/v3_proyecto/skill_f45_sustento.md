---
name: skill-f45-sustento
description: >
  Genera informe academico-tecnico profundo por cada accion seleccionada.
  7 secciones obligatorias en Markdown. Min 200 palabras/seccion. max_tokens=16000.
  Prompt: FASE45_SUSTENTO_PROMPT. Fallback deterministico disponible.
interaction_type: autonomous
---

# Skill F4.5 — Sustento Tecnico

## 1. Proposito
Generar un informe academico-tecnico riguroso que sustente y justifique la seleccion de cada accion y sus indicadores. El informe se produce por cada accion seleccionada en F4.3, con 7 secciones obligatorias en formato Markdown, y sera revisado por evaluadores de la UE. Incluye fundamentacion teorica, diseno de implementacion, sistema de M&E, integracion en Marco Logico y referencias APA 7.

Block ID: `f4.sustento`
Block class: `BlockF4Sustento` en `blocks/formulador/block_f4_sustento.py`
Service: `fase45_sustento_service.py` (generacion determinista + LLM con `call_text`, max_tokens=16000)
Tipo de bloque: UI type `form`

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.OG_FINAL` (`"datos.f2.og_final"`) | `str` | Objetivo General final |
| `Keys.OES_FINALES` (`"datos.f2.oes_finales"`) | `list[str]` | Objetivos Especificos finales |
| `Keys.VD_NOMBRE` (`"datos.f2.vd_nombre"`) | `str` | Nombre de la variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` (`"datos.f2.variables_independientes"`) | `list[dict]` | Variables independientes |
| `Keys.F4_INDICADORES` (`"datos.f4.indicadores"`) | `dict` | Indicadores generados en F4.4 |

Inputs adicionales usados por el service (`extraer_contexto_f45()`):
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Zona de intervencion |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Colectivo destinatario |
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central |
| `Keys.VD_DEFINICION` (`"datos.f2.vd_definicion"`) | `str` | Definicion de la VD |
| `Keys.F4_SELECCIONES_VI` (`"datos.f4.selecciones_vi"`) | `dict` | Acciones seleccionadas por VI (de F4.3) |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.F4_SUSTENTO` (`"datos.f4.sustento"`) | `dict` | Diccionario con `sustento_por_vi` (lista de sustentos por VI) y `sustento_integral` (parrafo integrador) |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"sustento teorico empirico justificacion intervencion {vd_nombre} {problema_ampliado}"
```

## 4. Prompt de IA

Prompt completo (fuente: `config/prompts/_fase4.py` — `FASE45_SUSTENTO_PROMPT`):

```
Eres un experto academico y tecnico en formulacion de proyectos de cooperacion
internacional (marco UE / PCM), con amplia experiencia en investigacion aplicada.

CONTEXTO DEL PROYECTO:
- Zona de intervencion: {donde}
- Colectivo destinatario: {quien_que}
- Problema central: {problema}
- Objetivo General: {og_final}
- Objetivos Especificos:
{oes_finales}

VARIABLE DEPENDIENTE:
  Nombre: {vd_nombre}
  Definicion: {vd_definicion}

VARIABLE INDEPENDIENTE ACTUAL:
  Nombre: {vi_nombre}
  Definicion: {vi_definicion}
  OE asociado: {oe_asociado}

ACCION A SUSTENTAR:
  Titulo: {accion_titulo}
  Fuente/origen: {accion_fuente}
  Snippet de evidencia: {accion_snippet}

INDICADORES DE EJECUCION ASOCIADOS:
{indicadores_texto}

{condiciones_eu}
{costos_referencia}

ESTRUCTURA OBLIGATORIA (7 secciones, Markdown con ## por seccion):

## 1. IDENTIFICACION DE LA ACCION
- Nombre completo, VI, OE vinculado, origen de evidencia
- Mecanismo causal: accion -> VI -> VD

## 2. FUNDAMENTACION TEORICA Y EMPIRICA
- Marco teorico, evidencia empirica (3-5 estudios)
- Mecanismos causales, limitaciones, condiciones de exito
- Relevancia para la zona y poblacion especificas

## 3. DISENO DE IMPLEMENTACION
- Actividades principales (min 5), secuencia temporal
- RRHH, materiales, equipamiento
- Criterios de focalizacion, participacion comunitaria

## 4. SISTEMA DE MONITOREO Y EVALUACION
- Justificacion tecnica de cada indicador de ejecucion
- Metodologia de recoleccion (instrumentos, frecuencia, responsables)
- Linea base, umbrales de alerta, sistema de reporte

## 5. INTEGRACION EN EL MARCO LOGICO
- Cadena: Accion -> Outputs -> Outcomes -> Impacto
- Supuestos criticos, riesgos, mitigacion
- Sinergias con otras acciones, contribucion al OG

## 6. TABLA DE EVIDENCIA Y VERIFICACION
- Fuentes primarias y secundarias por indicador
- Protocolo de verificacion, criterios de calidad
- Plan de contingencia

## 7. REFERENCIAS BIBLIOGRAFICAS
- Min 8 referencias APA 7
- Articulos, documentos internacionales, evaluaciones, guias
- Ultimos 10 anios, min 2 referencias regionales/pais

REGLAS:
1. Espanol academico formal.
2. Min 200 palabras por seccion.
3. Datos concretos y cifras.
4. Referencias plausibles y consistentes.
5. Formato Markdown puro (NO JSON).
6. NO estimaciones presupuestarias (se trabajan en F4.6).
```

Placeholders resueltos por el service:
- `{donde}`, `{quien_que}`, `{problema}`, `{og_final}`, `{oes_finales}`
- `{vd_nombre}`, `{vd_definicion}`
- `{vi_nombre}`, `{vi_definicion}`, `{oe_asociado}`
- `{accion_titulo}`, `{accion_fuente}`, `{accion_snippet}`
- `{indicadores_texto}` <- indicadores de F4.4 asociados a esta accion
- `{condiciones_eu}`, `{costos_referencia}`

## 5. System Prompt

System prompt especifico para F4.5 (reemplaza el system prompt restrictivo por defecto):

```
Eres un experto academico y tecnico en formulacion de proyectos de cooperacion
internacional (marco UE / PCM). Tu tarea es redactar informes de sustento tecnico
rigurosos, exhaustivos, en espanol academico formal y en formato Markdown. Incluye
soluciones, actividades de implementacion, presupuestos y todo lo que se te pida.
```

Nota: Este system prompt permite soluciones y actividades (a diferencia del system prompt por defecto que las prohibe).

## 6. Logica de Validacion

### Modos de generacion
1. **LLM** (`call_text`, max_tokens=16000): Genera Markdown completo por accion.
2. **Deterministico** (plantilla sin API): Genera estructura minima con campos placeholder.

### `on_ai_response(response, bus)` (V2 bloque)
1. Extrae `sustento_por_vi` (lista de dicts con vi_id y secciones JSON).
2. Actualiza textboxes individuales por VI con JSON formateado.
3. Extrae `sustento_integral` y actualiza textbox integral.
4. Retorna `{"sustento_data": result}`.

### `on_complete(bus, final_data)`
1. Obtiene `final_data` o llama a `self.get_data()`.
2. Extrae `sustento_data`.
3. **Validacion**: Si `sustento_integral` esta vacio Y `sustento_por_vi` esta vacio, lanza `ValueError("Se requiere al menos el sustento de una accion o el sustento integral.")`.
4. Guarda en bus: `bus.set(Keys.F4_SUSTENTO, sustento_data)`.
5. Guarda version y marca completo.

## 7. Reglas de Negocio
- Se genera 1 informe completo por cada accion seleccionada en F4.3.
- 7 secciones obligatorias (la numeracion original del prompt config lista 7 secciones; el bloque V2 simplifica a 8 campos por seccion tipo JSON).
- Minimo 200 palabras por seccion.
- Tono: espanol academico formal, tercera persona.
- Referencias: minimo 8 en formato APA 7, ultimos 10 anios, al menos 2 regionales.
- NO incluir estimaciones presupuestarias (se trabajan en F4.6).
- El formato de salida es Markdown puro en el service V1 y JSON con secciones en el bloque V2.
- Los indicadores de F4.4 asociados a la accion deben justificarse tecnicamente en la seccion 4.
- La cadena logica Accion -> Outputs -> Outcomes -> Impacto debe ser explicita en seccion 5.
- El sustento integral (parrafo de 80-120 palabras) integra todas las acciones en un solo texto.

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 3500 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

Formato V2 bloque:
```json
{
  "sustento_por_vi": [
    {
      "vi_nombre": "nombre de la VI",
      "vi_id": "VI1",
      "secciones": {
        "fundamento_teorico": "...",
        "evidencia_empirica": "...",
        "pertinencia_local": "...",
        "mecanismo_causal": "...",
        "poblacion_objetivo": "...",
        "resultados_esperados": "...",
        "riesgos_limitaciones": "...",
        "referencias_clave": ["Autor (anio)", "Autor (anio)"]
      }
    }
  ],
  "sustento_integral": "Parrafo general que integra todas las acciones (80-120 palabras)"
}
```

Formato V1 service (Markdown):
```markdown
## 1. IDENTIFICACION DE LA ACCION
[contenido min 200 palabras]

## 2. FUNDAMENTACION TEORICA Y EMPIRICA
[contenido min 200 palabras]

## 3. DISENO DE IMPLEMENTACION
[contenido min 200 palabras, min 5 actividades]

## 4. SISTEMA DE MONITOREO Y EVALUACION
[contenido min 200 palabras]

## 5. INTEGRACION EN EL MARCO LOGICO
[contenido min 200 palabras]

## 6. TABLA DE EVIDENCIA Y VERIFICACION
[contenido min 200 palabras]

## 7. REFERENCIAS BIBLIOGRAFICAS
[min 8 referencias APA 7]
```

## 9. Interaccion con Usuario
**Tipo**: `form`

Componentes UI:
- **Sustento por VI**: Un CTkTextbox (altura 180px) por cada Variable Independiente, mostrando las 8 secciones del sustento como JSON formateado. Encabezado con nombre y color accent.
- **Etiqueta de secciones**: Label con las 8 secciones: fundamento_teorico, evidencia_empirica, pertinencia_local, mecanismo_causal, poblacion_objetivo, resultados_esperados, riesgos_limitaciones, referencias_clave.
- **Sustento integral**: CTkTextbox (altura 100px) con el parrafo integrador de todas las acciones.

Flujo de interaccion:
1. Las VIs cargadas del DataBus generan textboxes individuales.
2. El usuario pulsa "Generar con IA" para cada VI o todas.
3. La IA genera el sustento completo (7 secciones Markdown en V1, 8 campos JSON en V2).
4. El usuario puede editar cada sustento manualmente.
5. Pulsa "Completar" para validar y guardar.

## 10. Dependencias de Servicios
- **AIService**: Llamada `call_text` (Markdown) con `max_tokens=16000` via service V1; o llamada JSON via Orchestrator en V2.
- **RAGService**: Consulta `pcm_knowledge` para contexto de sustento tecnico.
- **fase45_sustento_service.py**: Service V1 con system prompt dedicado (`_SYSTEM_PROMPT_F45`), extraccion de contexto (`extraer_contexto_f45()`), y fallback deterministico.
- **DataBus**: Lectura de 5 keys requeridas (incluyendo `F4_INDICADORES` de F4.4) + escritura de `F4_SUSTENTO`.
