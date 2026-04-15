---
name: skill-f71-marco-logico-oficial
description: >
  Subfase F7.1 - Marco Logico Oficial formato A.2 de la Union Europea. Genera las dos
  tablas oficiales: (1) Logica de intervencion con indicadores SMART/QQTT, fuentes y
  supuestos; (2) Actividades detalladas con insumos, importes y supuestos. Usa Excel oficial EU.
interaction_type: autonomous
---

# Skill F7.1 — Marco Logico Oficial A.2

## 1. Proposito

Generar el Marco Logico Oficial en formato A.2 de la Comision Europea, completando
celda a celda la plantilla oficial con DOS tablas:

**Tabla 1 — Matriz del Marco Logico** (8 columnas, filas 3-26):
Niveles: Impacto (OG) -> Efectos (OE) -> Productos (outputs). Cada nivel con
indicadores OVV (QQTT), valores base/meta, fuentes de datos y supuestos.

**Tabla 2 — Matriz de Actividades** (4 columnas, filas 28-44):
Actividades numeradas por producto con insumos, importes indicativos en EUR y supuestos.

Los indicadores provienen de F4.4, los costos de F4.6 y F5.2, la estructura del
logframe de F5.1, y la operacionalizacion de F6. El servicio `fase7_docgen_service.py`
genera el documento Excel/DOCX final.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Logframe completo de F5.1 |
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `dict` | Actividades y cronograma de F5.2 |
| `Keys.F4_INDICADORES` (`datos.f4.indicadores`) | `dict` | Indicadores de ejecucion por accion (F4.4) |
| `Keys.F4_COSTOS_UNITARIOS` (`datos.f4.costos_unitarios`) | `dict` | Costos unitarios por accion (F4.6) |
| `Keys.F6_MATRIZ_OPERACIONALIZACION` (`datos.f6.matriz_operacionalizacion`) | `dict` | Matriz de operacionalizacion de variables (F6) |

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F7_MARCO_LOGICO` (`datos.f7.marco_logico`) | `dict` | Estructura con tabla_marco_logico, tabla_actividades y resumen_coherencia |

## 3. Fuentes RAG

```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"marco logico oficial UE formato A2 logica intervencion OVV supuestos {og_final}"
```

## 4. Prompt de IA

### Prompt V2 (PROMPT_MARCO_LOGICO_OFICIAL — `prompts/fase7_11.py`)

```
Eres experto en formulacion de proyectos UE. Genera el MARCO LOGICO OFICIAL formato A.2
con DOS tablas: (1) Logica de intervencion y (2) Actividades detalladas.

=== DATOS DEL PROYECTO ===
Marco Logico F5: {logframe}
Actividades F5: {actividades}
Indicadores F4: {indicadores}
Costos unitarios F4: {costos_unitarios}
Matriz Operacionalizacion F6: {matriz_operacionalizacion}

=== TABLA 1 -- MARCO LOGICO (A.2) ===
Columnas: Nivel | Descripcion | Indicadores OVV | Fuentes verificacion | Supuestos/Riesgos
Niveles: Impacto (OG) -> Resultados (OEs) -> Productos -> Actividades

=== TABLA 2 -- ACTIVIDADES DETALLADAS ===
Columnas: ID | Descripcion | Responsable | Mes inicio | Mes fin | Costo EUR

=== REGLAS ===
1. Indicadores OVV: SMART con linea base, meta y plazo explicitos
2. Fuentes de verificacion: documentos reales y verificables
3. Supuestos: condiciones externas criticas para la cadena causal
4. Actividades con codigos jerarquicos (R.P.A)
5. Costos en EUR coherentes con presupuesto disponible
6. FECHAS RELATIVAS OBLIGATORIO: PROHIBIDO usar anos absolutos (2023, 2024, 2025, etc.).
   Todos los plazos en MESES relativos al inicio del proyecto.
```

### Prompt V1 (FASE7_MARCO_LOGICO_PROMPT — `config/prompts/_fase7_11.py`)

Prompt muy detallado que especifica celda a celda la plantilla A.2 con:

**Tabla 1 — 8 columnas**:
- A: "Resultados" (etiqueta del nivel)
- B: "Cadena de resultados" (texto descriptivo)
- C: "Indicador" (OVI con QQTT)
- D: "Valor actual / Base de referencia (al mes 0)"
- E: "Objetivo / Meta (al mes N)"
- F: "Valor actual (evaluacion final)" — SIEMPRE VACIO ("")
- G: "Fuente de los datos"
- H: "Supuestos"

**Filas**: Impacto (hasta 3 indicadores), Efectos (hasta 4 indicadores), Producto 1..4 (hasta 4 indicadores cada uno).

**Tabla 2 — 4 columnas**:
- B: "Productos" (nombre del producto)
- C-D: "Actividades" (descripcion numerada)
- E-F: "Insumos e importes indicativos" (recursos + monto EUR)
- G: "Supuestos" (condiciones externas)

Placeholders del prompt V1:
`{donde}`, `{quien_que}`, `{problema}`, `{og_final}`, `{oe_principal}`,
`{resultados_logframe}`, `{actividades_logframe}`, `{resumen_indicadores}`,
`{resumen_presupuesto}`, `{resumen_f52}`, `{resumen_f3}`, `{resumen_f6}`,
`{resumen_f45}`, `{condiciones_eu}`

12 reglas criticas incluyendo:
- PROHIBIDO inventar datos
- Indicadores SMART con valores numericos y plazos
- PROHIBIDO anos absolutos, solo meses relativos
- TODAS las actividades de F5.1 y F5.2 deben aparecer
- Operacionalizacion F6 para indicadores y fuentes de datos
- Consistencia F3 para coherencia vertical/horizontal
- Sustentos F4.5 para detallar insumos e importes

## 5. System Prompt

```
Eres un formulador senior de proyectos de cooperacion internacional,
especializado en metodologia PCM (Project Cycle Management) de la Union
Europea (EuropeAid/DG INTPA). Tu tarea es completar celda a celda la
plantilla oficial A.2 Marco Logico de la UE. Responde SOLO con JSON valido.
Incluye indicadores SMART con valores base y meta en MESES RELATIVOS
(al mes 0, al mes 12, al mes 24 -- NUNCA anos absolutos como 2025 o 2028),
fuentes de verificacion reales, supuestos externos, insumos y costes.
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae `response["tabla_marco_logico"]` — puebla MixedFormTable (Tabla 1).
2. Extrae `response["tabla_actividades"]` — puebla EditableTable (Tabla 2).
3. Extrae `response["resumen_coherencia"]` — puebla textbox de coherencia.
4. Retorna `{"marco_logico_data": result}`.

### `on_complete()`
1. Obtiene datos de `final_data` o `self.get_data()`.
2. Extrae `marco_logico_data`.
3. **Validacion critica**: Si `tabla_marco_logico` esta vacia, lanza `ValueError("La Tabla 1 del Marco Logico Oficial (A.2) es requerida.")`.
4. **Validacion critica**: Si `tabla_actividades` esta vacia, lanza `ValueError("La Tabla 2 de Actividades del Marco Logico es requerida.")`.
5. Guarda en bus: `bus.set(Keys.F7_MARCO_LOGICO, ml_data)`.
6. Guarda version y marca completo.

## 7. Reglas de Negocio

- **2 tablas obligatorias**: Tabla 1 (Logica de intervencion) y Tabla 2 (Actividades detalladas). Ambas requeridas.
- **Indicadores QQTT/SMART**: Quality (que), Quantity (cuanto), Target (para quien), Time (para cuando). Con valor base y meta explicitos.
- **FECHAS RELATIVAS (CRITICO)**: PROHIBIDO anos absolutos (2023-2028). Siempre meses relativos: "al mes 0", "al mes 12", "al mes 24". Si los datos de entrada contienen anos absolutos, convertir a meses relativos.
- **Columna F siempre vacia**: "Valor actual (evaluacion final)" = "" en todos los niveles.
- **Supuestos de Impacto**: Siempre "No aplicable a nivel de impacto".
- **Fuentes de verificacion**: Documentos reales y verificables (INE, censos, encuestas, registros oficiales). NO usar "informes del proyecto" como fuente principal.
- **TODAS las actividades**: De F5.1 y F5.2 deben aparecer en Tabla 2. Codigos jerarquicos R.P.A.
- **Costos en EUR**: Coherentes con presupuesto de F4.6 y F5.2.
- **Coherencia con F6**: Usar indicadores, metodos y fuentes de la Matriz de Operacionalizacion.
- **Coherencia con F3**: Respetar la validacion de coherencia vertical/horizontal.
- **1-4 indicadores por nivel**: Cada producto/resultado debe tener al menos 1 indicador, preferiblemente 2-3.
- **PROHIBIDO inventar datos**: Usar exclusivamente datos de fases anteriores.
- UI tipo `mixed_form_table` con MixedFormTable + EditableTable.
- Bloque no opcional (`optional = False`).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 1500 palabras para el contenido narrativo de este skill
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

## 8. Esquema JSON de Respuesta

### Esquema V2 (PROMPT_MARCO_LOGICO_OFICIAL)

```json
{
  "tabla_marco_logico": [
    {
      "nivel": "Impacto",
      "id": "OG",
      "descripcion": "...",
      "indicadores_ovv": [
        {"id": "I.OG.1", "descripcion": "...", "linea_base": "...", "meta": "...", "plazo": "..."}
      ],
      "fuentes_verificacion": ["..."],
      "supuestos": ["..."]
    }
  ],
  "tabla_actividades": [
    {
      "id": "1.1.1",
      "resultado_id": "R1",
      "descripcion": "...",
      "responsable": "...",
      "mes_inicio": 1,
      "mes_fin": 2,
      "costo_eur": 0.0,
      "es_critica": false
    }
  ],
  "resumen_coherencia": "Descripcion breve de la logica causal (50-80 palabras)"
}
```

### Esquema V1 (FASE7_MARCO_LOGICO_PROMPT — formato plantilla A.2 oficial)

```json
{
  "marco_logico": {
    "impacto": {
      "cadena_resultados": "Texto del Objetivo General completo",
      "indicadores": [
        {
          "indicador": "Texto del indicador QQTT",
          "valor_base": "Valor al mes 0 (ej: 0.733 al mes 0)",
          "objetivo": "Meta al mes N (ej: 0.8 al mes 24)",
          "fuente_datos": "Instituto Nacional de Estadistica, censos..."
        }
      ],
      "supuestos": "No aplicable a nivel de impacto"
    },
    "efectos": {
      "cadena_resultados": "Texto del Objetivo Especifico completo",
      "indicadores": [
        {
          "indicador": "1.1 Indicador de outcome...",
          "valor_base": "0 al mes 0",
          "objetivo": "300 al mes 24",
          "fuente_datos": "Encuestas de Linea Base"
        }
      ],
      "supuestos": "La situacion sociopolitica permanece estable..."
    },
    "productos": [
      {
        "nombre": "Producto 1",
        "cadena_resultados": "Descripcion del producto/output 1",
        "indicadores": [
          {
            "indicador": "Indicador del producto con QQTT",
            "valor_base": "0 al mes 0",
            "objetivo": "Meta al mes 24",
            "fuente_datos": "..."
          }
        ],
        "supuestos": "Condiciones externas..."
      }
    ]
  },
  "matriz_actividades": [
    {
      "producto": "Producto 1: Descripcion corta",
      "actividades": [
        {
          "codigo": "1.1",
          "actividad": "Descripcion de la actividad",
          "insumos_importes": "Insumos: equipo tecnico, materiales...\nImporte indicativo: EUR 15,000",
          "supuestos": "Personal contratado; permisos obtenidos"
        }
      ]
    }
  ]
}
```

## 9. Interaccion con Usuario

**Tipo de UI**: `mixed_form_table` (formulario mixto con tablas editables)

La UI presenta 3 secciones principales:

### Tabla 1 — Logica de Intervencion (MixedFormTable)

Campos del formulario por fila:
| Campo | Label | Tipo | Opciones |
|---|---|---|---|
| nivel | Nivel | select | Impacto, Resultado, Producto, Actividad |
| descripcion | Descripcion | textarea | altura 60px |
| indicadores_ovv | Indicadores OVV | textarea | altura 50px |
| fuentes_verificacion | Fuentes Verificacion | textarea | altura 50px |
| supuestos | Supuestos | text | - |

Columnas de la tabla resumen:
| Columna | Ancho |
|---|---|
| Nivel | 80px |
| Descripcion | 200px |
| Indicadores | 150px |
| Fuentes | 120px |

### Tabla 2 — Actividades Detalladas (EditableTable)

| Columna | Label | Ancho |
|---|---|---|
| actividad_id | ID | 60px |
| descripcion | Descripcion | 200px |
| responsable | Responsable | 100px |
| fecha_inicio | Inicio | 80px |
| fecha_fin | Fin | 80px |
| costo_eur | Costo EUR | 80px |

### Coherencia (textbox)

| Seccion | Label | Altura |
|---|---|---|
| Coherencia | "Resumen de coherencia del marco logico" | 70px |

- **Pre-llenado**: Se carga desde `bus.get(Keys.F7_MARCO_LOGICO)` o desde draft guardado.
- **Generacion IA**: Boton genera via `build_ai_prompt()` usando logframe, actividades, indicadores, costos y operacionalizacion.
- **Edicion manual**: El usuario puede agregar/editar/eliminar filas en ambas tablas y editar el textbox de coherencia.

## 10. Dependencias de Servicios

- `formulador.services.ai_service.AIService` — Generacion IA via orchestrator
- `formulador.services.rag_service.RAGService` — Contexto RAG desde `pcm_knowledge`
- `formulador.services.fase7_docgen_service` — Servicio de generacion documental (Excel/DOCX) para la plantilla A.2 oficial. Usa RAG con FAISS/TF-IDF, docxtpl para templates Word, y tiene system prompt propio (`SYSTEM_PROMPT_FASE7`) que permite texto plano ademas de JSON.
- `formulador.core.block_base.BlockBase` — Clase padre
- `formulador.core.schema.Keys` — Constantes de clave del DataBus
- `formulador.prompts.fase7_11.PROMPT_MARCO_LOGICO_OFICIAL` — Prompt V2
- `formulador.config.prompts._fase7_11.FASE7_MARCO_LOGICO_PROMPT` — Prompt V1 (formato plantilla A.2 celda a celda)
- `formulador.ui.widgets.editable_table.EditableTable` — Widget tabla editable para Tabla 2
- `formulador.ui.widgets.mixed_form_table.MixedFormTable` — Widget formulario+tabla para Tabla 1
