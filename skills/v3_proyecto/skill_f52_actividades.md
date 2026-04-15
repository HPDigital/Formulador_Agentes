---
name: skill-f52-actividades
description: >
  Subfase F5.2 - Actividades y Cronograma (Activity Schedule UE). Genera la Matriz de
  Actividades oficial complementaria al Logframe, con numeracion jerarquica R.P.A,
  cronograma mensual, recursos, costes, responsables y ruta critica.
interaction_type: autonomous
---

# Skill F5.2 — Actividades y Cronograma

## 1. Proposito

Generar la Matriz de Actividades (Activity Schedule) oficial de la Union Europea,
complementaria al Logframe (F5.1). Cada Resultado del Logframe se desglosa en
actividades numeradas jerarquicamente (Resultado.Producto.Actividad), con cronograma
mensual, medios/recursos, costes estimados, responsable, precondiciones e indicador
de verificacion.

**REGLA CRITICA**: Se deben incluir el 100% de las acciones seleccionadas en F4.3.
PROHIBIDO fusionar, consolidar o resumir actividades. Si hay 15 acciones en F4.3,
deben aparecer 15+ actividades en esta matriz.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Logframe completo de F5.1 con niveles y actividades |
| `Keys.F4_INDICADORES` (`datos.f4.indicadores`) | `dict` | Indicadores de ejecucion por accion (F4.4) |

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `dict` | Estructura con actividades_por_resultado, hitos y ruta_critica |

## 3. Fuentes RAG

```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"cronograma actividades planificacion operativa proyecto {og_final} ruta critica"
```

## 4. Prompt de IA

### Prompt V2 (PROMPT_ACTIVIDADES — `prompts/fase5.py`)

```
Eres experto en planificacion operativa de proyectos de desarrollo.
Genera el cronograma de actividades numeradas por resultado del marco logico.

=== DATOS DEL PROYECTO ===
Marco Logico: {logframe}
Indicadores: {indicadores}
Duracion total: {duracion_meses} meses

=== REGLAS ===
1. Numeracion jerarquica: Resultado.Producto.Actividad (ej: 1.1.1)
2. Cada actividad con responsable, duracion en semanas, mes de inicio y fin
3. Identificar actividades criticas (ruta critica)
4. Incluir hitos de seguimiento y evaluacion
5. Actividades deben ser concretas y ejecutables
```

### Prompt V1 (FASE52_ACTIVIDADES_PROMPT — `config/prompts/_fase5.py`)

Prompt mucho mas extenso que incluye:
- Contexto completo del proyecto: donde, quien_que, problema, problema_ampliado, OG, OEs, VD, VIs
- Logframe completo generado (F5.1)
- Todas las acciones seleccionadas por VI (F4.3)
- Indicadores de ejecucion por accion (F4.4)
- Sustento tecnico por accion (F4.5)
- Presupuesto detallado por acciones (F4.6)
- Condiciones EU y costos de referencia del pais
- Formato oficial de la Matriz de Actividades EU con 9 columnas obligatorias por actividad
- 12 reglas estrictas incluyendo: incluir TOTALIDAD de actividades, costes coherentes con F4.6,
  PROHIBIDO resumir/agrupar/fusionar actividades, minimo 3 actividades por resultado

Placeholders del prompt V1:
`{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{og_final}`,
`{oes_finales}`, `{vd_nombre}`, `{vd_definicion}`, `{vis}`, `{resumen_logframe}`,
`{selecciones_vi}`, `{resumen_indicadores}`, `{resumen_sustento}`,
`{resumen_presupuesto}`, `{condiciones_eu}`, `{costos_referencia}`, `{duracion_meses}`

## 5. System Prompt

```
Eres un formulador senior de proyectos de cooperacion internacional,
especializado en metodologia PCM (Project Cycle Management) de la Union
Europea. Tu tarea es construir la Matriz de Actividades (Activity Schedule)
oficial, complementaria al Logframe, siguiendo los estandares de EuropeAid.
Responde SOLO con JSON valido. Incluye actividades, sub-actividades,
recursos, costes, cronograma y responsables.
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae `response["actividades_por_resultado"]` — puebla textbox de actividades.
2. Extrae `response["hitos"]` — puebla textbox de hitos.
3. Extrae `response["ruta_critica"]` — puebla textbox de ruta critica.
4. Retorna `{"actividades_data": result}`.

### `on_complete()`
1. Obtiene datos de `final_data` o `self.get_data()`.
2. Extrae `actividades_data`.
3. **Validacion critica**: Si `actividades_data["actividades_por_resultado"]` esta vacio, lanza `ValueError("Se requieren las actividades por resultado del Marco Logico.")`.
4. Guarda en bus: `bus.set(Keys.F5_ACTIVIDADES, actividades_data)`.
5. Guarda version y marca completo.

## 7. Reglas de Negocio

- **Numeracion jerarquica**: Resultado.Producto.Actividad (ej: 1.1, 1.2, 2.1, 2.2). Sub-actividades opcionales (1.1.1, 1.1.2).
- **100% acciones incluidas (CRITICO)**: Cada accion de F4.3, cada accion con indicadores en F4.4, cada accion con sustento en F4.5, cada accion presupuestada en F4.6 DEBE aparecer. NO omitir ninguna.
- **PROHIBIDO fusionar/consolidar**: Si hay 15 acciones en F4.3, deben aparecer 15+ actividades. No resumir ni agrupar.
- **Minimo 3 actividades por resultado**, maximo 10.
- **9 columnas obligatorias por actividad**: codigo, descripcion, medios_recursos, costes_estimados, cronograma, duracion_meses, responsable, precondiciones, indicador_verificacion.
- **Costes en EUR**: Coherentes con presupuesto de F4.6. Usar costos de referencia reales del pais.
- **Indicadores coherentes con F4.4**: Si F4.4 tiene indicadores para una accion, usarlos.
- **Responsable obligatorio**: Cada actividad debe tener responsable asignado.
- **Cronograma**: Cubre duracion total del proyecto. Primeros 1-3 meses para preparacion/linea base, ultimos 2-3 meses para evaluacion final.
- **Ruta critica**: Identificar actividades criticas con campo `es_critica`.
- **Hitos de seguimiento**: Linea base completada, evaluacion intermedia, evaluacion final.
- **Totales cuadran**: total_proyecto = suma de coste_total_resultado.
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

### Esquema V2 (PROMPT_ACTIVIDADES)

```json
{
  "actividades_por_resultado": [
    {
      "resultado_id": "R1",
      "resultado_descripcion": "...",
      "productos": [
        {
          "producto_id": "P1.1",
          "producto_descripcion": "...",
          "actividades": [
            {
              "id": "1.1.1",
              "descripcion": "...",
              "responsable": "...",
              "duracion_semanas": 0,
              "mes_inicio": 1,
              "mes_fin": 2,
              "es_critica": false,
              "predecesoras": []
            }
          ]
        }
      ]
    }
  ],
  "hitos": [
    {"id": "H1", "descripcion": "...", "mes": 0, "tipo": "seguimiento"}
  ],
  "ruta_critica": ["1.1.1", "1.2.1"]
}
```

### Esquema V1 (FASE52_ACTIVIDADES_PROMPT — formato oficial EU Activity Schedule)

```json
{
  "resultados": [
    {
      "resultado_id": "R1",
      "resultado_descripcion": "Descripcion del Resultado 1 (del Logframe)",
      "coste_total_resultado": 50000,
      "actividades": [
        {
          "codigo": "1.1",
          "descripcion": "Primera actividad del Resultado 1",
          "medios_recursos": "2 tecnicos de campo, vehiculo 4x4, GPS, material cartografico",
          "costes_estimados": 15000,
          "cronograma": [1, 2, 3],
          "duracion_meses": 3,
          "responsable": "Equipo tecnico del proyecto",
          "precondiciones": "Personal contratado y formado; permisos municipales obtenidos",
          "indicador_verificacion": "Informe de diagnostico aprobado antes del mes 3",
          "sub_actividades": [
            {
              "codigo": "1.1.1",
              "descripcion": "Recopilacion de datos de linea base",
              "costes_estimados": 5000,
              "cronograma": [1, 2],
              "responsable": "Tecnico de M&E"
            }
          ]
        }
      ]
    }
  ],
  "resumen_cronograma": {
    "duracion_total_meses": 24,
    "fecha_inicio_estimada": "Mes 1",
    "fecha_fin_estimada": "Mes 24",
    "hitos_clave": [
      {"mes": 3, "hito": "Linea base completada"},
      {"mes": 12, "hito": "Evaluacion intermedia"},
      {"mes": 24, "hito": "Evaluacion final"}
    ]
  },
  "resumen_costes": {
    "total_proyecto_eur": 0,
    "por_resultado": [
      {"resultado": "R1", "total_eur": 0}
    ]
  },
  "notas_metodologicas": "Breve nota sobre la metodologia de planificacion utilizada."
}
```

## 9. Interaccion con Usuario

**Tipo de UI**: `form` (formulario con textboxes editables)

El usuario visualiza y puede editar 3 secciones:

| Seccion | Label | Tipo | Altura |
|---|---|---|---|
| Actividades | "Actividades por Resultado (numeracion jerarquica R.P.A)" | textbox JSON | 280px |
| Hitos | "Hitos de seguimiento y evaluacion" | textbox JSON | 100px |
| Ruta critica | "Ruta critica (IDs de actividades criticas)" | textbox JSON | 50px |

- **Pre-llenado**: Se carga desde `bus.get(Keys.F5_ACTIVIDADES)` o desde draft guardado.
- **Generacion IA**: Boton genera via `build_ai_prompt()` usando logframe e indicadores como contexto.
- **Edicion manual**: El usuario puede modificar el JSON en cada textbox.

## 10. Dependencias de Servicios

- `formulador.services.ai_service.AIService` — Generacion IA via orchestrator
- `formulador.services.rag_service.RAGService` — Contexto RAG desde `pcm_knowledge`
- `formulador.core.block_base.BlockBase` — Clase padre
- `formulador.core.schema.Keys` — Constantes de clave del DataBus
- `formulador.prompts.fase5.PROMPT_ACTIVIDADES` — Prompt V2
- `formulador.config.prompts._fase5.FASE52_ACTIVIDADES_PROMPT` — Prompt V1 (mas completo)
