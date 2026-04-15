---
name: skill-f61-operacionalizacion
description: >
  Subfase F6.1 - Matriz de Operacionalizacion de Variables. Transforma VD y cada VI en
  mediciones empiricas: dimensiones, indicadores cuantificables con unidad fisica, metodos
  de medicion, instrumentos, frecuencia y fuentes. Prohibido opiniones no estructuradas.
interaction_type: autonomous
---

# Skill F6.1 — Operacionalizacion de Variables

## 1. Proposito

Construir la Matriz de Operacionalizacion de Variables completa del proyecto,
transformando cada variable (VD y cada VI) en mediciones empiricas observables y
auditables. Para cada variable se descompone en dimensiones, indicadores cuantificables
con unidad fisica, escala de medicion, metodo de recoleccion, instrumento especifico,
fuente de datos y frecuencia de medicion (linea base T0, monitoreo intermedio, medicion
final).

**PROHIBIDO**: Opiniones, percepciones no estructuradas o entrevistas abiertas como
medicion principal de impacto. Solo mediciones cuantitativas verificables por evaluador
externo.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.VD_NOMBRE` (`datos.f2.vd_nombre`) | `str` | Nombre de la Variable Dependiente |
| `Keys.VD_DEFINICION` (`datos.f2.vd_definicion`) | `str` | Definicion conceptual de la VD |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables Independientes con id, nombre, definicion |
| `Keys.F4_INDICADORES` (`datos.f4.indicadores`) | `dict` | Indicadores de ejecucion por accion (F4.4) |
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Logframe completo (F5.1) para coherencia con OVV |

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F6_MATRIZ_OPERACIONALIZACION` (`datos.f6.matriz_operacionalizacion`) | `dict` | Estructura con matriz_operacionalizacion, instrumentos_requeridos y plan_recoleccion |

## 3. Fuentes RAG

```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida en `build_rag_query()`:
```
"operacionalizacion variables dimensiones indicadores instrumentos investigacion {vd_nombre}"
```

## 4. Prompt de IA

### Prompt V2 (PROMPT_OPERACIONALIZACION_VARIABLES — `prompts/fase6.py`)

```
Eres experto en metodologia de la investigacion y diseno de instrumentos.
Construye la MATRIZ DE OPERACIONALIZACION DE VARIABLES completa del proyecto.

=== DATOS DEL PROYECTO ===
Variable Dependiente: {vd_nombre}
Definicion de la VD: {vd_definicion}
Variables Independientes: {vis}
Indicadores del proyecto: {indicadores}
Marco Logico: {logframe_resumen}

=== ESTRUCTURA DE LA MATRIZ ===
Para cada variable (VD + cada VI):
- Variable -> Dimension -> Sub-dimension (si aplica) -> Indicador -> Indice/Item
- Escala de medicion (nominal, ordinal, de intervalo, de razon)
- Metodo de recoleccion (encuesta, observacion, analisis documental, entrevista)
- Instrumento especifico (cuestionario, ficha, guia, test)
- Fuente de datos (primaria/secundaria, quien provee)

=== REGLAS ===
1. VD con minimo 3 dimensiones, cada una con 2-4 indicadores
2. Cada VI con minimo 2 dimensiones, cada una con 2-3 indicadores
3. Preferir escalas cuantitativas (de razon o intervalo) cuando sea posible
4. Indicadores coherentes con los OVV del Marco Logico
5. Instrumentos disenables y aplicables en el contexto del proyecto
```

### Prompt V1 (FASE6_OPERACIONALIZACION_PROMPT — `config/prompts/_fase6.py`)

Prompt extenso que incluye:
- Contexto territorial, poblacion objetivo, problema central, OG
- Objetivos especificos completos
- Variable Dependiente (nombre y definicion)
- Variables Independientes con detalle
- Intervenciones seleccionadas por VI (F4.3)
- Resumen del Logframe (F5)
- Matriz de Consistencia (F3) para validacion de coherencia
- Condiciones EU

Reglas absolutas del prompt V1:
- No crear nuevas variables
- No modificar objetivos
- No inventar intervenciones
- Indicadores cuantificables con unidad fisica (kg, %, mm, ha, numero)
- Metodos permitidos: mediciones de campo, sensores, analisis de suelo, encuestas estructuradas,
  registros agricolas, imagenes satelitales, drones, registros administrativos
- NO se permite: opiniones, percepciones no estructuradas, entrevistas abiertas como medicion principal

Placeholders del prompt V1:
`{donde}`, `{quien_que}`, `{problema}`, `{og_final}`, `{oes_finales}`,
`{vd_nombre}`, `{vd_definicion}`, `{vis}`, `{selecciones_vi}`,
`{resumen_logframe}`, `{resumen_f3}`, `{condiciones_eu}`

## 5. System Prompt

No hay system prompt especifico definido para F6. Se usa el system prompt general del proyecto
o el system prompt del orchestrator.

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae `response["matriz_operacionalizacion"]` — para cada item, busca textbox de la variable correspondiente por `codigo` y puebla con JSON.
2. Extrae `response["instrumentos_requeridos"]` — puebla textbox de instrumentos.
3. Extrae `response["plan_recoleccion"]` — puebla textbox de plan.
4. Retorna `{"operacionalizacion_data": result}`.

### `on_complete()`
1. Obtiene datos de `final_data` o `self.get_data()`.
2. Extrae `operacionalizacion_data["matriz_operacionalizacion"]`.
3. **Validacion critica**: Si `matriz` esta vacia, lanza `ValueError("Se requiere la matriz de operacionalizacion con al menos una variable.")`.
4. **Validacion critica**: Verifica que la VD esta presente (codigo "VD" o tipo "dependiente"). Si no, lanza `ValueError("La Variable Dependiente (VD) debe estar incluida en la matriz.")`.
5. Guarda en bus: `bus.set(Keys.F6_MATRIZ_OPERACIONALIZACION, operacionalizacion_data)`.
6. Guarda version y marca completo.

## 7. Reglas de Negocio

- **VD obligatoria**: La Variable Dependiente DEBE estar incluida en la matriz con codigo "VD" o tipo "dependiente".
- **VD minimo 3 dimensiones**, cada una con 2-4 indicadores.
- **Cada VI minimo 2 dimensiones**, cada una con 2-3 indicadores.
- **Solo cuantitativo**: Preferir escalas de razon o intervalo. PROHIBIDO opiniones no estructuradas como medicion principal.
- **Unidad fisica obligatoria**: Cada indicador debe tener unidad de medida (kg, %, mm, ha, numero, etc.).
- **Metodos permitidos**: Mediciones de campo, sensores, analisis de suelo, encuestas estructuradas, registros agricolas, imagenes satelitales, drones, registros administrativos.
- **Coherencia con Logframe**: Los indicadores deben ser coherentes con los OVV del Marco Logico (F5.1).
- **Coherencia con F4.4**: Usar los indicadores de ejecucion cuando esten disponibles.
- **Frecuencia de medicion**: Linea base (mes 0), monitoreo intermedio, medicion final.
- **Plan de recoleccion**: Momentos T0 (linea base), T1 (intermedia), T2 (final) con consideraciones eticas.
- **Instrumentos disenables**: Cuestionarios, fichas de campo, guias de observacion, tests validados.
- **No crear nuevas variables**: Usar exclusivamente las variables existentes del proyecto.
- **Una fila por dimension**: Multiples filas por variable si tiene varias dimensiones.
- Bloque no opcional (`optional = False`).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 1500 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

### Esquema V2 (PROMPT_OPERACIONALIZACION_VARIABLES)

```json
{
  "matriz_operacionalizacion": [
    {
      "variable": "Nombre de la variable",
      "tipo": "dependiente",
      "codigo": "VD",
      "definicion_conceptual": "...",
      "definicion_operacional": "...",
      "dimensiones": [
        {
          "nombre": "Nombre de la dimension",
          "sub_dimensiones": [
            {
              "nombre": "...",
              "indicadores": [
                {
                  "descripcion": "...",
                  "escala": "razon",
                  "unidad_medida": "...",
                  "metodo_recoleccion": "encuesta",
                  "instrumento": "cuestionario estructurado",
                  "fuente": "primaria - beneficiarios",
                  "momento": "T0 y T1"
                }
              ]
            }
          ]
        }
      ]
    }
  ],
  "instrumentos_requeridos": [
    {
      "nombre": "...",
      "tipo": "cuestionario",
      "variables_que_mide": ["VD", "VI1"],
      "n_items_estimado": 0,
      "escala_predominante": "Likert 5 puntos"
    }
  ],
  "plan_recoleccion": {
    "momento_t0": "descripcion de la linea base",
    "momento_t1": "descripcion de la medicion intermedia",
    "momento_t2": "descripcion de la medicion final",
    "consideraciones_eticas": ["consideracion 1", "consideracion 2"]
  }
}
```

### Esquema V1 (FASE6_OPERACIONALIZACION_PROMPT — formato tabular plano)

```json
{
  "matriz_operacionalizacion": [
    {
      "variable": "Nombre de la variable",
      "tipo": "Dependiente",
      "definicion_conceptual": "Definicion teorica derivada del problema y la evidencia cientifica.",
      "definicion_operacional": "Forma exacta en que la variable sera observada en la realidad.",
      "dimension": "Nombre de la dimension medible",
      "indicador": "Descripcion cuantificable del indicador con unidad fisica y referencia a la poblacion",
      "unidad_medida": "kg/ha, %, numero, mm, etc.",
      "metodo_medicion": "Metodo concreto y replicable por evaluador externo",
      "instrumento_recoleccion": "Ficha de campo, sensor, encuesta estructurada, etc.",
      "frecuencia_medicion": "Linea base (mes 0), monitoreo (mes N), medicion final (mes M)",
      "fuente_datos": "Registros administrativos, parcelas de demostracion, encuesta de hogares, etc.",
      "responsable_medicion": "Tecnico M&E del proyecto, supervisor de campo, etc."
    }
  ],
  "evaluacion_impacto": "Parrafo de maximo 10 lineas explicando como esta matriz permite realizar evaluacion de impacto del proyecto."
}
```

Nota: El formato V1 usa una fila por dimension (formato tabular plano), mientras el formato V2 anida dimensiones dentro de cada variable (formato jerarquico).

## 9. Interaccion con Usuario

**Tipo de UI**: `form` (formulario con textboxes dinamicos por variable)

La UI genera textboxes dinamicamente segun las variables del proyecto:

| Seccion | Label | Tipo | Altura |
|---|---|---|---|
| VD | "VD: {vd_nombre}" | textbox JSON por variable | 160px |
| VI1..VIn | "{vi_id}: {vi_nombre}" (uno por VI) | textbox JSON por variable | 160px |
| Instrumentos | "Instrumentos de recoleccion requeridos" | textbox JSON | 100px |
| Plan | "Plan de recoleccion de datos (T0, T1, T2)" | textbox JSON | 80px |

Cabecera informativa: "Variable -> Dimension -> Sub-dimension -> Indicador -> Escala -> Metodo -> Instrumento"

- **Pre-llenado**: Se carga desde `bus.get(Keys.F6_MATRIZ_OPERACIONALIZACION)` o desde draft. Los items de la matriz se distribuyen a los textboxes segun su `codigo`.
- **Generacion IA**: Boton genera via `build_ai_prompt()` usando VD, VIs, indicadores y resumen del logframe.
- **Edicion manual**: El usuario puede modificar el JSON en cada textbox de variable.

## 10. Dependencias de Servicios

- `formulador.services.ai_service.AIService` — Generacion IA via orchestrator
- `formulador.services.rag_service.RAGService` — Contexto RAG desde `pcm_knowledge`
- `formulador.core.block_base.BlockBase` — Clase padre
- `formulador.core.schema.Keys` — Constantes de clave del DataBus
- `formulador.prompts.fase6.PROMPT_OPERACIONALIZACION_VARIABLES` — Prompt V2
- `formulador.config.prompts._fase6.FASE6_OPERACIONALIZACION_PROMPT` — Prompt V1 (mas completo, formato tabular)
