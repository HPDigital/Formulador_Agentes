---
name: skill-f51-logframe
description: >
  Subfase F5.1 - Marco Logico (Logframe) UE de 4 niveles. Construye la Matriz de Marco
  Logico con niveles Impacto, Resultados, Productos y Actividades segun estandares
  PCM/EuropeAid, con indicadores OVV (QQTT), fuentes de verificacion y supuestos.
interaction_type: autonomous
---

# Skill F5.1 — Marco Logico (Logframe)

## 1. Proposito

Construir la Matriz de Marco Logico (Logframe) completa de 4 niveles jerarquicos
(Impacto, Resultados, Productos, Actividades) siguiendo el formato oficial de la
Comision Europea (PCM / EuropeAid). Cada nivel incluye logica de intervencion,
indicadores OVV con formato QQTT, fuentes de verificacion externas y supuestos
externos. La fila de Actividades cambia de semantica: usa Medios, Costes y
Precondiciones en lugar de indicadores/fuentes/supuestos.

La logica vertical (cadena IF-THEN) debe ser coherente de abajo hacia arriba:
Actividades + Precondiciones -> Resultados; Resultados + Supuestos -> OE;
OE + Supuestos -> OG.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General definitivo del proyecto |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Lista de Objetivos Especificos finales |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Texto de la solucion seleccionada |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables Independientes con id, nombre, definicion |
| `Keys.F4_INDICADORES` (`datos.f4.indicadores`) | `dict` | Indicadores de ejecucion por accion (F4.4) |
| `Keys.F4_COSTOS_UNITARIOS` (`datos.f4.costos_unitarios`) | `dict` | Costos unitarios por accion (F4.6) |
| `canonical.obj_central` | `str` | Objetivo central del arbol de objetivos |
| `canonical.medio_d1`..`canonical.medio_d5` | `str` | Medios directos (fuente de los OEs) |
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados esperados por OE |

**Nota:** La cadena logframe debe ser: OG (OBJ_CENTRAL) → OEs (MEDIO_D) → Resultados (RE_OE) → Actividades. Regla C18 aplica a todos.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Estructura completa del logframe con niveles impacto, resultados, productos, actividades y resumen de coherencia |

## 3. Fuentes RAG

```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"marco logico logframe UE 4 niveles indicadores OVV supuestos {og_final}"
```

## 4. Prompt de IA

### Prompt V2 (PROMPT_LOGFRAME — `prompts/fase5.py`)

```
Eres experto en formulacion de proyectos con estandares UE y Marco Logico (PCM).
Construye la MATRIZ DE MARCO LOGICO de 4 niveles para el proyecto.

=== DATOS DEL PROYECTO ===
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Solucion: {solucion_final}
Variables Independientes (resultados): {vis}
Indicadores: {indicadores}
Costos unitarios: {costos_unitarios}

=== NIVELES DEL MARCO LOGICO UE ===
1. IMPACTO (Objetivo General): cambio de largo plazo en la VD
2. RESULTADOS (Objetivos Especificos): cambios atribuibles al proyecto por VI
3. PRODUCTOS (Outputs): entregables concretos por resultado
4. ACTIVIDADES: acciones necesarias para generar cada producto

=== REGLAS ===
1. Cada nivel tiene: descripcion, indicadores OVV, fuentes verificacion, supuestos/riesgos
2. Logica vertical: actividades -> productos -> resultados -> impacto
3. Logica horizontal: indicador medible, fuente verificable, supuesto realista
4. Indicadores OVV: SMART, con linea base T0, meta y tiempo
5. Supuestos: condiciones externas necesarias (no bajo control del proyecto)
```

### Prompt V1 (FASE5_LOGFRAME_PROMPT — `config/prompts/_fase5.py`)

Este prompt es mas extenso e incluye:
- Datos completos del caso: donde, quien_que, problema, problema_ampliado, arbol del problema
- Todas las intervenciones/acciones seleccionadas por VI (F4.3)
- Indicadores de ejecucion por accion (F4.4)
- Sustento tecnico por accion (F4.5)
- Presupuesto detallado por acciones (F4.6)
- Condiciones EU
- Formato oficial UE de 4 filas x 4 columnas con semantica diferenciada para la fila ACTIVIDADES
  (Medios, Costes, Precondiciones en vez de Indicadores/Fuentes/Supuestos)
- Logica vertical IF-THEN explicita
- 10 reglas criticas incluyendo: TODAS las acciones de F4.3 deben aparecer, costes reales de F4.6,
  PROHIBIDO inventar actividades/indicadores/costes no presentes en los datos

Placeholders del prompt V1:
`{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{causas_directas}`,
`{causas_estructurales}`, `{consecuencias_directas}`, `{consecuencias_sistemicas}`,
`{solucion_final}`, `{og_final}`, `{oes_finales}`, `{vd_nombre}`, `{vd_definicion}`,
`{vis}`, `{resumen_fase3}`, `{selecciones_vi}`, `{resumen_indicadores}`,
`{resumen_sustento}`, `{resumen_presupuesto}`, `{condiciones_eu}`

## 5. System Prompt

```
Eres un formulador senior de proyectos de cooperacion internacional,
especializado en metodologia PCM (Project Cycle Management) de la Union
Europea. Tu tarea es construir matrices de marco logico y de actividades
rigurosas siguiendo los estandares oficiales de EuropeAid. Responde SOLO
con JSON valido. Incluye soluciones, actividades, costes y todo lo
necesario.
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae `response["logframe"]` — si existe, puebla los textboxes de UI (impacto, resultados, productos, actividades).
2. Extrae `response["resumen_coherencia"]` — puebla el textbox de coherencia.
3. Retorna `{"logframe_data": result}`.

### `on_complete()`
1. Obtiene datos de `final_data` o `self.get_data()`.
2. Extrae `logframe_data["logframe"]`.
3. **Validacion critica**: Si `logframe["impacto"]` esta vacio, lanza `ValueError("El nivel de Impacto del Marco Logico es requerido.")`.
4. **Validacion critica**: Si `logframe["resultados"]` esta vacio, lanza `ValueError("Los Resultados del Marco Logico son requeridos.")`.
5. Guarda en bus: `bus.set(Keys.F5_LOGFRAME, logframe_data)`.
6. Guarda version y marca completo.

## 7. Reglas de Negocio

- **4 niveles obligatorios**: Impacto (OG), Resultados (OEs por VI), Productos (outputs), Actividades.
- **Logica vertical IF-THEN**: Actividades + Precondiciones -> Resultados; Resultados + Supuestos -> OE; OE + Supuestos -> OG.
- **Logica horizontal**: Cada nivel tiene indicador medible, fuente verificable, supuesto realista.
- **Indicadores OVV formato QQTT**: Quality (que variable), Quantity (cuanto), Target (para quien), Time (para cuando). SMART con linea base T0 y meta.
- **Fechas RELATIVAS obligatorio**: PROHIBIDO anios absolutos (2023, 2024...). Usar meses relativos: "al mes 0", "al mes 12", "al mes 24".
- **Fila ACTIVIDADES**: Columnas cambian de semantica — Columna 2 = Medios (recursos), Columna 3 = Costes (categorias presupuestarias), Columna 4 = Precondiciones.
- **Supuestos del OG**: Siempre cadena vacia (""). No hay supuestos por encima del OG.
- **100% acciones F4.3**: TODAS las acciones seleccionadas en F4.3 deben aparecer como actividades. NO omitir ninguna.
- **Costes reales**: Los costes deben reflejar los montos reales de F4.6, NO inventar cifras.
- **PROHIBIDO inventar**: No crear actividades, indicadores, costes o recursos que no esten en los datos proporcionados.
- Bloque no opcional (`optional = False`).
- UI tipo `form` con textboxes editables por nivel.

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

## 8. Esquema JSON de Respuesta

### Esquema V2 (PROMPT_LOGFRAME)

```json
{
  "logframe": {
    "impacto": {
      "descripcion": "...",
      "indicadores_ovv": [
        {"id": "I.1", "descripcion": "...", "linea_base": "T0", "meta": "...", "plazo": "..."}
      ],
      "fuentes_verificacion": ["..."],
      "supuestos": ["..."]
    },
    "resultados": [
      {
        "id": "R1",
        "vi_asociada": "VI1",
        "descripcion": "...",
        "indicadores_ovv": [
          {"id": "R1.1", "descripcion": "...", "linea_base": "T0", "meta": "...", "plazo": "..."}
        ],
        "fuentes_verificacion": ["..."],
        "supuestos": ["..."]
      }
    ],
    "productos": [
      {
        "id": "P1.1",
        "resultado_id": "R1",
        "descripcion": "...",
        "indicadores_ovv": [
          {"id": "P1.1.1", "descripcion": "...", "cantidad": "...", "unidad": "...", "plazo": "..."}
        ],
        "fuentes_verificacion": ["..."],
        "supuestos": ["..."]
      }
    ],
    "actividades": [
      {
        "id": "A1.1.1",
        "producto_id": "P1.1",
        "descripcion": "...",
        "responsable": "...",
        "duracion_semanas": 0,
        "costo_estimado": 0.0
      }
    ]
  },
  "resumen_coherencia": "Descripcion de la logica causal del marco (50-80 palabras)"
}
```

### Esquema V1 (FASE5_LOGFRAME_PROMPT — formato oficial UE)

```json
{
  "logframe": [
    {
      "nivel": "OBJETIVO_GENERAL",
      "logica_intervencion": "Contribuir a [cambio macro a largo plazo]",
      "indicadores": "Indicador de impacto con QQTT",
      "fuentes_verificacion": "Estadisticas nacionales, censos, encuestas sectoriales",
      "supuestos": ""
    },
    {
      "nivel": "OBJETIVO_ESPECIFICO",
      "logica_intervencion": "Beneficio sostenible para el grupo meta",
      "indicadores": "Indicador de outcome con QQTT",
      "fuentes_verificacion": "Encuestas de proyecto, informes institucionales",
      "supuestos": "Condiciones para que OE -> OG"
    },
    {
      "nivel": "RESULTADO_1",
      "logica_intervencion": "Entregable tangible 1",
      "indicadores": "Indicador de output con QQTT",
      "fuentes_verificacion": "Listas de asistencia, certificados, actas",
      "supuestos": "Condiciones para que Resultados -> OE"
    },
    {
      "nivel": "ACTIVIDADES",
      "actividades": ["1.1 Primera actividad", "1.2 Segunda actividad", "2.1 ..."],
      "medios": "Recursos humanos: ...; Materiales: ...; Vehiculos: ...",
      "costes": "Personal: EUR X; Viajes: EUR Y; Equipamiento: EUR Z; Total: EUR T",
      "precondiciones": "Convenio firmado; Permisos obtenidos"
    }
  ],
  "validacion_logica": "Parrafo de 5-10 lineas validando la coherencia vertical y horizontal."
}
```

## 9. Interaccion con Usuario

**Tipo de UI**: `form` (formulario con textboxes editables)

El usuario visualiza y puede editar 5 secciones:

| Seccion | Label | Tipo | Altura |
|---|---|---|---|
| Impacto | "Nivel 1 -- Impacto (Objetivo General)" | textbox JSON | 100px |
| Resultados | "Nivel 2 -- Resultados (Objetivos Especificos por VI)" | textbox JSON | 180px |
| Productos | "Nivel 3 -- Productos (Outputs)" | textbox JSON | 180px |
| Actividades | "Nivel 4 -- Actividades" | textbox JSON | 180px |
| Coherencia | "Resumen de coherencia" | textbox texto | 70px |

- **Pre-llenado**: Se carga desde `bus.get(Keys.F5_LOGFRAME)` o desde draft guardado.
- **Generacion IA**: Boton genera via `build_ai_prompt()` y puebla los textboxes automaticamente.
- **Edicion manual**: El usuario puede modificar el JSON en cada textbox.

## 10. Dependencias de Servicios

- `formulador.services.ai_service.AIService` — Generacion IA via orchestrator
- `formulador.services.rag_service.RAGService` — Contexto RAG desde `pcm_knowledge`
- `formulador.core.block_base.BlockBase` — Clase padre
- `formulador.core.schema.Keys` — Constantes de clave del DataBus
- `formulador.prompts.fase5.PROMPT_LOGFRAME` — Prompt V2
- `formulador.config.prompts._fase5.FASE5_LOGFRAME_PROMPT` — Prompt V1 (mas completo)
