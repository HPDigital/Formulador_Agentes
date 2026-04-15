---
name: skill-f82-gantt
description: >
  Subfase F8.2 - Cronograma Gantt mensual. Genera el diagrama Gantt mes a mes
  con ruta critica, hitos clave y responsables por actividad, agrupado por
  resultado/producto. Duracion en MESES relativos.
interaction_type: autonomous
---

# Skill F8.2 — Cronograma Gantt

## 1. Proposito

Generar el cronograma Gantt mensual del proyecto con ruta critica, hitos de seguimiento
y responsables por actividad. Las actividades se agrupan por resultado/producto del marco
logico y se presentan en un widget BudgetGrid binario (1 = activo, 0 = inactivo por mes).
Los primeros 1-3 meses se reservan para preparacion y linea base; los ultimos 2-3 meses
para evaluacion final y cierre del proyecto.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Marco logico consolidado de la Fase 5 |
| `Keys.F8_PRESUPUESTO` (`datos.f8.presupuesto`) | `dict` | Presupuesto A.3 aprobado de F8.1 |
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `dict` | Actividades detalladas del logframe F5 |

Tambien lee del bus (sin ser dependencias formales):
- `Keys.DURACION_MESES` — duracion total del proyecto en meses (default: 24).
- `Keys.OG_FINAL` — para la consulta RAG.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F8_GANTT` (`datos.f8.gantt`) | `dict` | Cronograma Gantt completo con filas, hitos, ruta critica y resumen |

Estructura del dict guardado:
```json
{
  "gantt_filas": [...],
  "hitos": [...],
  "ruta_critica": [...],
  "resumen": "string"
}
```

## 3. Fuentes RAG

- `rag_sources = ["pcm_knowledge"]`
- Query RAG: `"cronograma gantt planificacion mensual ruta critica proyecto {og_final}"`

## 4. Prompt de IA

Constante: `PROMPT_GANTT` de `formulador.prompts.fase7_11`.

```
Eres experto en planificacion de proyectos. Genera el CRONOGRAMA GANTT mensual.

=== DATOS DEL PROYECTO ===
Marco Logico: {logframe}
Presupuesto A3: {presupuesto}
Actividades: {actividades}
Duracion: {duracion_meses} meses

=== REGLAS ===
1. Cada actividad tiene mes de inicio y fin (1 a N)
2. Identificar la ruta critica
3. Agrupar por resultado/producto
4. Incluir hitos clave (H) en meses especificos
5. Indicar responsable por actividad

Devuelve SOLO JSON:
{{
  "gantt_filas": [
    {{
      "id": "1.1.1",
      "tipo": "actividad",
      "resultado_id": "R1",
      "descripcion": "...",
      "responsable": "...",
      "mes_inicio": 1,
      "mes_fin": 3,
      "duracion_semanas": 8,
      "es_critica": false,
      "predecesoras": [],
      "costo_eur": 0.0
    }}
  ],
  "hitos": [
    {{"id": "H1", "descripcion": "...", "mes": 6, "tipo": "entrega"}}
  ],
  "ruta_critica": ["1.1.1", "1.2.1"],
  "duracion_total_meses": {duracion_meses},
  "resumen": "Descripcion breve del cronograma"
}}
```

Placeholders inyectados por `build_ai_prompt()`:
- `{logframe}` — JSON serializado de `Keys.F5_LOGFRAME`
- `{presupuesto}` — JSON serializado de `Keys.F8_PRESUPUESTO`
- `{actividades}` — JSON serializado de `Keys.F5_ACTIVIDADES`
- `{duracion_meses}` — entero de `Keys.DURACION_MESES` (default 24)

## 5. System Prompt

El V1 config (`_fase7_11.py`) contiene `FASE8_GANTT_PROMPT` con reglas adicionales:

- Duracion en MESES (no semanas). Respetar limite de convocatoria EU.
- Actividades deben coincidir con logframe y matriz de actividades.
- Codigo jerarquico (ej: "1.1"), resultado asociado, mes_inicio, mes_fin, cronograma (lista de meses activos).
- Actividades del mismo resultado pueden solaparse respetando secuencia logica.
- Incluir actividades transversales: gestion de proyecto, monitoreo y evaluacion, visibilidad UE.
- Costos coherentes con presupuesto total.
- Meses 1-3: preparacion/linea base. Ultimos 2-3 meses: evaluacion final y cierre.

## 6. Logica de Validacion

En `on_complete()`:

1. **gantt_filas requeridas**: Si `gantt_data.get("gantt_filas")` esta vacio, lanza `ValueError("Se requieren las filas del cronograma Gantt con actividades.")`.
2. **Guardado**: `bus.set(Keys.F8_GANTT, gantt_data)`, versionado y marca completo.

## 7. Reglas de Negocio

- Las actividades se agrupan por resultado (`resultado_id` o `grupo`).
- Cada fila del Gantt tiene `mes_inicio` y `mes_fin` (enteros de 1 a N).
- El grid binario muestra 1 en los meses donde la actividad esta activa, 0 donde no.
- Columnas del grid: `M1`, `M2`, ..., `M{duracion_meses}`.
- La ruta critica es una lista de IDs de actividades criticas.
- Los hitos tienen id, descripcion, mes y tipo (ej: "entrega").
- El bloque es **no opcional** (`optional = False`).
- Las actividades del mismo resultado pueden solaparse pero respetando secuencia logica.
- Primeros 1-3 meses: preparacion y linea base.
- Ultimos 2-3 meses: evaluacion final y cierre.

## 8. Esquema JSON de Respuesta

```json
{
  "gantt_filas": [
    {
      "id": "string (ej: 1.1.1)",
      "tipo": "string (actividad)",
      "resultado_id": "string (ej: R1)",
      "descripcion": "string",
      "responsable": "string",
      "mes_inicio": "integer (1 a N)",
      "mes_fin": "integer (1 a N)",
      "duracion_semanas": "integer",
      "es_critica": "boolean",
      "predecesoras": ["string (IDs)"],
      "costo_eur": "number"
    }
  ],
  "hitos": [
    {
      "id": "string (ej: H1)",
      "descripcion": "string",
      "mes": "integer",
      "tipo": "string (entrega, evaluacion, etc.)"
    }
  ],
  "ruta_critica": ["string (IDs de actividades criticas)"],
  "duracion_total_meses": "integer",
  "resumen": "string"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `grid` (BudgetGrid editable, modo binario)
- **Titulo mostrado**: "Cronograma Gantt -- Vista Mensual"
- **Subtitulo**: "Actividades por mes con ruta critica e hitos de seguimiento"
- **Widget BudgetGrid**:
  - Filas agrupadas por resultado (row_groups).
  - Columnas: `M1`, `M2`, ..., `M{duracion}`.
  - Valores binarios: 1 (activo) o 0 (inactivo).
  - Celdas editables por el usuario.
  - Se reconstruye al recibir respuesta de IA.
- **Hitos clave**: Textbox para JSON de hitos (id, descripcion, mes, tipo).
- **Ruta critica**: Textbox para lista de IDs de actividades criticas.
- **Resumen**: Textbox para descripcion breve del cronograma.
- **Pre-llenado**: Se carga desde `Keys.F8_GANTT` o desde draft guardado.
- **Boton IA**: Genera cronograma completo basado en logframe, presupuesto y actividades.

## 10. Dependencias de Servicios

- **AIService**: Para generar el cronograma Gantt via LLM.
- **RAGService**: Consulta `pcm_knowledge` para contexto de planificacion UE.
- **BudgetGrid** (`formulador.ui.widgets.budget_grid`): Widget de grilla editable (usado en modo binario).

Archivos fuente:
- Bloque: `src/formulador/blocks/formulador/block_f8_gantt.py`
- Prompt V2: `src/formulador/prompts/fase7_11.py` (`PROMPT_GANTT`)
- Prompt V1: `src/formulador/config/prompts/_fase7_11.py` (`FASE8_GANTT_PROMPT`)
- Schema key: `Keys.F8_GANTT` = `"datos.f8.gantt"`
