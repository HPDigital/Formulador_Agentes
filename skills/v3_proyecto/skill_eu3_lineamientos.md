---
name: skill-eu3-lineamientos
description: >
  Extrae criterios de evaluacion, condiciones de ejecucion, requisitos de propuesta,
  prioridades transversales y marco logico requerido de la convocatoria EU via IA.
  Genera condiciones formateadas para inyeccion en prompts downstream.
interaction_type: confirmation_required
---

# Skill EU.3 — Lineamientos y Condiciones EU

## 1. Proposito
Definir criterios de evaluacion, sectores tematicos, prioridades y requisitos de la convocatoria EU.
Auto-relleno desde EU.1 via LLM. Output: `EU_LINEAMIENTOS` + `EU_CONDICIONES_FORMATEADAS`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.EU_FUENTE_TEXTO` (`"datos.eu.fuente_texto"`) | `str` | Texto serializado de documentos fuente de la convocatoria EU (output de EU.1). |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.EU_LINEAMIENTOS` (`"datos.eu.lineamientos"`) | `dict` | Diccionario con 6 secciones: `criterios_evaluacion`, `requisitos_propuesta`, `condiciones_ejecucion`, `prioridades_transversales`, `marco_logico_requerido`, `resumen_ejecutivo`. |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Texto formateado con restricciones clave para inyeccion en prompts de fases posteriores (limites numericos, criterios, prioridades). |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"criterios evaluacion convocatoria EU lineamientos condiciones ejecucion PCM"
```

## 4. Prompt de IA
```
Se te proporciona un TEXTO fuente de una convocatoria de subvenciones EU.
Tu tarea es generar un RESUMEN ESTRUCTURADO de todos los lineamientos,
condiciones, criterios de evaluacion y requisitos que el proyecto debe cumplir
para ser evaluado favorablemente.

TEXTO FUENTE:
---
{texto_fuente}
---

{rag_context}

Genera un JSON con esta estructura exacta. Extrae TODA la informacion relevante.
Si un campo no se encuentra, pon "" o []. NO inventes datos.

{
  "criterios_evaluacion": {
    "relevancia": {
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0,
      "puntuacion_minima_aprobacion": 0
    },
    "diseno_metodologia": {
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    },
    "sostenibilidad": {
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    },
    "capacidad_operativa": {
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    },
    "presupuesto_eficiencia": {
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    },
    "puntuacion_total_maxima": 0,
    "puntuacion_minima_global": 0
  },
  "requisitos_propuesta": {
    "formato_nota_conceptual": "",
    "formato_solicitud_completa": "",
    "idioma": "",
    "paginas_maximas_concepto": 0,
    "paginas_maximas_solicitud": 0,
    "documentos_requeridos": [],
    "sistema_presentacion": ""
  },
  "condiciones_ejecucion": {
    "periodo_ejecucion_max_meses": 0,
    "costes_indirectos_max_pct": 0,
    "reserva_imprevistos_max_pct": 0,
    "comunicacion_visibilidad": "",
    "auditorias": "",
    "informes_requeridos": [],
    "plazo_informes_dias": 0,
    "subcontratacion_max_pct": 0,
    "compras_reglas": ""
  },
  "prioridades_transversales": {
    "genero": "",
    "medio_ambiente": "",
    "derechos_humanos": "",
    "gobernanza": "",
    "otros": ""
  },
  "marco_logico_requerido": {
    "formato": "",
    "niveles": "",
    "indicadores_requeridos": "",
    "linea_base_requerida": ""
  },
  "resumen_ejecutivo": ""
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
1. Asegura todas las secciones con `ensure_sections()`.
2. Actualiza widget de resumen ejecutivo si existe.
3. Actualiza widgets de criterios de evaluacion (puntuacion total, minima, y por criterio: peso_pct, puntuacion_maxima, sub_criterios).
4. Actualiza formularios de secciones (requisitos, condiciones, prioridades, marco logico).
5. Retorna el dict completo.

### `on_complete()`
1. Obtiene datos del formulario o `final_data`.
2. Asegura todas las secciones con `ensure_sections()`.
3. Guarda lineamientos: `bus.set(Keys.EU_LINEAMIENTOS, data)`.
4. **Genera condiciones formateadas** con `format_condiciones(data)` — texto plano con limites numericos, criterios clave y prioridades para inyeccion en prompts downstream.
5. Guarda condiciones: `bus.set(Keys.EU_CONDICIONES_FORMATEADAS, condiciones)`.
6. Guarda version y marca completo.

**Nota**: No hay validacion de campos minimos requeridos en `on_complete()`. Todos los campos son opcionales.

## 7. Reglas de Negocio
- 5 criterios de evaluacion estandar EU: Relevancia, Diseno y Metodologia, Sostenibilidad, Capacidad Operativa, Presupuesto y Eficiencia.
- Cada criterio tiene: peso_pct, sub_criterios (lista), puntuacion_maxima.
- `relevancia` tiene campo adicional `puntuacion_minima_aprobacion`.
- Scores globales: `puntuacion_total_maxima`, `puntuacion_minima_global`.
- `ensure_sections()` inicializa secciones faltantes: `resumen_ejecutivo` como `""`, `criterios_evaluacion` con scores en 0, resto como `{}`.
- `format_condiciones()` genera un bloque de texto con 4 secciones: CONDICIONES DE EJECUCION, CRITERIOS DE EVALUACION, PRIORIDADES TRANSVERSALES, MARCO LOGICO REQUERIDO.
- Campos de lista (`documentos_requeridos`, `informes_requeridos`) se convierten entre lista y textarea (newline-separated) via `_list_to_textarea()` / `_textarea_to_list()`.
- Las condiciones formateadas se usan en prompts de fases posteriores (F0-F11) para que la IA respete restricciones de la convocatoria.

## 8. Esquema JSON de Respuesta
```json
{
  "criterios_evaluacion": {
    "relevancia": {
      "peso_pct": "integer",
      "sub_criterios": ["string"],
      "puntuacion_maxima": "integer",
      "puntuacion_minima_aprobacion": "integer"
    },
    "diseno_metodologia": {
      "peso_pct": "integer",
      "sub_criterios": ["string"],
      "puntuacion_maxima": "integer"
    },
    "sostenibilidad": {
      "peso_pct": "integer",
      "sub_criterios": ["string"],
      "puntuacion_maxima": "integer"
    },
    "capacidad_operativa": {
      "peso_pct": "integer",
      "sub_criterios": ["string"],
      "puntuacion_maxima": "integer"
    },
    "presupuesto_eficiencia": {
      "peso_pct": "integer",
      "sub_criterios": ["string"],
      "puntuacion_maxima": "integer"
    },
    "puntuacion_total_maxima": "integer",
    "puntuacion_minima_global": "integer"
  },
  "requisitos_propuesta": {
    "formato_nota_conceptual": "string",
    "formato_solicitud_completa": "string",
    "idioma": "string",
    "paginas_maximas_concepto": "integer",
    "paginas_maximas_solicitud": "integer",
    "documentos_requeridos": ["string"],
    "sistema_presentacion": "string"
  },
  "condiciones_ejecucion": {
    "periodo_ejecucion_max_meses": "integer",
    "costes_indirectos_max_pct": "integer",
    "reserva_imprevistos_max_pct": "integer",
    "comunicacion_visibilidad": "string",
    "auditorias": "string",
    "informes_requeridos": ["string"],
    "plazo_informes_dias": "integer",
    "subcontratacion_max_pct": "integer",
    "compras_reglas": "string"
  },
  "prioridades_transversales": {
    "genero": "string",
    "medio_ambiente": "string",
    "derechos_humanos": "string",
    "gobernanza": "string",
    "otros": "string"
  },
  "marco_logico_requerido": {
    "formato": "string",
    "niveles": "string",
    "indicadores_requeridos": "string",
    "linea_base_requerida": "string"
  },
  "resumen_ejecutivo": "string"
}
```

## 9. Interaccion con Usuario
**Tipo**: `confirmacion`

- Textarea para resumen ejecutivo.
- Cards de criterios de evaluacion con campos editables (peso %, puntuacion max, sub-criterios como textarea).
- Scores globales editables (puntuacion total maxima, puntuacion minima global).
- 4 secciones de formulario SmartForm: Requisitos de la Propuesta, Condiciones de Ejecucion, Prioridades Transversales, Marco Logico Requerido.
- La IA rellena todos los campos automaticamente; el usuario revisa y ajusta.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Extraccion de lineamientos y criterios desde texto fuente via LLM. |
| `RAGService` | Consulta a base de conocimiento `pcm_knowledge` para contexto de PCM/EU. |
| `SmartForm` (widget) | Renderizado de secciones de formulario editables. |
