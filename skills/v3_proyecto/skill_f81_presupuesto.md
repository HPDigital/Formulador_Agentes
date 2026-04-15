---
name: skill-f81-presupuesto
description: >
  Subfase F8.1 - Presupuesto Oficial UE formato A.3. Genera el presupuesto
  consolidado por categorias UE (RRHH, Viajes, Equipamiento, Servicios, Otros,
  Indirectos max 7%) con desglose por actividad, resultado y anio.
interaction_type: autonomous
---

# Skill F8.1 — Presupuesto Oficial A.3

## 1. Proposito

Generar el presupuesto oficial del proyecto en formato A.3 de la Union Europea, desglosado
por las 6 categorias presupuestales UE. El bloque consolida los datos del marco logico,
el presupuesto integral de F5 y las actividades para producir lineas de presupuesto con
descripcion, unidad, cantidad, precio unitario y total. Incluye calculo automatico de
costos indirectos (maximo 7% del total de costos directos) y desglose anual si la duracion
supera 12 meses. El resultado se presenta en un widget BudgetGrid editable.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Marco logico consolidado de la Fase 5 |
| `Keys.F5_PRESUPUESTO_INTEGRAL` (`datos.f5.presupuesto_integral`) | `dict` | Presupuesto integral estimado en F5 |
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `dict` | Actividades detalladas del logframe F5 |

Tambien lee del bus (sin ser dependencias formales):
- `Keys.DURACION_MESES` — para calcular numero de anios y columnas del grid (default: 24).
- `Keys.MONEDA` — moneda del presupuesto (default: "EUR").
- `Keys.PAIS` — para la consulta RAG.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F8_PRESUPUESTO` (`datos.f8.presupuesto`) | `dict` | Presupuesto A.3 completo con lineas, resumen por categorias y notas |

Estructura del dict guardado:
```json
{
  "lineas_presupuesto": [...],
  "resumen_categorias": {"RRHH": 0.0, "Viajes": 0.0, ...},
  "notas": [...]
}
```

## 3. Fuentes RAG

- `rag_sources = ["pcm_knowledge"]`
- Query RAG: `"presupuesto proyecto UE formato A3 categorias costos indirectos {pais}"`

## 4. Prompt de IA

Constante: `PROMPT_PRESUPUESTO_A3` de `formulador.prompts.fase7_11`.

```
Eres especialista en presupuesto de proyectos financiados por la UE.
Genera el PRESUPUESTO OFICIAL formato A.3 con desglose por categorias UE.

=== DATOS DEL PROYECTO ===
Marco Logico: {logframe}
Presupuesto Integral F5: {presupuesto_integral}
Actividades: {actividades}
Duracion: {duracion_meses} meses
Moneda: {moneda}

=== CATEGORIAS PRESUPUESTALES UE (A.3) ===
1. Recursos Humanos (personal directo e indirecto)
2. Viajes y Subsistencias
3. Equipamiento y Suministros
4. Servicios Locales y Subcontratos
5. Otros Costos Directos
6. Costos Indirectos (max 7% de costos directos)

=== REGLAS ===
1. Cada linea: descripcion, unidad, cantidad, precio unitario, total
2. Subtotales por categoria y por resultado
3. Costos indirectos no superar 7% del total directo
4. Incluir desglose anual si duracion > 12 meses
5. Total en EUR con tipo de cambio si aplica

Devuelve SOLO JSON:
{{
  "lineas_presupuesto": [
    {{
      "categoria": "Recursos Humanos",
      "resultado_id": "R1",
      "actividad_id": "1.1.1",
      "descripcion": "...",
      "unidad": "mes/persona",
      "cantidad": 1,
      "precio_unitario_eur": 0.0,
      "total_eur": 0.0,
      "financiado_ue": true
    }}
  ],
  "resumen_categorias": {{
    "recursos_humanos": 0.0,
    "viajes_subsistencias": 0.0,
    "equipamiento_suministros": 0.0,
    "servicios_subcontratos": 0.0,
    "otros_directos": 0.0,
    "total_directos": 0.0,
    "costos_indirectos_7pct": 0.0,
    "total_proyecto_eur": 0.0
  }},
  "desglose_anual": [
    {{"anio": 1, "total_eur": 0.0}},
    {{"anio": 2, "total_eur": 0.0}}
  ],
  "notas": ["nota 1"]
}}
```

Placeholders inyectados por `build_ai_prompt()`:
- `{logframe}` — JSON serializado de `Keys.F5_LOGFRAME`
- `{presupuesto_integral}` — JSON serializado de `Keys.F5_PRESUPUESTO_INTEGRAL`
- `{actividades}` — JSON serializado de `Keys.F5_ACTIVIDADES`
- `{duracion_meses}` — entero de `Keys.DURACION_MESES` (default 24)
- `{moneda}` — string de `Keys.MONEDA` (default "EUR")

## 5. System Prompt

El V1 config (`_fase7_11.py`) contiene `FASE8_PRESUPUESTO_PROMPT` con directrices EU detalladas:

- Categorias: Personal, Viajes, Equipamiento, Servicios, Costes indirectos, Otro.
- Directrices oficiales A.3 (15 reglas): desglose por componentes, periodos de notificacion >12 meses, redondeo al centimo, personal a tiempo parcial con porcentaje, dietas por pais, viajes aereos con compensacion CO2, equipo compra vs alquiler, servicios detallados (sin tanto alzado), subcontrataciones, comunicacion y visibilidad en cada etapa, impuestos, contribuciones en especie, costes simplificados, reparto de oficina, voluntarios (max 50% cofinanciacion).
- Costos indirectos max 7%, reserva imprevistos max 5%.
- Al menos 1 linea por output del logframe.

## 6. Logica de Validacion

En `on_complete()`:

1. **lineas_presupuesto requeridas**: Si `pres_data.get("lineas_presupuesto")` esta vacio, lanza `ValueError("Se requieren las lineas de presupuesto del formato A.3.")`.
2. **resumen_categorias requerido**: Si `pres_data.get("resumen_categorias")` esta vacio, lanza `ValueError("Se requiere el resumen por categorias del presupuesto A.3.")`.
3. **Guardado**: `bus.set(Keys.F8_PRESUPUESTO, pres_data)`, versionado y marca completo.

## 7. Reglas de Negocio

- 6 categorias UE fijas: RRHH, Viajes, Equipamiento, Servicios, Otros, Indirectos.
- Costos indirectos no pueden superar el 7% del subtotal de costos directos.
- Desglose anual obligatorio si la duracion del proyecto excede 12 meses.
- Columnas del grid se calculan automaticamente: `Anio 1`, `Anio 2`, ..., `Total` (segun `duracion_meses / 12`).
- Moneda default: EUR.
- Las lineas se agrupan por categoria en el BudgetGrid.
- El bloque es **no opcional** (`optional = False`).
- Notas presupuestales se almacenan como lista o texto libre.

## 8. Esquema JSON de Respuesta

```json
{
  "lineas_presupuesto": [
    {
      "categoria": "string (una de las 6 categorias UE)",
      "resultado_id": "string (ej: R1)",
      "actividad_id": "string (ej: 1.1.1)",
      "descripcion": "string",
      "unidad": "string (ej: mes/persona, unidad, por viaje)",
      "cantidad": "number",
      "precio_unitario_eur": "number",
      "total_eur": "number",
      "financiado_ue": "boolean"
    }
  ],
  "resumen_categorias": {
    "recursos_humanos": "number",
    "viajes_subsistencias": "number",
    "equipamiento_suministros": "number",
    "servicios_subcontratos": "number",
    "otros_directos": "number",
    "total_directos": "number",
    "costos_indirectos_7pct": "number",
    "total_proyecto_eur": "number"
  },
  "desglose_anual": [
    {"anio": "number", "total_eur": "number"}
  ],
  "notas": ["string"]
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `grid` (BudgetGrid editable)
- **Titulo mostrado**: "Presupuesto Oficial -- Formato A.3 UE"
- **Subtitulo**: "Categorias: RRHH | Viajes | Equipamiento | Servicios | Otros | Indirectos (max 7%)"
- **Widget BudgetGrid**:
  - Filas agrupadas por categoria UE (row_groups).
  - Columnas: `Anio 1`, `Anio 2`, ..., `Total`.
  - Celdas editables por el usuario.
  - Se reconstruye automaticamente al recibir respuesta de IA (`_rebuild_grid`).
- **Notas presupuestales**: Textbox adicional debajo del grid para notas libres.
- **Pre-llenado**: Se carga desde `Keys.F8_PRESUPUESTO` o desde draft guardado.
- **Boton IA**: Genera las lineas de presupuesto basado en logframe/actividades/presupuesto integral.

## 10. Dependencias de Servicios

- **AIService**: Para generar lineas de presupuesto via LLM.
- **RAGService**: Consulta `pcm_knowledge` para contexto de presupuestacion UE.
- **BudgetGrid** (`formulador.ui.widgets.budget_grid`): Widget de grilla editable.

Archivos fuente:
- Bloque: `src/formulador/blocks/formulador/block_f8_presupuesto.py`
- Prompt V2: `src/formulador/prompts/fase7_11.py` (`PROMPT_PRESUPUESTO_A3`)
- Prompt V1: `src/formulador/config/prompts/_fase7_11.py` (`FASE8_PRESUPUESTO_PROMPT`)
- Schema key: `Keys.F8_PRESUPUESTO` = `"datos.f8.presupuesto"`
