---
name: skill-f46-costos
description: >
  Genera costos unitarios detallados, cronograma Gantt y flujo de caja mensual
  por cada accion. Costos referencia Bolivia reales, BOB->EUR (7.85), bottom-up,
  contingencia 10%. Prompt: FASE46_PRESUPUESTO_PROMPT. max_tokens=16000.
interaction_type: confirmation_required
---

# Skill F4.6 — Costos Unitarios

## 1. Proposito
Generar el presupuesto estimado completo para cada accion del proyecto: desglose de costos unitarios por categoria (RRHH, materiales, logistica), cronograma Gantt con fases (LB 10%, IMP 80%, MF 10%), flujo de caja mensual, y resumen presupuestal consolidado. Usa costos de referencia reales de Bolivia con conversion BOB a EUR (tasa 7.85). Costeo bottom-up obligatorio. Contingencia 10% incluida.

Block ID: `f4.costos_unitarios`
Block class: `BlockF4Costos` en `blocks/formulador/block_f4_costos.py`
Service: `fase46_presupuesto_service.py` (generacion determinista + LLM con `call_and_parse`, max_tokens=16000)
Service auxiliar: `costos_bolivia_service.py` (tabla de costos referencia y tipo de cambio)
Tipo de bloque: UI type `form`

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.F4_SUSTENTO` (`"datos.f4.sustento"`) | `dict` | Sustento tecnico de F4.5 |
| `Keys.VARIABLES_INDEPENDIENTES` (`"datos.f2.variables_independientes"`) | `list[dict]` | Variables independientes |

Inputs adicionales usados por el service (`extraer_contexto_f46()`):
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Zona de intervencion |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Colectivo destinatario |
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central |
| `Keys.OG_FINAL` (`"datos.f2.og_final"`) | `str` | Objetivo General |
| `Keys.OES_FINALES` (`"datos.f2.oes_finales"`) | `list[str]` | Objetivos Especificos |
| `Keys.VD_NOMBRE` (`"datos.f2.vd_nombre"`) | `str` | Nombre de la VD |
| `Keys.VD_DEFINICION` (`"datos.f2.vd_definicion"`) | `str` | Definicion de la VD |
| `Keys.F4_SELECCIONES_VI` (`"datos.f4.selecciones_vi"`) | `dict` | Acciones seleccionadas por VI |
| `Keys.F4_INDICADORES` (`"datos.f4.indicadores"`) | `dict` | Indicadores de F4.4 |
| `Keys.DURACION_MESES` (`"proyecto.duracion_meses"`) | `int` | Horizonte del proyecto en meses |
| `Keys.MONEDA` (`"proyecto.moneda"`) | `str` | Moneda del proyecto (default: USD) |
| `Keys.F4_PAIS_REFERENCIA` (`"datos.f4.pais_referencia"`) | `str` | Pais de ejecucion |
| `Keys.PAIS` (`"proyecto.pais"`) | `str` | Pais del proyecto (fallback) |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.F4_COSTOS_UNITARIOS` (`"datos.f4.costos_unitarios"`) | `dict` | Diccionario con `costos_por_accion` (lista de presupuestos por VI) y `resumen_presupuestal` |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"costos unitarios presupuesto proyecto social {pais} tarifas referenciales"
```

## 4. Prompt de IA

Prompt completo (fuente: `config/prompts/_fase4.py` — `FASE46_PRESUPUESTO_PROMPT`):

```
Eres un agente senior de formulacion de proyectos UE (Marco Logico), experto en
presupuestos, cronogramas Gantt y flujo de caja para proyectos de cooperacion internacional.

CONTEXTO DEL PROYECTO:
- Zona de intervencion: {donde}
- Colectivo destinatario / poblacion: {quien_que}
- Problema central: {problema}
- Objetivo General: {og_final}
- Objetivos Especificos:
{oes_finales}
- Variable Dependiente: {vd_nombre} ({vd_definicion})
- Horizonte del proyecto: {horizonte_meses} meses

IMPORTANTE SOBRE ESCALA:
Los presupuestos deben calcularse para la TOTALIDAD del area geografica y
TOTALIDAD de la poblacion/colectivo. No presupuestar para muestra ni piloto.

ACCIONES SELECCIONADAS CON INDICADORES (F4.4) Y SUSTENTOS TECNICOS (F4.5):
{acciones_detalle}

{condiciones_eu}
{costos_referencia}

NUMERO TOTAL DE ACCIONES A PRESUPUESTAR: {num_acciones}

REGLAS:
1. Moneda: EUR. Convertir desde BOB usando tipo de cambio de tabla de costos.
2. Horizonte: {horizonte_meses} meses.
3. Contingencia: 10% incluida.
4. Fases por defecto: LB 10%, IMP 80%, MF 10%.
5. USAR OBLIGATORIAMENTE la tabla de COSTOS DE REFERENCIA REALES como ancla. Ajustar +/-20%.
6. Cada accion minimo 3 partidas de gasto.
7. Flujo de caja mensual de cada accion = presupuesto total de esa accion.
8. Cronogramas no exceder mes {horizonte_meses}.
9. Partidas deben cubrir recursos para medir/verificar indicadores (F4.4).
10. Usar actividades detalladas de F4.5 como base para partidas.
11. COSTEO BOTTOM-UP OBLIGATORIO: total = suma de partidas. NO apuntar a techo.
12. PROHIBIDO INFLAR COSTOS: cantidades REALISTAS para la escala del proyecto.
```

Placeholders resueltos por el service:
- `{donde}`, `{quien_que}`, `{problema}`, `{og_final}`, `{oes_finales}`
- `{vd_nombre}`, `{vd_definicion}`
- `{horizonte_meses}` <- duracion del proyecto en meses
- `{acciones_detalle}` <- acciones con indicadores F4.4 y sustentos F4.5
- `{condiciones_eu}` <- condiciones EU formateadas
- `{costos_referencia}` <- tabla de costos reales de Bolivia (del `costos_bolivia_service`)
- `{num_acciones}` <- numero total de acciones a presupuestar

Prompt V2 simplificado (`prompts/fase4.py` — `PROMPT_COSTOS_ACCIONES`) usa:
- `{vis}`, `{sustento}`, `{pais}`, `{moneda}`, `{duracion_meses}`

## 5. System Prompt

System prompt especifico para F4.6:

```
Eres un agente senior de formulacion de proyectos de cooperacion internacional
(marco UE / PCM), experto en presupuestos, cronogramas Gantt y flujo de caja.
Responde SOLO con JSON valido, sin texto fuera del JSON. Incluye soluciones,
actividades de implementacion, costos y todo lo necesario para un presupuesto completo.
```

## 6. Logica de Validacion

### Costos de referencia Bolivia
El service `costos_bolivia_service.py` proporciona:
- Tabla de costos reales del mercado boliviano por categoria.
- Tipo de cambio BOB -> EUR: `7.85` (2026-Q1).
- Funcion `obtener_tipo_cambio(pais)` retorna `{"moneda": "BOB", "tasa": 7.85, "fecha": "2026-Q1"}`.
- Conversion: todos los precios se ingresan en BOB y se convierten a EUR por el caller.

### Modos de generacion
1. **LLM** (`call_and_parse`, max_tokens=16000): Genera JSON completo con presupuesto, cronograma y flujo de caja.
2. **Deterministico** (plantilla sin API): Genera estructura minima con estimaciones basicas.

### `on_ai_response(response, bus)` (V2 bloque)
1. Extrae `costos_por_accion` (lista) y actualiza textboxes individuales por VI.
2. Extrae `resumen_presupuestal` y actualiza textbox de resumen.
3. Retorna `{"costos_data": result}`.

### `on_complete(bus, final_data)`
1. Obtiene `final_data` o llama a `self.get_data()`.
2. Extrae `costos_data`.
3. **Validacion critica**: Si `costos_por_accion` esta vacio, lanza `ValueError("Se requiere el desglose de costos para al menos una accion.")`.
4. Guarda en bus: `bus.set(Keys.F4_COSTOS_UNITARIOS, costos_data)`.
5. Guarda version y marca completo.

## 7. Reglas de Negocio
- El array `acciones` debe tener EXACTAMENTE `{num_acciones}` elementos (1 por accion).
- Moneda final: EUR (euros). Precios base en BOB convertidos a tasa 7.85.
- Contingencia: 10% incluida en cada accion.
- Fases por defecto: Linea Base 10%, Implementacion 80%, Monitoreo Final 10%.
- Usar tabla de costos de referencia reales de Bolivia como ancla (+/-20% ajuste).
- Items no en la tabla: estimar por analogia y marcar `"es_estimado": true`.
- Cada accion: minimo 3 partidas de gasto.
- Categorias de partida: materiales, mano_obra_adm, logistica.
- Costeo bottom-up: total = suma de partidas individuales (cantidad x costo_unitario).
- PROHIBIDO inflar costos: cantidades realistas para la escala real del proyecto.
- Si condiciones EU mencionan maximo financiable, es techo NO target.
- Flujo de caja mensual debe sumar exactamente el presupuesto total de la accion.
- Cronogramas no deben exceder el horizonte del proyecto.
- Partidas deben cubrir recursos para medir y verificar indicadores (F4.4): instrumentos, materiales M&E, personal.
- Usar actividades de F4.5 como base para definir partidas.
- Horizonte fallback: 24 meses si no hay datos EU cargados.
- El service genera Excel .xlsx consolidado con 5 hojas.

## 8. Esquema JSON de Respuesta

Formato V1 config (prompt detallado):
```json
{
  "version": "1.0",
  "horizonte_meses": 24,
  "supuestos_globales": {
    "moneda": "EUR",
    "contingencia_pct": 0.10,
    "regla_prorrateo_imp": "uniforme",
    "regla_asignacion_lb": "primer_mes",
    "regla_asignacion_mf": "primer_mes",
    "fases_pct_default": {"LB": 0.10, "IMP": 0.80, "MF": 0.10}
  },
  "acciones": [
    {
      "action_id": "ACT_VI01_A01",
      "output_id": "OUTPUT_1",
      "oe_id": "OE_1",
      "accion_nombre": "...",
      "cronograma": {
        "mes_inicio": 1,
        "dur_lb": 1,
        "dur_imp": 6,
        "dur_mf": 1,
        "mes_fin": 8
      },
      "presupuesto": {
        "total": 15000,
        "desglose_categoria": {
          "materiales": 7500,
          "mano_obra_adm": 4500,
          "logistica": 3000
        },
        "porcentajes_categoria": {
          "materiales": 0.50,
          "mano_obra_adm": 0.30,
          "logistica": 0.20
        },
        "contingencia_incluida": true,
        "metodo_estimacion": "analogo",
        "notas": "..."
      },
      "partidas": [
        {
          "categoria": "Materiales",
          "partida": "Semillas certificadas",
          "unidad": "kg",
          "cantidad": 500,
          "costo_unitario": 5.0,
          "subtotal": 2500,
          "mes_ejecucion": 2,
          "comentarios": "Ref: [item de referencia usado]"
        }
      ],
      "flujo_caja": {
        "mensual": [{"mes": 1, "egreso": 1500}, {"mes": 2, "egreso": 2000}],
        "total": 15000
      },
      "calidad_datos": {
        "es_estimado": true,
        "campos_inferidos": ["costo_unitario", "cantidad"],
        "nivel_confianza": "medio"
      }
    }
  ],
  "totales": {
    "total_proyecto": 0,
    "total_por_output": {},
    "total_por_categoria": {"materiales": 0, "mano_obra_adm": 0, "logistica": 0}
  }
}
```

Formato V2 bloque (simplificado):
```json
{
  "costos_por_accion": [
    {
      "vi_nombre": "nombre de la VI",
      "vi_id": "VI1",
      "partidas": [
        {
          "categoria": "RRHH",
          "descripcion": "...",
          "cantidad": 1,
          "unidad": "mes/persona",
          "precio_unitario": 0.0,
          "subtotal": 0.0
        }
      ],
      "subtotal_accion": 0.0,
      "overhead_10pct": 0.0,
      "total_accion": 0.0
    }
  ],
  "resumen_presupuestal": {
    "subtotal_acciones": 0.0,
    "overhead_total": 0.0,
    "imprevistos_5pct": 0.0,
    "total_proyecto": 0.0,
    "moneda": "EUR"
  }
}
```

## 9. Interaccion con Usuario
**Tipo**: `form`

Componentes UI:
- **Costos por VI**: Un CTkTextbox (altura 140px) por cada Variable Independiente, mostrando las partidas de costos como JSON formateado. Encabezado con nombre y color accent. Etiqueta de categorias: RRHH, equipamiento, materiales, servicios, otros.
- **Resumen presupuestal**: CTkTextbox (altura 100px) con el resumen consolidado (subtotal, overhead, imprevistos, total, moneda).

Flujo de interaccion:
1. Las VIs cargadas del DataBus generan textboxes individuales.
2. El usuario pulsa "Generar con IA" para obtener presupuesto completo.
3. La IA genera partidas detalladas por accion con costos referencia Bolivia.
4. El usuario puede editar montos, cantidades y partidas manualmente.
5. Pulsa "Completar" para validar y guardar.

## 10. Dependencias de Servicios
- **AIService**: Llamada `call_and_parse` (JSON) con `max_tokens=16000` via service V1; o llamada JSON via Orchestrator en V2.
- **RAGService**: Consulta `pcm_knowledge` para contexto de presupuestos PCM.
- **fase46_presupuesto_service.py**: Service V1 con system prompt dedicado (`_SYSTEM_PROMPT_F46`), extraccion de contexto (`extraer_contexto_f46()`), fallback deterministico, y generacion de Excel .xlsx.
- **costos_bolivia_service.py**: Tabla de costos referencia reales de Bolivia, tipo de cambio BOB->EUR (7.85), funciones `obtener_tipo_cambio()` y formateadores de costos para prompt.
- **DataBus**: Lectura de 2 keys requeridas + multiples opcionales + escritura de `F4_COSTOS_UNITARIOS`.
