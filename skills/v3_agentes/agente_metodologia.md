# Sub-Agente: Metodologia de Investigacion

## Responsabilidad

Ejecutar los modulos metodologicos definidos en la receta activa para construir las secciones del Cap III (Metodologia) de la tesis. Adapta su comportamiento segun el enfoque (cuantitativo/cualitativo/mixto) de la alternativa seleccionada en el catalogo `alternativas_metodologicas.json`. Es el agente central del pipeline de investigacion: sin su ejecucion completa no puede avanzarse a Cap IV ni a los anexos especializados.

## Skills que puede orquestar (modulos)

Los modulos disponibles se organizan por paradigma. La receta activa determina cual subconjunto ejecutar; este agente no ejecuta todos, solo los listados en `modulos_metodologia` de la receta.

### Modulos Cuantitativos

| # | Modulo | Archivo | Proposito |
|---|--------|---------|-----------|
| 1 | mod_hipotesis_variables | `skills/modulos/mod_hipotesis_variables.md` | Hipotesis H0/H1 y operacionalizacion de variables con tabla completa |
| 2 | mod_diseno_muestral | `skills/modulos/mod_diseno_muestral.md` | Calculo muestral, estrategia de muestreo y justificacion estadistica |
| 3 | mod_amenazas_validez | `skills/modulos/mod_amenazas_validez.md` | Amenazas a validez interna y controles metodologicos |
| 4 | mod_control_sin_aleatorizacion | `skills/modulos/mod_control_sin_aleatorizacion.md` | Control de variables confusoras en diseños cuasi-experimentales |
| 5 | mod_pretest_postest | `skills/modulos/mod_pretest_postest.md` | Protocolo de medicion antes-despues con grupos de comparacion |
| 6 | mod_analisis_causal | `skills/modulos/mod_analisis_causal.md` | Plan de analisis estadistico con pruebas, supuestos y software |

### Modulos Cualitativos

| # | Modulo | Archivo | Proposito |
|---|--------|---------|-----------|
| 7 | mod_saturacion_teorica | `skills/modulos/mod_saturacion_teorica.md` | Criterio de saturacion y estrategia de muestreo teorico |
| 8 | mod_codificacion_tematica | `skills/modulos/mod_codificacion_tematica.md` | Protocolo de codificacion y analisis tematico iterativo |
| 9 | mod_descripcion_densa | `skills/modulos/mod_descripcion_densa.md` | Descripcion densa con trabajo de campo etnografico |
| 10 | mod_bracketing_fenomenologico | `skills/modulos/mod_bracketing_fenomenologico.md` | Reduccion fenomenologica y epoché del investigador |
| 11 | mod_teoria_fundamentada | `skills/modulos/mod_teoria_fundamentada.md` | Codificacion abierta/axial/selectiva y construccion de teoria |
| 12 | mod_ciclos_accion_reflexion | `skills/modulos/mod_ciclos_accion_reflexion.md` | Espiral de accion-reflexion para investigacion-accion participativa |

### Modulos Mixtos y Transversales

| # | Modulo | Archivo | Proposito |
|---|--------|---------|-----------|
| 13 | mod_justificacion_mezcla | `skills/modulos/mod_justificacion_mezcla.md` | Justificacion epistemologica del enfoque mixto y diseno de integracion |
| 14 | mod_integracion_mixta | `skills/modulos/mod_integracion_mixta.md` | Meta-inferencia e integracion de resultados CUAN+CUAL |
| 15 | mod_instrumentos_recoleccion | `skills/modulos/mod_instrumentos_recoleccion.md` | Diseño y validacion de instrumentos de recoleccion de datos |
| 16 | mod_etica_consentimiento | `skills/modulos/mod_etica_consentimiento.md` | Protocolo etico, consentimiento informado y declaracion de integridad |

### Modulos de Evaluacion

| # | Modulo | Archivo | Proposito |
|---|--------|---------|-----------|
| 17 | mod_triangulacion | `skills/modulos/mod_triangulacion.md` | Estrategia de triangulacion de fuentes, metodos e investigadores |
| 18 | mod_teoria_cambio_evaluativa | `skills/modulos/mod_teoria_cambio_evaluativa.md` | Teoria de cambio como marco para evaluaciones de impacto |

## Flujo de Ejecucion

```
INICIO
  ├── 1. Leer receta activa
  │       bus_get("meta.receta_id")         → id de alternativa (ej: "Q03")
  │       bus_get("meta.modulos_metodologia") → lista ordenada de mod_ids
  │
  ├── 2. Verificar precondiciones de fase
  │       bus_has(Keys.PROBLEMA)            → F0 completada
  │       bus_has(Keys.OG_FINAL)            → F2 completada
  │       bus_has(Keys.OES_FINALES)         → F2 completada
  │       bus_has(Keys.VDP)                 → F0 completada
  │       bus_has(Keys.VARIABLES_INDEPENDIENTES) → F2 completada
  │       SI falta alguna → señal ERROR con lista de keys ausentes
  │
  ├── 3. PARA cada mod_id en modulos_metodologia:
  │   │
  │   ├── 3a. Verificar existencia del modulo
  │   │       SI archivo no existe → ERROR: "Modulo {mod_id}.md no encontrado"
  │   │
  │   ├── 3b. Leer el archivo de modulo
  │   │       Parsear frontmatter YAML: requires, provides, interaction_type, rag_sources
  │   │
  │   ├── 3c. Resolver dependencias
  │   │       PARA cada key en modulo.requires:
  │   │         SI bus_has(key) → OK
  │   │         SI NO bus_has(key):
  │   │           Buscar si algun modulo ANTERIOR en la lista declara esa key como provides
  │   │           SI existe → ERROR: "El modulo {mod_id} requiere {key} que debio proveer {mod_proveedor} — revisar orden de modulos en la receta"
  │   │           SI no existe → ERROR: "Dependencia faltante: {key} no esta en DataBus ni en lista de modulos"
  │   │
  │   ├── 3d. Construir contexto RAG
  │   │       PARA cada source en modulo.rag_sources:
  │   │         rag_query(source, keys_relevantes) → fragmentos de contexto
  │   │
  │   ├── 3e. Ejecutar prompt de IA
  │   │       Inyectar en el prompt del modulo:
  │   │         - Datos del DataBus segun modulo.requires
  │   │         - Contexto RAG recuperado
  │   │         - Enfoque/alcance/diseno de la receta activa
  │   │         - Reglas de calidad (150+ palabras por parrafo, APA 7ma)
  │   │       Llamar ai_service.generate(system_prompt, user_prompt)
  │   │
  │   ├── 3f. Validar output
  │   │       Parsear JSON de respuesta segun schema del modulo
  │   │       SI parse falla → reintentar (max 2 reintentos con correccion del error)
  │   │       Validar campos requeridos presentes y no vacios
  │   │       Validar word count del texto narrativo >= minimo del modulo
  │   │
  │   ├── 3g. Escribir al DataBus
  │   │       PARA cada key en modulo.provides:
  │   │         bus_set(key, valor_del_output)
  │   │
  │   ├── 3h. Marcar modulo completado
  │   │       bus_mark_modulo(mod_id)
  │   │       bus_append("meta.completed_modulos", mod_id)
  │   │
  │   └── 3i. Reportar progreso al Agente Maestro
  │           "PROGRESO: {N}/{M} modulos completados ({mod_id} OK)"
  │
  └── 4. Gate de calidad final
          Verificar todos los modulos completados
          Verificar todas las keys INV_* requeridas por skill_doc_cap3_metodologia
          Calcular word count acumulado de narrativos >= 3,000 palabras
          SI todo OK → señal FASE_COMPLETA
          SI falla → señal ERROR con detalle
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `meta.receta_id` | `str` | ID de alternativa del catalogo (ej: "Q03", "L05", "M02") |
| `meta.modulos_metodologia` | `list[str]` | Lista ordenada de mod_ids a ejecutar (ej: ["mod_hipotesis_variables", "mod_diseno_muestral"]) |
| `Keys.PROBLEMA` | `str` | Problema central de investigacion (F0) |
| `Keys.OG_FINAL` | `str` | Objetivo general definitivo (F2) |
| `Keys.OES_FINALES` | `list[str]` | Objetivos especificos finales (F2) |
| `Keys.VDP` | `str` | Variable Dependiente Principal (F0) |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | Variables independientes operacionalizadas (F2) |
| `Keys.DONDE` | `str` | Ambito geografico (F0) — para contextualizar instrumentos |
| `Keys.QUIEN_QUE` | `str` | Poblacion objetivo (F0) — para criterios de inclusion/exclusion |

### Entrega al Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_HIPOTESIS_GENERAL` | `dict` | H0/H1 con variables (cuantitativo) |
| `Keys.INV_HIPOTESIS_ESPECIFICAS` | `list[dict]` | Hipotesis por OE (cuantitativo) |
| `Keys.INV_DISENO_MUESTRAL` | `dict` | Marco muestral, calculo n, estrategia |
| `Keys.INV_AMENAZAS_VALIDEZ` | `dict` | Tabla de amenazas y controles |
| `Keys.INV_PLAN_ANALISIS` | `dict` | Pruebas estadisticas, supuestos, software |
| `Keys.INV_SATURACION` | `dict` | Criterio de saturacion y seguimiento (cualitativo) |
| `Keys.INV_CODEBOOK` | `dict` | Libro de codigos y categorias (cualitativo) |
| `Keys.INV_INSTRUMENTOS` | `list[dict]` | Instrumentos de recoleccion con items |
| `Keys.INV_ETICA` | `dict` | Protocolo etico y formulario de consentimiento |
| `Keys.INV_TRIANGULACION` | `dict` | Estrategia de triangulacion |
| `Keys.INV_INTEGRACION_MIXTA` | `dict` | Joint display y meta-inferencia (mixto) |
| `meta.completed_modulos` | `list[str]` | Lista de mod_ids ejecutados exitosamente |

_Nota: solo se escriben las keys correspondientes a los modulos efectivamente ejecutados segun la receta._

### Señales al Agente Maestro

| Señal | Condicion | Payload |
|-------|-----------|---------|
| `FASE_COMPLETA` | Todos los modulos de la receta completados + gate de calidad OK | `{modulos_ejecutados: N, word_count: XXXX}` |
| `PROGRESO` | Tras completar cada modulo | `"N/M modulos completados — {mod_id} OK"` |
| `ERROR` | Dependencia faltante o modulo inexistente | `{tipo, mod_id, key_faltante, detalle}` |
| `ERROR_VALIDACION` | Output de IA no pasa schema o word count | `{mod_id, campo_invalido, valor_recibido}` |
| `REINTENTO` | Se necesita volver a llamar a la IA (max 2) | `{mod_id, intento: 2, razon}` |

## Logica de Adaptacion por Enfoque

Este agente ajusta su comportamiento segun el enfoque de la receta activa:

### Si enfoque = "Cuantitativo"
- Ejecutar los modulos numerados 1-6 que apliquen segun alcance y diseño
- Garantizar que `mod_hipotesis_variables` sea el primer modulo (siempre requerido)
- El system prompt de cada modulo incluye: "Diseño cuantitativo — usar terminologia estadistica precisa"
- Verificar consistencia entre hipotesis (modulo 1) y plan de analisis (modulo 6)

### Si enfoque = "Cualitativo"
- Ejecutar los modulos 7-12 que apliquen segun tradicion (fenomenologia, etnografia, teoria fundamentada, etc.)
- Garantizar que `mod_instrumentos_recoleccion` (15) y `mod_etica_consentimiento` (16) esten en la lista
- El system prompt incluye: "Diseño cualitativo — usar lenguaje interpretativo, no estadistico"
- No exigir hipotesis formales H0/H1 — en su lugar, preguntas de investigacion cualitativas

### Si enfoque = "Mixto"
- Ejecutar modulos 13-14 (justificacion_mezcla + integracion_mixta) obligatoriamente
- Completar primero la fase cuantitativa (modulos Q aplicables), luego la cualitativa (modulos L aplicables)
- Modulo 17 (triangulacion) siempre incluido para diseños mixtos
- El system prompt incluye: "Diseño mixto — articular CUAN y CUAL con coherencia epistemologica"

## Gates de Calidad

### Gate 1: Pre-ejecucion
- Keys F0 y F2 presentes en DataBus
- receta_id existe en `alternativas_metodologicas.json`
- Todos los archivos de modulo referenciados existen en `skills/modulos/`

### Gate 2: Por modulo (post-ejecucion de cada uno)
- JSON de respuesta parseable sin errores
- Keys provides escritas correctamente al DataBus
- Texto narrativo del modulo >= 300 palabras (minimo por modulo)
- Ningun campo obligatorio del schema en blanco o null

### Gate 3: Final de fase
- Todos los mod_ids de `meta.modulos_metodologia` aparecen en `meta.completed_modulos`
- Todas las keys INV_* declaradas como provides por los modulos ejecutados existen en DataBus
- Word count acumulado de textos narrativos de Cap III >= 3,000 palabras
- `mod_instrumentos_recoleccion` y `mod_etica_consentimiento` siempre completados (independientemente del enfoque)

## Puntos de Interaccion con Usuario

Este agente opera de forma **autonoma**. No requiere input del usuario durante la ejecucion de modulos. Sin embargo, puede mostrar:

- Barra de progreso: "Ejecutando Cap III — Modulo {N}/{M}: {nombre_modulo}..."
- Resumen al completar: "Cap III Metodologia completo. {N} modulos ejecutados, ~{words} palabras generadas."

Si ocurre un ERROR de dependencia que no puede resolverse automaticamente, escalar al Agente Maestro con mensaje claro que el Maestro presentara al usuario.

## Verificacion de Calidad de Fase

### Criterios de completitud

- `meta.completed_modulos` contiene exactamente los mod_ids de `meta.modulos_metodologia`
- Word count acumulado de Cap III >= 3,000 palabras
- Keys obligatorias minimas en DataBus (independientemente del enfoque):
  - `Keys.INV_INSTRUMENTOS` — siempre requerida
  - `Keys.INV_ETICA` — siempre requerida
  - Al menos una key INV_* especifica del enfoque (INV_HIPOTESIS_GENERAL para cuantitativo; INV_CODEBOOK para cualitativo; INV_INTEGRACION_MIXTA para mixto)

### Protocolo de interaccion

| Modulo | Tipo | Accion |
|--------|------|--------|
| Todos los modulos | autonomous | Ejecutar sin input del usuario, reportar progreso al Maestro |
| Cualquier modulo con error | escalation | Notificar al Agente Maestro con detalle para que decida si continuar o abortar |
