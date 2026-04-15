---
name: skill-eu2-datos
description: >
  Extrae datos estructurados del proyecto y convocatoria EU desde el texto fuente via IA.
  Formulario editable con 3 secciones: convocatoria, proyecto, elegibilidad.
  Merge strategy: IA solo rellena campos vacios, no sobreescribe.
interaction_type: confirmation_required
---

# Skill EU.2 — Datos del Proyecto EU

## 1. Proposito
Capturar y editar metadatos del proyecto y la convocatoria EU. Auto-relleno desde EU.1 via LLM.
Output: `EU_DATOS` (JSON dict con secciones "convocatoria", "proyecto", "elegibilidad").

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.EU_FUENTE_TEXTO` (`"datos.eu.fuente_texto"`) | `str` | Texto serializado de documentos fuente de la convocatoria EU (output de EU.1). |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.EU_DATOS` (`"datos.eu.datos"`) | `dict` | Diccionario con 3 secciones: `convocatoria` (12 campos), `proyecto` (17 campos), `elegibilidad` (11 campos). |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"convocatoria subvenciones EU datos proyecto {primeros 200 chars del texto fuente}"
```

## 4. Prompt de IA
```
Se te proporciona un TEXTO fuente que contiene informacion de una convocatoria
de subvenciones EU y/o documentos del proyecto. Tu tarea es EXTRAER todos los
datos identificativos y parametros del proyecto.

TEXTO FUENTE:
---
{texto_fuente}
---

{rag_context}

Extrae la informacion y devuelve SOLO un JSON valido con esta estructura exacta.
Si un campo no se encuentra en el texto, pon "" (cadena vacia). NO inventes datos.
Para campos numericos que no encuentres, pon 0.

{
  "convocatoria": {
    "referencia": "",
    "titulo_convocatoria": "",
    "organo_contratacion": "",
    "pais_organo": "",
    "programa_financiacion": "",
    "linea_presupuestaria": "",
    "fecha_publicacion": "",
    "fecha_limite_concept_note": "",
    "fecha_limite_full_application": "",
    "fecha_inicio_prevista": "",
    "lote": "",
    "titulo_lote": ""
  },
  "proyecto": {
    "titulo_proyecto": "",
    "id_proyecto": "",
    "objetivo_general_convocatoria": "",
    "objetivos_especificos_convocatoria": "",
    "sectores_tematicos": "",
    "zona_geografica_elegible": "",
    "duracion_minima_meses": 0,
    "duracion_maxima_meses": 0,
    "presupuesto_total_convocatoria_eur": 0,
    "subvencion_minima_eur": 0,
    "subvencion_maxima_eur": 0,
    "porcentaje_cofinanciacion_minimo": 0,
    "porcentaje_cofinanciacion_maximo": 0,
    "porcentaje_financiacion_eu_minimo": 0,
    "porcentaje_financiacion_eu_maximo": 0,
    "moneda": "EUR",
    "numero_subvenciones_previstas": 0
  },
  "elegibilidad": {
    "tipo_entidades_elegibles": "",
    "nacionalidad_solicitantes": "",
    "paises_ejecucion": "",
    "co_solicitantes_obligatorios": "",
    "experiencia_minima_anios": 0,
    "requisitos_financieros": "",
    "numero_maximo_propuestas": 0,
    "acciones_elegibles": "",
    "acciones_no_elegibles": "",
    "costes_elegibles": "",
    "costes_no_elegibles": ""
  }
}

Responde SOLO con JSON valido. Sin texto adicional.
```

Placeholders:
- `{texto_fuente}` — Contenido completo de `Keys.EU_FUENTE_TEXTO`.
- `{rag_context}` — Bloque opcional `"INFORMACION ADICIONAL DE CONTEXTO:\n---\n{rag_text}\n---\n"` si hay resultados RAG.

## 5. System Prompt
```
Eres un experto en convocatorias de cooperacion internacional
de la Union Europea (EuropeAid / DG INTPA / DG NEAR).
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Asegura que el response tenga las 3 secciones con `ensure_sections()`.
2. Obtiene datos existentes del bus (`Keys.EU_DATOS`), parseando JSON si es string.
3. Ejecuta `merge_ai_data(existing, ai_data)` — solo rellena campos vacios del existing (no sobreescribe).
4. Actualiza formularios UI si estan disponibles.
5. Retorna el dict mergeado.

### `on_complete()`
1. Obtiene datos del formulario o `final_data`.
2. Asegura las 3 secciones con `ensure_sections()`.
3. **Validacion critica**: Requiere al menos `titulo_proyecto` (seccion proyecto) O `referencia` (seccion convocatoria). Si ambos estan vacios lanza `ValueError("Datos minimos requeridos: titulo del proyecto o referencia de la convocatoria.")`.
4. Guarda en bus: `bus.set(Keys.EU_DATOS, data)`.
5. Guarda version y marca completo.

## 7. Reglas de Negocio
- La IA solo rellena campos vacios; nunca sobreescribe datos ingresados por el usuario.
- Se requiere al menos titulo del proyecto O referencia de convocatoria para completar.
- Las 3 secciones (`convocatoria`, `proyecto`, `elegibilidad`) siempre deben existir en el output.
- Campos string vacios se representan como `""`, campos numericos vacios como `0`.
- El bloque soporta carga de drafts previos para continuidad de sesion.
- Campos de la seccion convocatoria: referencia, titulo_convocatoria, organo_contratacion, pais_organo, programa_financiacion, linea_presupuestaria, fecha_publicacion, fecha_limite_concept_note, fecha_limite_full_application, fecha_inicio_prevista, lote, titulo_lote.
- Campos de la seccion proyecto: titulo_proyecto (requerido), id_proyecto, objetivo_general_convocatoria, objetivos_especificos_convocatoria, sectores_tematicos, zona_geografica_elegible, duracion_minima_meses, duracion_maxima_meses, presupuesto_total_convocatoria_eur, subvencion_minima_eur, subvencion_maxima_eur, porcentaje_cofinanciacion_minimo, porcentaje_cofinanciacion_maximo, porcentaje_financiacion_eu_minimo, porcentaje_financiacion_eu_maximo, moneda, numero_subvenciones_previstas.
- Campos de la seccion elegibilidad: tipo_entidades_elegibles, nacionalidad_solicitantes, paises_ejecucion, co_solicitantes_obligatorios, experiencia_minima_anios, requisitos_financieros, numero_maximo_propuestas, acciones_elegibles, acciones_no_elegibles, costes_elegibles, costes_no_elegibles.

## 8. Esquema JSON de Respuesta
```json
{
  "convocatoria": {
    "referencia": "string",
    "titulo_convocatoria": "string",
    "organo_contratacion": "string",
    "pais_organo": "string",
    "programa_financiacion": "string",
    "linea_presupuestaria": "string",
    "fecha_publicacion": "string (DD/MM/AAAA)",
    "fecha_limite_concept_note": "string (DD/MM/AAAA)",
    "fecha_limite_full_application": "string (DD/MM/AAAA)",
    "fecha_inicio_prevista": "string (DD/MM/AAAA)",
    "lote": "string",
    "titulo_lote": "string"
  },
  "proyecto": {
    "titulo_proyecto": "string (REQUERIDO)",
    "id_proyecto": "string",
    "objetivo_general_convocatoria": "string",
    "objetivos_especificos_convocatoria": "string",
    "sectores_tematicos": "string",
    "zona_geografica_elegible": "string",
    "duracion_minima_meses": "integer",
    "duracion_maxima_meses": "integer",
    "presupuesto_total_convocatoria_eur": "integer",
    "subvencion_minima_eur": "integer",
    "subvencion_maxima_eur": "integer",
    "porcentaje_cofinanciacion_minimo": "integer",
    "porcentaje_cofinanciacion_maximo": "integer",
    "porcentaje_financiacion_eu_minimo": "integer",
    "porcentaje_financiacion_eu_maximo": "integer",
    "moneda": "string (default: EUR)",
    "numero_subvenciones_previstas": "integer"
  },
  "elegibilidad": {
    "tipo_entidades_elegibles": "string",
    "nacionalidad_solicitantes": "string",
    "paises_ejecucion": "string",
    "co_solicitantes_obligatorios": "string",
    "experiencia_minima_anios": "integer",
    "requisitos_financieros": "string",
    "numero_maximo_propuestas": "integer",
    "acciones_elegibles": "string",
    "acciones_no_elegibles": "string",
    "costes_elegibles": "string",
    "costes_no_elegibles": "string"
  }
}
```

## 9. Interaccion con Usuario
**Tipo**: `confirmacion`

- Formulario con 3 secciones desplegables (convocatoria, proyecto, elegibilidad).
- El usuario puede editar cualquier campo antes o despues del auto-relleno por IA.
- La IA rellena campos vacios automaticamente desde el texto fuente; el usuario confirma/edita.
- SmartForm renderiza los campos segun su tipo (`text`, `textarea`, `number`).

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Extraccion de datos estructurados desde texto fuente via LLM. |
| `RAGService` | Consulta a base de conocimiento `pcm_knowledge` para contexto adicional. |
| `SmartForm` (widget) | Renderizado de formularios editables. |
