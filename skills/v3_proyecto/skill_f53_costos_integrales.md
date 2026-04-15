---
name: skill-f53-costos-integrales
description: >
  Subfase F5.3 - Presupuesto Integral del Proyecto. Consolida F4.6 + costos transversales
  (coordinacion, administracion, M&E) + costes indirectos + contingencia. Categorias
  presupuestales UE obligatorias. Total F5.3 >= Total F4.6.
interaction_type: autonomous
---

# Skill F5.3 — Costos Integrales (Presupuesto Integral)

## 1. Proposito

Consolidar el presupuesto integral del proyecto integrando costos por actividad segun
las categorias presupuestales oficiales de la Union Europea. Este bloque toma como
base los costos unitarios de F4.6 y las actividades de F5.2, y agrega costos
transversales (coordinacion general, administracion, monitoreo y evaluacion),
costes indirectos (max 7% del total directo) y contingencia.

**COHERENCIA OBLIGATORIA**: El total del presupuesto integral F5.3 SIEMPRE debe ser
MAYOR O IGUAL que el total de F4.6, ya que F5.3 incluye costos transversales
adicionales. Contingencia = 5% solo de costos transversales (NO de acciones directas
que ya tienen su propia contingencia del 10% desde F4.6).

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `dict` | Actividades programadas con cronograma y costes (F5.2) |
| `Keys.F4_COSTOS_UNITARIOS` (`datos.f4.costos_unitarios`) | `dict` | Costos unitarios por accion (F4.6) |

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_COSTOS_UNITARIOS` (`datos.f5.costos_unitarios`) | `dict` | Presupuesto desglosado: por actividad, por categoria, por resultado, notas presupuestales |
| `Keys.F5_PRESUPUESTO_INTEGRAL` (`datos.f5.presupuesto_integral`) | `dict` | Resumen consolidado: resumen_por_categoria y total_proyecto |

## 3. Fuentes RAG

```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"presupuesto integral proyecto UE categorias RRHH viajes equipamiento {pais}"
```

## 4. Prompt de IA

### Prompt V2 (PROMPT_COSTOS_INTEGRALES — `prompts/fase5.py`)

```
Eres especialista en presupuestacion integral de proyectos con financiamiento UE.
Consolida el presupuesto total del proyecto integrando costos por actividad.

=== DATOS DEL PROYECTO ===
Actividades programadas: {actividades}
Costos unitarios por accion: {costos_unitarios}
Moneda: {moneda}
Duracion: {duracion_meses} meses

=== CATEGORIAS PRESUPUESTALES UE ===
1. Recursos Humanos (personal directo e indirecto)
2. Viajes y Subsistencias
3. Equipamiento y Suministros
4. Servicios Locales y Subcontratos
5. Otros Costos Directos
6. Costos Indirectos (max 7% costos directos)

=== REGLAS ===
1. Asignar cada actividad a su categoria presupuestal
2. Subtotales por resultado y por categoria
3. Respetar limite de costos indirectos UE (7%)
4. Incluir desglose por anio/semestre si duracion > 12 meses
5. Total en EUR y moneda local
```

### Prompt V1 (FASE53_PRESUPUESTO_PROMPT — `config/prompts/_fase5.py`)

Prompt mucho mas extenso con 5 entregables integrados:
1. **Presupuesto** (partidas desglosadas por actividad y categoria)
2. **Gantt** (cronograma con fases: Linea Base, Implementacion, Evaluacion Final)
3. **Flujo de caja** (mensual con acumulado y desglose por categoria)
4. **Contrataciones** (perfiles de personal con salarios y duracion)
5. **Adquisiciones** (items de compra con mes, metodo y proveedor)

Categorias OBLIGATORIAS (nombres exactos): `personal_tecnico`, `personal_administrativo`,
`materiales_insumos`, `equipamiento`, `logistica_transporte`, `mediciones_evaluacion`,
`costes_indirectos`, `contingencia`.

Placeholders del prompt V1:
`{donde}`, `{quien_que}`, `{problema}`, `{og_final}`, `{oes_finales}`,
`{vd_nombre}`, `{vd_definicion}`, `{vis}`, `{resumen_logframe}`,
`{resumen_actividades_f52}`, `{resumen_presupuesto_f46}`, `{resumen_indicadores_f44}`,
`{horizonte_meses}`, `{condiciones_eu}`, `{costos_referencia}`, `{total_f46}`

## 5. System Prompt

```
Eres un agente senior de formulacion de proyectos de cooperacion
internacional (marco UE / PCM), experto en presupuestos integrales,
cronogramas Gantt, flujo de caja, contrataciones y adquisiciones.
Contexto: proyecto de cooperacion internacional en zona rural.
Moneda: EUR. Usa costos de referencia reales del pais de ejecucion.
Responde SOLO con JSON valido, sin texto fuera del JSON.
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae `response["presupuesto_por_actividad"]` — puebla textbox por actividad.
2. Extrae `response["resumen_por_categoria"]` — puebla textbox por categoria.
3. Extrae `response["resumen_por_resultado"]` — puebla textbox por resultado.
4. Extrae `response["notas_presupuestales"]` — puebla textbox de notas.
5. Retorna `{"costos_integrales": result, "presupuesto_integral": {"resumen_por_categoria": ...}}`.

### `on_complete()`
1. Obtiene datos de `final_data` o `self.get_data()`.
2. Extrae `costos_integrales` y `presupuesto_integral`.
3. **Validacion critica**: Si ni `presupuesto_por_actividad` ni `resumen_por_categoria` existen, lanza `ValueError("Se requiere el presupuesto por actividad o el resumen por categoria.")`.
4. Guarda en bus: `bus.set(Keys.F5_COSTOS_UNITARIOS, costos_integrales)` y `bus.set(Keys.F5_PRESUPUESTO_INTEGRAL, presupuesto_integral)`.
5. Guarda version y marca completo.

## 7. Reglas de Negocio

- **6 categorias presupuestales UE**: Recursos Humanos, Viajes/Subsistencias, Equipamiento/Suministros, Servicios/Subcontratos, Otros Costos Directos, Costos Indirectos (max 7%).
- **Categorias V1 (nombres exactos)**: personal_tecnico, personal_administrativo, materiales_insumos, equipamiento, logistica_transporte, mediciones_evaluacion, costes_indirectos, contingencia.
- **COHERENCIA PRESUPUESTARIA (CRITICO)**: Total F5.3 >= Total F4.6. F5.3 es el presupuesto INTEGRAL que incluye TODAS las acciones de F4.6 + costos transversales.
- **Contingencia = 5% de transversales**: SOLO aplica sobre costos transversales (coordinacion, administracion, M&E, indirectos). NO sobre acciones directas (R1, R2...) porque esas ya tienen contingencia del 10% desde F4.6.
- **Costos indirectos**: Maximo 7% del total de costos directos (regla UE).
- **Precios reales del pais**: Los precios unitarios DEBEN basarse en los costos de referencia REALES del pais de ejecucion. Ajuste +-20% segun contexto.
- **Mediciones LB y MF**: Linea Base en M1-M2 para cada OE. Mediciones Finales en M22-M24 para cada OE.
- **Aritmetica exacta**: subtotal = cantidad x costo_unitario (sin redondear). total_proyecto = SUM(partidas). Resumen por resultado y por categoria deben sumar igual al total.
- **Flujo de caja cuadra**: SUM(mensual.egreso) = total_proyecto.
- **Minimo 15 partidas, 5 contrataciones, 8 adquisiciones** (V1).
- **NO agrupar partidas**: Cada actividad tiene sus propias partidas desagregadas.
- Bloque no opcional (`optional = False`).

## 8. Esquema JSON de Respuesta

### Esquema V2 (PROMPT_COSTOS_INTEGRALES)

```json
{
  "presupuesto_por_actividad": [
    {
      "actividad_id": "1.1.1",
      "descripcion": "...",
      "categoria": "Recursos Humanos",
      "partidas": [
        {
          "descripcion": "...",
          "cantidad": 1,
          "unidad": "...",
          "precio_unitario": 0.0,
          "subtotal": 0.0
        }
      ],
      "total_actividad": 0.0
    }
  ],
  "resumen_por_categoria": {
    "recursos_humanos": 0.0,
    "viajes_subsistencias": 0.0,
    "equipamiento_suministros": 0.0,
    "servicios_subcontratos": 0.0,
    "otros_directos": 0.0,
    "total_directos": 0.0,
    "costos_indirectos_7pct": 0.0,
    "total_proyecto": 0.0
  },
  "resumen_por_resultado": [
    {"resultado_id": "R1", "total": 0.0, "porcentaje": 0.0}
  ],
  "moneda": "USD",
  "notas_presupuestales": ["nota 1", "nota 2"]
}
```

### Esquema V1 (FASE53_PRESUPUESTO_PROMPT — 5 entregables)

```json
{
  "version": "1.0",
  "horizonte_meses": 24,
  "moneda": "EUR",
  "tipo_cambio_eur_bob": 7.85,
  "inflacion_anual_pct": 0.04,
  "presupuesto": {
    "total_proyecto_eur": 0,
    "resumen_por_resultado": [{"resultado_id": "R1", "descripcion": "...", "subtotal_eur": 0}],
    "resumen_por_categoria": {"personal_tecnico": 0, "personal_administrativo": 0, "materiales_insumos": 0, "equipamiento": 0, "logistica_transporte": 0, "mediciones_evaluacion": 0, "costes_indirectos": 0, "contingencia": 0},
    "partidas": [
      {"partida_id": "P001", "resultado_id": "R1", "actividad_codigo": "1.1", "descripcion": "...", "categoria": "personal_tecnico", "unidad": "mes-persona", "cantidad": 12, "costo_unitario_eur": 1200, "subtotal_eur": 14400, "mes_inicio": 1, "mes_fin": 12, "notas": "..."}
    ]
  },
  "gantt": {
    "duracion_total_meses": 24,
    "fases_proyecto": [{"fase": "Linea Base", "mes_inicio": 1, "mes_fin": 2}],
    "actividades": [{"codigo": "0.1", "descripcion": "Medicion LB OE1", "resultado_id": "PRE", "tipo": "medicion_lb", "mes_inicio": 1, "mes_fin": 2, "dependencias": [], "responsable": "Equipo evaluacion"}]
  },
  "flujo_caja": {
    "mensual": [{"mes": 1, "egreso_eur": 12000, "acumulado_eur": 12000}],
    "total_eur": 0,
    "desglose_mensual_por_categoria": [{"mes": 1, "personal_tecnico": 5000, "materiales_insumos": 3000}]
  },
  "contrataciones": [{"cargo": "Coordinador/a", "tipo_contrato": "tiempo_completo", "perfil_requerido": "...", "salario_mensual_eur": 2500, "mes_inicio": 1, "mes_fin": 24, "meses_total": 24, "coste_total_eur": 60000, "actividades_asociadas": ["todas"], "ubicacion": "..."}],
  "adquisiciones": [{"item": "Tuberia riego", "categoria": "equipamiento", "unidad": "metro", "cantidad": 5000, "costo_unitario_eur": 1.20, "subtotal_eur": 6000, "mes_adquisicion": 3, "proveedor_sugerido": "...", "actividad_asociada": "1.2", "metodo_adquisicion": "compra directa", "notas": "..."}]
}
```

## 9. Interaccion con Usuario

**Tipo de UI**: `form` (formulario con textboxes editables)

Cabecera informativa: "Categorias UE: RRHH | Viajes | Equipamiento | Servicios | Otros directos | Indirectos (max 7%)"

| Seccion | Label | Tipo | Altura |
|---|---|---|---|
| Por actividad | "Presupuesto por Actividad (categorias UE)" | textbox JSON | 220px |
| Por categoria | "Resumen por Categoria Presupuestal" | textbox JSON | 120px |
| Por resultado | "Resumen por Resultado" | textbox JSON | 80px |
| Notas | "Notas presupuestales" | textbox JSON/texto | 60px |

- **Pre-llenado**: Se carga desde `bus.get(Keys.F5_COSTOS_UNITARIOS)` y `bus.get(Keys.F5_PRESUPUESTO_INTEGRAL)`, o desde draft guardado.
- **Generacion IA**: Boton genera via `build_ai_prompt()` usando actividades F5.2 y costos unitarios F4.6.
- **Edicion manual**: El usuario puede modificar el JSON en cada textbox.

## 10. Dependencias de Servicios

- `formulador.services.ai_service.AIService` — Generacion IA via orchestrator
- `formulador.services.rag_service.RAGService` — Contexto RAG desde `pcm_knowledge`
- `formulador.core.block_base.BlockBase` — Clase padre
- `formulador.core.schema.Keys` — Constantes de clave del DataBus
- `formulador.prompts.fase5.PROMPT_COSTOS_INTEGRALES` — Prompt V2
- `formulador.config.prompts._fase5.FASE53_PRESUPUESTO_PROMPT` — Prompt V1 (mas completo, con 5 entregables)
- `formulador.services.fase53_presupuesto_service` — Servicio de logica de negocio presupuestal
