# Catalogo de Prompts IA

Referencia completa de todos los prompts utilizados por el Formulador V2, organizados por fase.
Cada prompt se inyecta con el placeholder `{condiciones_eu}` cuando existe una convocatoria EU cargada.

---

## Archivos auxiliares (datos de contexto)

| Archivo | Constante | Usado por | Descripcion | Placeholders clave |
|---------|-----------|-----------|-------------|--------------------|
| `eu_datos.py` | `EU_DATOS_PROMPT` | `block_eu_datos` | Extrae datos identificativos de una convocatoria EU (referencia, montos, fechas, elegibilidad) a partir de texto fuente | `{texto_fuente}`, `{rag_context}` |
| `eu_datos.py` | `SYSTEM_PROMPT` | `block_eu_datos` | System prompt: experto en convocatorias EuropeAid / DG INTPA / DG NEAR | -- |
| `eu_lineamientos.py` | `EU_LINEAMIENTOS_PROMPT` | `block_eu_lineamientos` | Extrae lineamientos, criterios de evaluacion y requisitos de una convocatoria EU | `{texto_fuente}`, `{rag_context}` |
| `eu_lineamientos.py` | `SYSTEM_PROMPT` | `block_eu_lineamientos` | System prompt: experto en convocatorias EU | -- |
| `ong_datos.py` | `ONG_DATOS_PROMPT` | `block_ong_datos`, `block_ong_representante` | Extrae datos institucionales de una ONG y su representante legal desde texto fuente | `{texto_fuente}`, `{rag_context}` |
| `ong_datos.py` | `SYSTEM_PROMPT` | `block_ong_datos`, `block_ong_representante` | System prompt: asistente experto en cooperacion internacional UE | -- |

**Tipo:** Extraccion de datos (no generacion).

---

## Fase 0 -- Delimitacion del Problema

Archivo: `src/formulador/prompts/fase0.py`

### F0.3 -- Problema

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_REFINAR_PROBLEMA` | `block_f0_problema` | Refinamiento | Reescribe el enunciado del problema a una frase concreta de 10-20 palabras, sin soluciones disfrazadas, medible y derivable a VDP | `{problema_original}`, `{donde}`, `{quien_que}`, `{condiciones_eu}` |
| `PROMPT_PROBLEMA_AMPLIADO` | `block_f0_problema` | Generacion | Redacta el problema ampliado (50-100 palabras) con contexto geografico, magnitud actual y tendencia historica | `{f0_pais}`, `{f0_departamento}`, `{f0_provincia}`, `{f0_canton}`, `{donde}`, `{quien_que}`, `{problema}`, `{descripcion_adicional}`, `{condiciones_eu}` |

### F0.4 -- Operacionalizacion (6 pasos secuenciales)

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_OP_PASO1_FENOMENO` | `block_f0_operacionalizacion` | Generacion | Identifica el fenomeno observable subyacente al problema central | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{condiciones_eu}` |
| `PROMPT_OP_PASO2_VDP` | `block_f0_operacionalizacion` | Generacion | Define la Variable Dependiente Principal (VDP): nombre tecnico, cuantificable y especifico | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{fenomeno_observable}`, `{condiciones_eu}` |
| `PROMPT_OP_PASO3_UNIDAD_MEDIDA` | `block_f0_operacionalizacion` | Generacion | Define la unidad de medida de la VDP (escala numerica) | `{donde}`, `{quien_que}`, `{problema}`, `{fenomeno_observable}`, `{variable_dependiente_principal}`, `{condiciones_eu}` |
| `PROMPT_OP_PASO4_UNIDAD_ANALISIS` | `block_f0_operacionalizacion` | Generacion | Define la unidad de analisis (entidad concreta sobre la cual se mide) | `{donde}`, `{quien_que}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{condiciones_eu}` |
| `PROMPT_OP_PASO5_OPCIONES` | `block_f0_operacionalizacion` | Generacion | Propone 2-4 opciones de medicion practica para la VDP | `{donde}`, `{quien_que}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{unidad_analisis}`, `{condiciones_eu}` |
| `PROMPT_OP_PASO6_JUSTIFICACION` | `block_f0_operacionalizacion` | Generacion | Redacta la justificacion de la VDP (4-6 oraciones): cuantificable, medible, sensible, relevante, alcanzable | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{fenomeno_observable}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{unidad_analisis}`, `{opciones_medicion}`, `{condiciones_eu}` |

### Datos auxiliares F0

| Constante | Descripcion |
|-----------|-------------|
| `DONDE_FIELDS` | Definicion de campos del formulario F0.1 (pais, departamento, provincia, canton, delimitaciones) |
| `SOLUTION_VERBS` | Lista de verbos prohibidos en enunciados de problemas (son soluciones disfrazadas) |

---

## Fase 1 -- Arbol del Problema

Archivo: `src/formulador/prompts/fase1.py`

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_CAUSAS_DIRECTAS` | `block_f1_causas_directas` | Generacion | Genera exactamente 5 causas directas (inmediatas) que explican los niveles problematicos de la VDP | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{fenomeno_observable}`, `{condiciones_eu}` |
| `PROMPT_CAUSAS_ESTRUCTURALES` | `block_f1_causas_estructurales` | Generacion | Para cada causa directa identifica una causa estructural de fondo (gobernanza, politicas, instituciones) | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{causas_directas}`, `{condiciones_eu}` |
| `PROMPT_CONSECUENCIAS_DIRECTAS` | `block_f1_consecuencias_directas` | Generacion | Genera exactamente 5 consecuencias directas (efectos inmediatos sobre poblacion/territorio) | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{fenomeno_observable}`, `{condiciones_eu}` |
| `PROMPT_CONSECUENCIAS_SISTEMICAS` | `block_f1_consecuencias_sistemicas` | Generacion | Para cada consecuencia directa identifica una consecuencia sistemica de mediano/largo plazo | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{consecuencias_directas}`, `{condiciones_eu}` |
| `PROMPT_CHECKLIST` | `block_f1_checklist` | Validacion | Valida coherencia del arbol completo: problema sin soluciones, causas correctas, consecuencias correctas, consistencia | `{problema}`, `{causas_directas}`, `{causas_estructurales}`, `{consecuencias_directas}`, `{consecuencias_sistemicas}`, `{condiciones_eu}` |

---

## Fase 2 -- Solucion y Objetivos

Archivo: `src/formulador/prompts/fase2.py`

### F2.1 -- Solucion

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_SOLUCION_PROPONER` | `block_f2_solucion` | Generacion | Propone 2 soluciones (investigacion e intervencion) + 3 alternativas comprehensivas que aborden causas y consecuencias | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{causas_directas}`, `{causas_estructurales}`, `{consecuencias_directas}`, `{condiciones_eu}` |
| `PROMPT_SOLUCION_MEJORADA` | `block_f2_solucion` | Refinamiento | Mejora la solucion escrita por el usuario para que sea comprehensiva y sugiere 3 alternativas con trazabilidad | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{causas_directas}`, `{causas_estructurales}`, `{consecuencias_directas}`, `{solucion_humano}`, `{condiciones_eu}` |
| `PROMPT_JUSTIFICACION_SOLUCION` | `block_f2_solucion` | Generacion | Genera justificacion integral de la solucion en 6 secciones (teorica, empirica, social, economica, metodologica, practica) | `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{donde}`, `{quien_que}`, `{solucion_final}`, `{condiciones_eu}` |
| `PROMPT_TRAZABILIDAD_SOLUCION` | `block_f2_solucion` | Validacion | Analiza que causas (D1-D5, E1-E5) aborda la solucion seleccionada | `{variable_dependiente_principal}`, `{causas_directas}`, `{causas_estructurales}`, `{solucion}`, `{condiciones_eu}` |

### F2.2 -- Objetivos

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_OBJETIVOS_PROPONER` | `block_f2_objetivos` | Generacion | Propone OG (desde VDP) y 3-5 OEs como resultados trazables a causas | `{variable_dependiente_principal}`, `{unidad_medida}`, `{solucion}`, `{causas_directas}`, `{causas_estructurales}`, `{condiciones_eu}` |
| `PROMPT_OBJETIVOS_MEJORAR` | `block_f2_objetivos` | Refinamiento | Mejora el OG y OEs propuestos por el usuario, alineandolos a la VDP | `{variable_dependiente_principal}`, `{unidad_medida}`, `{solucion}`, `{og_humano}`, `{oes_humano}`, `{causas_directas}`, `{condiciones_eu}` |
| `PROMPT_OG_FORMULAR` | `block_f2_objetivos` | Generacion | Formula el OG como puente entre problema y solucion, usando formula estructurada | `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{fenomeno_observable}`, `{solucion}`, `{condiciones_eu}` |
| `PROMPT_OES_FORMULAR` | `block_f2_objetivos` | Generacion | Formula 3-5 OEs trazables a causas; deben ser resultados, no actividades | `{problema}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{solucion}`, `{og_borrador}`, `{causas_directas}`, `{causas_estructurales}`, `{condiciones_eu}` |
| `PROMPT_OG_REFINAR` | `block_f2_objetivos` | Refinamiento | Refina el OG a version final asegurando coherencia con los OEs definidos | `{problema}`, `{variable_dependiente_principal}`, `{unidad_medida}`, `{solucion}`, `{og_borrador}`, `{oes_texto}`, `{condiciones_eu}` |
| `PROMPT_JUSTIFICACION_OBJ` | `block_f2_objetivos` | Generacion | Redacta justificacion de la cadena de objetivos (4-6 oraciones) | `{problema}`, `{problema_ampliado}`, `{variable_dependiente_principal}`, `{solucion}`, `{og_final}`, `{oes_texto}`, `{condiciones_eu}` |

### F2.3 -- Variables

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_VARIABLES` | `block_f2_variables` | Generacion | Sugiere VD (debe ser la VDP) y Variables Independientes con indicador, unidad y fuente de verificacion | `{variable_dependiente_principal}`, `{unidad_medida}`, `{unidad_analisis}`, `{solucion}`, `{og}`, `{oes}`, `{condiciones_eu}` |

### F2.4 -- Checklist

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_CHECKLIST_F2` | `block_f2_checklist` | Validacion | Valida coherencia de F2: OG desde VDP, solucion aborda causas, OEs son resultados, VD coherente con VDP | `{variable_dependiente_principal}`, `{causas_directas}`, `{solucion}`, `{og}`, `{oes}`, `{vd_nombre}`, `{vd_definicion}`, `{vis}`, `{condiciones_eu}` |

---

## Fase 3 -- Matriz de Consistencia

Archivo: `src/formulador/prompts/fase3.py`

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_MATRIZ_CONSISTENCIA` | `block_f3_matriz` | Generacion | Construye la matriz de consistencia completa: pregunta de investigacion, variables (VD, VIs, VMs, VCs), hipotesis, indicadores, tecnicas e instrumentos | `{donde}`, `{quien_que}`, `{problema}`, `{problema_ampliado}`, `{vdp}`, `{unidad_medida}`, `{unidad_analisis}`, `{fenomeno_observable}`, `{causas_directas}`, `{causas_estructurales}`, `{consecuencias_directas}`, `{consecuencias_sistemicas}`, `{solucion_final}`, `{og_final}`, `{oes_finales}`, `{vis}`, `{condiciones_eu}` |

---

## Fase 4 -- Marco Teorico y Presupuesto de Acciones

Archivo: `src/formulador/prompts/fase4.py`

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_ANTECEDENTES` | `block_f4_antecedentes` | Generacion | Genera ecuaciones de busqueda bibliografica (Scopus, WoS, Dialnet, etc.) para construir el corpus del proyecto | `{vd_nombre}`, `{vis}`, `{pais}`, `{region}`, `{problema_ampliado}` |
| `PROMPT_INDICADORES` | `block_f4_indicadores` | Generacion | Genera indicadores SMART de ejecucion (2-3) y resultado (1-2) por cada VI, con linea base T0 y meta | `{og_final}`, `{oes_finales}`, `{vd_nombre}`, `{vis}` |
| `PROMPT_SUSTENTO` | `block_f4_sustento` | Generacion | Genera sustento tecnico-teorico por VI en 8 secciones (fundamento teorico, evidencia empirica, pertinencia local, etc.) | `{og_final}`, `{oes_finales}`, `{vd_nombre}`, `{vis}`, `{indicadores}` |
| `PROMPT_COSTOS_ACCIONES` | `block_f4_costos` | Generacion | Desglosa costos unitarios por accion/VI en categorias (RRHH, equipamiento, materiales, servicios) con precios del mercado local | `{vis}`, `{sustento}`, `{pais}`, `{moneda}`, `{duracion_meses}` |

---

## Fase 5 -- Marco Logico y Presupuesto Integral

Archivo: `src/formulador/prompts/fase5.py`

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_LOGFRAME` | `block_f5_logframe` | Generacion | Construye la matriz de marco logico de 4 niveles UE: impacto, resultados, productos, actividades con indicadores OVV | `{og_final}`, `{oes_finales}`, `{solucion_final}`, `{vis}`, `{indicadores}`, `{costos_unitarios}` |
| `PROMPT_ACTIVIDADES` | `block_f5_actividades` | Generacion | Genera cronograma de actividades numerado jerarquicamente (R.P.A) con responsables, ruta critica e hitos | `{logframe}`, `{indicadores}`, `{duracion_meses}` |
| `PROMPT_COSTOS_INTEGRALES` | `block_f5_costos` | Generacion | Consolida presupuesto total por categorias UE (RRHH, viajes, equipamiento, servicios, indirectos max 7%) | `{actividades}`, `{costos_unitarios}`, `{moneda}`, `{duracion_meses}` |

---

## Fase 6 -- Operacionalizacion de Variables

Archivo: `src/formulador/prompts/fase6.py`

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_OPERACIONALIZACION_VARIABLES` | `block_f6_operacionalizacion` | Generacion | Construye la matriz de operacionalizacion: variable -> dimension -> subdimension -> indicador -> item, con escala, instrumento y fuente | `{vd_nombre}`, `{vd_definicion}`, `{vis}`, `{indicadores}`, `{logframe_resumen}` |

---

## Fases 7-11 -- Formulacion Oficial UE y Documentos Finales

Archivo: `src/formulador/prompts/fase7_11.py`

### F7 -- Marco Logico Oficial (A.2)

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_MARCO_LOGICO_OFICIAL` | `block_f7_marco_logico` | Generacion | Genera el marco logico oficial formato A.2 UE con 2 tablas: logica de intervencion y actividades detalladas | `{logframe}`, `{actividades}`, `{indicadores}`, `{costos_unitarios}`, `{matriz_operacionalizacion}` |

### F8 -- Presupuesto, Gantt y RRHH

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_PRESUPUESTO_A3` | `block_f8_presupuesto` | Generacion | Genera presupuesto oficial formato A.3 UE con desglose por categorias, limite 7% indirectos, desglose anual | `{logframe}`, `{presupuesto_integral}`, `{actividades}`, `{duracion_meses}`, `{moneda}` |
| `PROMPT_GANTT` | `block_f8_gantt` | Generacion | Genera cronograma Gantt mensual con ruta critica, hitos y responsables por actividad | `{logframe}`, `{presupuesto}`, `{actividades}`, `{duracion_meses}` |
| `PROMPT_RRHH` | `block_f8_rrhh` | Generacion | Genera tabla de RRHH con cargos, perfiles minimos, dedicacion, salarios y asignacion a resultados | `{gantt}`, `{presupuesto}` |

### F9 -- Ficha Legal (A.4)

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_FICHA_LEGAL` | `block_f9_ficha_legal` | Generacion | Genera ficha legal institucional formato A.4 UE; datos sensibles como "(pendiente)" | `{ong_datos}`, `{donde}`, `{og_final}` |

### F10 -- Ficha Financiera (A.5)

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_FICHA_FINANCIERA` | `block_f10_ficha_financiera` | Generacion | Genera ficha de capacidad financiera formato A.5 UE con cofinanciacion, controles internos y auditoria | `{ong_datos}`, `{presupuesto}` |

### F11 -- Documento de Tesis

| Constante | Bloque | Tipo | Descripcion | Placeholders |
|-----------|--------|------|-------------|--------------|
| `PROMPT_TESIS` | `block_f11_documentos` | Generacion | Genera metadatos y estructura del documento de tesis/informe final: titulo, abstract, capitulos IMRAD, palabras clave | `{og_final}`, `{problema}`, `{solucion_final}` |

### Prompts por seccion del documento final (tesis)

Directorio: `src/formulador/prompts/tesis/`

Cada modulo expone tres funciones: `build_rag_query(bus)`, `build_prompt(bus, rag_context)`, `build_schema()`.

| Modulo | Seccion | Datos reales inyectados (Keys) | Subsecciones generadas |
|--------|---------|-------------------------------|------------------------|
| `seccion_introduccion.py` | Cap. 1 — Introduccion | PROBLEMA, PROBLEMA_AMPLIADO, DONDE, QUIEN_QUE, OG_FINAL, OES_FINALES, SOLUCION_FINAL_TEXTO, SOLUCION_JUSTIFICACION | antecedentes, planteamiento_problema, justificacion, objetivos, estructura_documento |
| `seccion_marco_teorico.py` | Cap. 2 — Marco Teorico | PROBLEMA, VDP, VARIABLES_INDEPENDIENTES, F4_ANTECEDENTES, F4_SUSTENTO, F4_INDICADORES | revision_literatura, bases_conceptuales, marco_referencial, estado_del_arte |
| `seccion_metodologia.py` | Cap. 3 — Metodologia | PROBLEMA, DONDE, QUIEN_QUE, VDP, UNIDAD_MEDIDA, UNIDAD_ANALISIS, VARIABLES_INDEPENDIENTES, F6_MATRIZ_OPERACIONALIZACION, F4_INDICADORES | enfoque_tipo, diseno_investigacion, variables_operacionalizacion, poblacion_muestra, tecnicas_instrumentos, procedimiento |
| `seccion_resultados.py` | Cap. 4 — Resultados y Discusion | OG_FINAL, OES_FINALES, F5_LOGFRAME, F5_ACTIVIDADES, F4_INDICADORES, F7_MARCO_LOGICO | resultados_esperados, analisis_por_objetivo, discusion, triangulacion |
| `seccion_conclusiones.py` | Cap. 5 — Conclusiones | PROBLEMA, OG_FINAL, OES_FINALES, SOLUCION_FINAL_TEXTO, F4_INDICADORES | conclusiones_por_objetivo, conclusion_general, recomendaciones, limitaciones |

**Regla FASE D**: Los artefactos (PNG, XLSX) se insertan desde el bus via sus Keys, nunca se regeneran.

---

## Resumen por tipo de prompt

| Tipo | Cantidad | Descripcion |
|------|----------|-------------|
| **Generacion inicial** | 27 | Crean contenido nuevo a partir de datos del proyecto |
| **Generacion por seccion (tesis)** | 5 | Prompts por seccion del documento final (prompts/tesis/) |
| **Refinamiento** | 4 | Mejoran texto escrito por el usuario o por la IA (`PROMPT_REFINAR_PROBLEMA`, `PROMPT_SOLUCION_MEJORADA`, `PROMPT_OBJETIVOS_MEJORAR`, `PROMPT_OG_REFINAR`) |
| **Validacion** | 3 | Verifican coherencia interna (`PROMPT_CHECKLIST`, `PROMPT_CHECKLIST_F2`, `PROMPT_TRAZABILIDAD_SOLUCION`) |
| **Extraccion de datos** | 3 | Extraen datos estructurados de documentos fuente (`EU_DATOS_PROMPT`, `EU_LINEAMIENTOS_PROMPT`, `ONG_DATOS_PROMPT`) |

---

## Notas tecnicas

1. **Placeholder `{condiciones_eu}`**: Se inyecta en todos los prompts de F0-F3 y algunos de fases superiores. Contiene restricciones derivadas de la convocatoria EU cargada (si existe). Si no hay convocatoria, se inyecta como cadena vacia.
2. **Formato de respuesta**: Todos los prompts solicitan respuesta exclusivamente en JSON estructurado.
3. **Flujo secuencial en F0.4**: Los 6 pasos de operacionalizacion se ejecutan en cadena; cada paso consume la salida del anterior.
4. **Archivos de configuracion de formulario**: `DONDE_FIELDS`, `CONV_FIELDS`, `PROY_FIELDS`, `ELEG_FIELDS`, `ONG_FIELDS`, `REP_FIELDS` definen los campos de UI, no son prompts IA.
5. **Existe un segundo sistema de prompts** en `src/formulador/config/prompts/` (archivos `_fase0.py` a `_fase7_11.py`, `_common.py`) que es consumido por las pantallas UI (`fase*_screens.py`) y los servicios (`fase*_service.py`). Los prompts catalogados aqui son los del directorio `src/formulador/prompts/`, consumidos por los bloques (`block_f*.py`).
