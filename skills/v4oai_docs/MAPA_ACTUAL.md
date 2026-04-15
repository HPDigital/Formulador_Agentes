# MAPA_ACTUAL.md — Estado antes de la transformacion V2

> Generado como PASO 0 del proceso de migracion.
> NO se escribe codigo nuevo hasta que este mapa sea aprobado.

---

## INDICE DE SUBFASES

| ID | Subfase | Fase | Pantalla |
|----|---------|------|----------|
| EU.1 | Fuente + IA | Datos Proyecto EU | `eu_fuente` |
| EU.2 | Datos Proyecto | Datos Proyecto EU | `eu_datos` |
| EU.3 | Lineamientos | Datos Proyecto EU | `eu_lineamientos` |
| ONG.1 | Fuente + IA | Datos ONG Bolivia | `ong_fuente` |
| ONG.2 | Datos ONG | Datos ONG Bolivia | `ong_datos` |
| ONG.3 | Representante Legal | Datos ONG Bolivia | `ong_representante` |
| F0.1 | Donde | Fase 0 Delimitacion | `fase0_donde` |
| F0.2 | Con Quien/Que | Fase 0 Delimitacion | `fase0_quien` |
| F0.3 | Problema | Fase 0 Delimitacion | `fase0_problema` |
| F0.4 | Operacionalizacion | Fase 0 Delimitacion | `fase0_operacionalizacion` |
| F1.1 | Causas Directas | Fase 1 Arbol Problema | `fase1_causas_d` |
| F1.2 | Causas Estructurales | Fase 1 Arbol Problema | `fase1_causas_e` |
| F1.3 | Consecuencias Directas | Fase 1 Arbol Problema | `fase1_consec_d` |
| F1.4 | Consecuencias Sistemicas | Fase 1 Arbol Problema | `fase1_consec_s` |
| F1.5 | Checklist Calidad | Fase 1 Arbol Problema | `checklist` |
| F2.1 | Propuesta de Solucion | Fase 2 Objetivos | `fase2_solucion` |
| F2.2 | Objetivos | Fase 2 Objetivos | `fase2_objetivos` |
| F2.3 | Variables | Fase 2 Objetivos | `fase2_variables` |
| F2.4 | Checklist F2 | Fase 2 Objetivos | `checklist_f2` |
| F3.1 | Matriz de Consistencia | Fase 3 | `fase3_matriz` |
| F4.1 | Corpus Antecedentes | Fase 4 Marco Teorico | `fase4_antecedentes` |
| F4.2 | Descarga PDFs | Fase 4 Marco Teorico | `fase4_descarga` |
| F4.3 | Ranking Top-5 | Fase 4 Marco Teorico | `fase4_ranking` |
| F4.4 | Indicadores Ejecucion | Fase 4 Marco Teorico | `fase4_indicadores` |
| F4.5 | Sustento Tecnico | Fase 4 Marco Teorico | `fase4_sustento` |
| F4.6 | Costos Unitarios Acciones | Fase 4 Marco Teorico | `fase4_costos_unitarios` |
| F4.7 | Presupuesto Acciones | Fase 4 Marco Teorico | `fase4_presupuesto_acciones` |
| F5.1 | Logframe UE | Fase 5 Marco Logico | `fase5_logframe` |
| F5.2 | Matriz Actividades | Fase 5 Marco Logico | `fase5_actividades` |
| F5.3 | Costos Unitarios Proyecto | Fase 5 Marco Logico | `fase5_costos_unitarios` |
| F5.4 | Presupuesto Integral | Fase 5 Marco Logico | `fase5_presupuesto_integral` |
| F6.1 | Matriz Operacionalizacion | Fase 6 | `fase6_operacionalizacion` |
| F7.1 | Marco Logico Oficial A.2 | Fase 7 | `fase7_marco_logico` |
| F8.1 | Presupuesto A.3 | Fase 8 | `fase8_presupuesto` |
| F8.2 | Gantt | Fase 8 | `fase8_gantt` |
| F8.3 | RRHH | Fase 8 | `fase8_rrhh` |
| F9.1 | Ficha Legal A.4 | Fase 9 | `fase9_ficha_legal` |
| F10.1 | Ficha Financiera A.5 | Fase 10 | `fase10_ficha_financiera` |
| F11.1 | Documento Interno Tesis | Fase 11 | `fase11_documento_interno` |
| F11.2 | Documento Parte 2 | Fase 11 | `fase11_documento_parte2` |
| F11.3 | Documento Parte 1 Sintesis | Fase 11 | `fase11_documento_parte1` |

Pantallas auxiliares: `home` (gestion de casos), `config` (API keys y modelo LLM),
`resumen` (resumen F0), `resumen_f1` (resumen F1).

---

## DETALLE POR SUBFASE

---

### EU.1 — Fuente + IA

1. **Proposito**: Cargar/pegar texto de convocatoria y documentos del proyecto EU para scraping con IA.
2. **Inputs del usuario**: Texto pegado en area de texto grande, o carga de archivo via dialogo.
3. **Consultas IA**: Extraccion automatica de datos de proyecto y criterios de elegibilidad desde texto crudo.
4. **Output**: Texto fuente almacenado en `proyecto_eu_fuente_texto` (str).
5. **Transferencia**: EU.2 y EU.3 leen `proyecto_eu_fuente_texto` para auto-rellenar formularios.
6. **Dependencias previas**: Ninguna (primera pantalla del flujo).
7. **Tipo visual actual**: TextBox grande + boton "Cargar archivo" + boton "Extraer datos con IA" + area de log.

---

### EU.2 — Datos Proyecto

1. **Proposito**: Capturar/editar metadatos del proyecto y la convocatoria EU.
2. **Inputs del usuario**: Nombre convocatoria, presupuesto maximo, plazo ejecucion, paises elegibles, sectores, zonas geograficas, beneficiarios, criterios elegibilidad.
3. **Consultas IA**: Auto-relleno desde texto EU.1 via LLM.
4. **Output**: `proyecto_eu_datos_json` (JSON dict con claves: "convocatoria", "proyecto", "elegibilidad").
5. **Transferencia**: F0.1-F0.3 usan datos EU para panel de adecuacion EU. Fases 4-8 usan presupuesto/duracion.
6. **Dependencias previas**: `proyecto_eu_fuente_texto` (EU.1).
7. **Tipo visual actual**: Formulario scrollable con CTkEntry, CTkTextbox, CTkComboBox, tabla.

---

### EU.3 — Lineamientos

1. **Proposito**: Definir criterios de evaluacion, sectores tematicos, prioridades y requisitos de la convocatoria.
2. **Inputs del usuario**: Prioridades tematicas, prioridades transversales, criterios evaluacion, requisitos marco logico, factores de exito.
3. **Consultas IA**: Auto-relleno desde texto EU.1 via LLM.
4. **Output**: `proyecto_eu_lineamientos_json` (JSON dict con campos de lineamientos). Flag: `fase_proyecto_eu_completa`.
5. **Transferencia**: Todas las fases posteriores usan `condiciones_eu` (cadena formateada extraida de este JSON) en sus prompts IA.
6. **Dependencias previas**: `proyecto_eu_fuente_texto` (EU.1).
7. **Tipo visual actual**: Formulario scrollable con CTkEntry, CTkTextbox, DynamicList.

---

### ONG.1 — Fuente + IA

1. **Proposito**: Cargar/pegar documentos institucionales de la ONG para scraping con IA.
2. **Inputs del usuario**: Texto pegado o archivo cargado.
3. **Consultas IA**: Extraccion automatica de datos institucionales y representante legal.
4. **Output**: `ong_fuente_texto` (str).
5. **Transferencia**: ONG.2 y ONG.3 auto-rellenan desde este texto.
6. **Dependencias previas**: Ninguna dentro de ONG (pero fase ONG requiere fase EU completa segun PhaseRegistry).
7. **Tipo visual actual**: TextBox grande + boton "Cargar archivo" + boton "Scraping con IA (Global)" + log.

---

### ONG.2 — Datos ONG

1. **Proposito**: Capturar datos institucionales de la ONG.
2. **Inputs del usuario**: Razon social, NIT, tipo entidad, fecha constitucion, domicilio, ciudad, departamento, mision, vision, sectores actividad, paises actuacion, email, telefono, presupuesto anual, numero empleados, experiencia proyectos internacionales.
3. **Consultas IA**: Auto-relleno desde ONG.1 via LLM.
4. **Output**: `ong_datos_json` bajo clave "ong" (JSON dict).
5. **Transferencia**: F9.1 (ficha legal) y F10.1 (ficha financiera) pre-llenan desde estos datos.
6. **Dependencias previas**: `ong_fuente_texto` (ONG.1).
7. **Tipo visual actual**: Formulario scrollable con CTkEntry, CTkTextbox, DatePicker, Dropdown.

---

### ONG.3 — Representante Legal

1. **Proposito**: Capturar datos del representante legal de la ONG.
2. **Inputs del usuario**: Nombre completo, cedula/pasaporte, cargo, email, telefono, autorizacion de firma.
3. **Consultas IA**: Auto-relleno desde ONG.1 via LLM.
4. **Output**: `ong_datos_json` bajo clave "representante" (JSON dict). Flag: `fase_ong_completa`.
5. **Transferencia**: F9.1 (ficha legal) usa datos del representante.
6. **Dependencias previas**: `ong_fuente_texto` (ONG.1).
7. **Tipo visual actual**: Formulario con CTkEntry, campos de contacto.

---

### F0.1 — Donde

1. **Proposito**: Delimitar el ambito geografico de la intervencion.
2. **Inputs del usuario**: Pais, Departamento, Provincia, Canton (dropdowns/texto), delimitacion espacial (texto libre).
3. **Consultas IA**: Panel de adecuacion EU — evalua alineacion con zonas geograficas de la convocatoria.
4. **Output**: `f0_pais`, `f0_departamento`, `f0_provincia`, `f0_canton`, `donde` (str cada uno).
5. **Transferencia**: Todas las fases posteriores inyectan `{donde}`, `{f0_pais}`, etc. en prompts IA.
6. **Dependencias previas**: EU.2 (zonas geograficas), EU.3 (lineamientos).
7. **Tipo visual actual**: Wizard (StepIndicator 1/4) + CTkComboBox + TextField + panel adecuacion EU.

---

### F0.2 — Con Quien/Que

1. **Proposito**: Definir poblacion/beneficiarios y enfoque tematico.
2. **Inputs del usuario**: Descripcion de poblacion objetivo, enfoque tematico, relacion poblacion-problema (texto libre).
3. **Consultas IA**: Panel de adecuacion EU — evalua alineacion tematica.
4. **Output**: `quien_que` (str).
5. **Transferencia**: Fases 1+ inyectan `{quien_que}` en prompts. Tarjeta de contexto en F1.
6. **Dependencias previas**: EU.2, EU.3.
7. **Tipo visual actual**: Wizard (StepIndicator 2/4) + TextField multilinea + panel adecuacion EU.

---

### F0.3 — Problema

1. **Proposito**: Definir el problema central y su version ampliada con contexto.
2. **Inputs del usuario**: Problema central (1 linea), problema ampliado (50-100 palabras con contexto geografico e historico).
3. **Consultas IA**:
   - Prompt `PROMPT_REFINAR_PROBLEMA`: refina enunciado a 10-20 palabras medibles.
   - Prompt `PROMPT_PROBLEMA_AMPLIADO`: expande a 50-100 palabras con contexto.
   - Panel adecuacion EU.
   - Panel "Propuesta Alineada": genera problema alineado a EU manteniendo autenticidad.
4. **Output**: `problema` (str), `problema_ampliado` (str).
5. **Transferencia**: Eje central de todo el proyecto. Inyectado como `{problema}`, `{problema_ampliado}` en practicamente todos los prompts posteriores.
6. **Dependencias previas**: F0.1 (`donde`), F0.2 (`quien_que`), EU.2, EU.3.
7. **Tipo visual actual**: Wizard (StepIndicator 3/4) + TextField + TextBox multilinea + panel adecuacion EU + panel propuesta alineada. Validador: `validar_no_soluciones`.

---

### F0.4 — Operacionalizacion

1. **Proposito**: Convertir el problema en una variable dependiente principal (VDP) medible, en 6 pasos secuenciales.
2. **Inputs del usuario** (6 pasos):
   - Paso 1: Fenomeno observable (texto multilinea)
   - Paso 2: Variable Dependiente Principal — VDP (texto, destacado visualmente)
   - Paso 3: Unidad de medida (%, kg/ha, L/dia, etc.)
   - Paso 4: Unidad de analisis (entidad concreta medida)
   - Paso 5: Opciones de medicion (2-4 metodos, texto multilinea)
   - Paso 6: Justificacion de la VDP (4-6 oraciones)
3. **Consultas IA** (una por paso):
   - `PROMPT_OP_PASO1_FENOMENO` → fenomeno observable
   - `PROMPT_OP_PASO2_VDP` → nombre tecnico de VDP
   - `PROMPT_OP_PASO3_UNIDAD_MEDIDA` → unidad de medida
   - `PROMPT_OP_PASO4_UNIDAD_ANALISIS` → unidad de analisis
   - `PROMPT_OP_PASO5_OPCIONES` → 2-4 opciones de medicion con pros/contras
   - `PROMPT_OP_PASO6_JUSTIFICACION` → justificacion de medibilidad y sensibilidad
4. **Output**: `fenomeno_observable`, `variable_dependiente_principal`, `unidad_medida`, `unidad_analisis`, `opciones_medicion` (JSON list), `justificacion_variable` (str). Flags: `operacionalizacion_completa`, `fase0_completa`.
5. **Transferencia**: VDP es el eje de Fase 2 (objetivos, variables). `{variable_dependiente_principal}`, `{unidad_medida}` inyectados en F1+.
6. **Dependencias previas**: F0.1, F0.2, F0.3, EU.3 (criterios sectoriales).
7. **Tipo visual actual**: Wizard de 6 pasos con navegacion Anterior/Siguiente, un campo por paso, boton "Generar con IA" por paso, badges de progreso por sub-paso.

---

### F1.1 — Causas Directas

1. **Proposito**: Identificar 5 causas directas del problema central.
2. **Inputs del usuario**: 5 campos de texto (EntryField numerados), cada uno 1-2 oraciones.
3. **Consultas IA**: `PROMPT_CAUSAS_DIRECTAS` — genera exactamente 5 causas directas. System prompt: `SYSTEM_PROMPT` (prohibe soluciones, max 15 palabras).
4. **Output**: `causa_d1` a `causa_d5` (str cada uno).
5. **Transferencia**: F1.2 las referencia como contexto. F2.1 las usa para trazabilidad solucion-causas. Inyectadas como `{causas_directas}` en prompts posteriores.
6. **Dependencias previas**: `problema`, `problema_ampliado`, `variable_dependiente_principal` (mostrados en tarjeta de contexto).
7. **Tipo visual actual**: Wizard (StepIndicator 1/5) + tarjeta contexto (DONDE, QUIEN, PROBLEMA, VDP) + 5 EntryField numerados + boton "Generar con IA" + panel trazabilidad. Validador: `validar_no_soluciones`.

---

### F1.2 — Causas Estructurales

1. **Proposito**: Identificar 5 causas estructurales/sistemicas subyacentes a las causas directas.
2. **Inputs del usuario**: 5 campos EntryField numerados.
3. **Consultas IA**: `PROMPT_CAUSAS_ESTRUCTURALES` — genera 1 causa estructural por causa directa.
4. **Output**: `causa_e1` a `causa_e5` (str).
5. **Transferencia**: F2.1 (trazabilidad), inyectadas como `{causas_estructurales}`.
6. **Dependencias previas**: `causa_d1-d5` (referenciadas en contexto).
7. **Tipo visual actual**: Wizard (StepIndicator 2/5) + contexto + 5 EntryField + boton IA + panel trazabilidad. Validador: `validar_no_soluciones`.

---

### F1.3 — Consecuencias Directas

1. **Proposito**: Identificar 5 consecuencias directas del problema.
2. **Inputs del usuario**: 5 campos EntryField numerados.
3. **Consultas IA**: `PROMPT_CONSECUENCIAS_DIRECTAS` — genera exactamente 5 consecuencias directas.
4. **Output**: `consecuencia_d1` a `consecuencia_d5` (str).
5. **Transferencia**: F1.4 las referencia. Inyectadas como `{consecuencias_directas}`.
6. **Dependencias previas**: `problema`, contexto general.
7. **Tipo visual actual**: Wizard (StepIndicator 3/5) + contexto + 5 EntryField + boton IA.

---

### F1.4 — Consecuencias Sistemicas

1. **Proposito**: Identificar 5 consecuencias sistemicas derivadas de las directas.
2. **Inputs del usuario**: 5 campos EntryField numerados.
3. **Consultas IA**: `PROMPT_CONSECUENCIAS_SISTEMICAS` — genera 1 consecuencia sistemica por directa.
4. **Output**: `consecuencia_s1` a `consecuencia_s5` (str).
5. **Transferencia**: Inyectadas como `{consecuencias_sistemicas}`.
6. **Dependencias previas**: `consecuencia_d1-d5`.
7. **Tipo visual actual**: Wizard (StepIndicator 4/5) + contexto + 5 EntryField + boton IA.

---

### F1.5 — Checklist Calidad

1. **Proposito**: Validacion de calidad del arbol completo de Fase 1.
2. **Inputs del usuario**: 5 checkboxes Si/No:
   - Problema sin soluciones?
   - Causas son verdaderas causas?
   - Consecuencias son verdaderas consecuencias?
   - Consistencia donde/poblacion?
   - Enunciados observables?
3. **Consultas IA**: `PROMPT_CHECKLIST` — evalua consistencia automaticamente.
4. **Output**: `check_problema_sin_soluciones`, `check_causas_son_causas`, `check_consecuencias_son_consecuencias`, `check_consistencia_donde_poblacion`, `check_enunciados_observables` (Optional[bool]). Flag: `fase1_completa`.
5. **Transferencia**: Gate de acceso a Fase 2.
6. **Dependencias previas**: Todos los campos F1 para revision.
7. **Tipo visual actual**: Wizard (StepIndicator 5/5) + items checklist con CTkRadioButton Si/No + boton "Evaluar con IA" + label alerta.

---

### F2.1 — Propuesta de Solucion

1. **Proposito**: Proponer solucion, obtener alternativas IA, seleccionar solucion final.
2. **Inputs del usuario**: Propuesta humana de solucion (area de texto), seleccion de opcion final via radio buttons ("humano" | "ia_mejorada" | "alternativa_N").
3. **Consultas IA**:
   - `PROMPT_SOLUCION_PROPONER`: 2 tipos de solucion (investigacion vs intervencion) + 3 alternativas.
   - `PROMPT_SOLUCION_MEJORADA`: mejora la propuesta del usuario.
   - `PROMPT_F2_JUSTIFICACION_SOLUCION`: justificacion en 6 secciones (teorica, empirica, social, economica, metodologica, practica).
   - `PROMPT_ANALIZAR_TRAZABILIDAD_SOLUCION`: mapea solucion a causas que aborda.
   - System prompt cambia a `SYSTEM_PROMPT_FASE2` (permite soluciones, requiere verbos de resultado).
4. **Output**: `solucion_humano`, `solucion_ia_mejorada`, `soluciones_ia_alternativas` (JSON list), `solucion_final_seleccionada`, `solucion_final_texto`, `solucion_final_justificacion`, `solucion_trazabilidad_causas` (JSON list).
5. **Transferencia**: `solucion_final_texto` es input principal de F2.2. `{solucion_final}` inyectado en F3+.
6. **Dependencias previas**: `causa_d1-d5`, `causa_e1-e5`, `problema_ampliado`.
7. **Tipo visual actual**: Wizard (StepIndicator 1/4) + ComparisonPanel (humano izq | IA der) + radio selectors + seccion alternativas + 3 botones IA + panel trazabilidad.

---

### F2.2 — Objetivos

1. **Proposito**: Definir Objetivo General (OG) y Objetivos Especificos (OEs).
2. **Inputs del usuario**: Propuesta humana de OG (textarea), lista de OEs (DynamicList 3-5 items).
3. **Consultas IA**:
   - `PROMPT_OBJETIVOS_PROPONER`: genera OG + 3-5 OEs desde VDP y solucion.
   - `PROMPT_OBJETIVOS_MEJORAR`: refina OG/OEs del usuario.
   - `PROMPT_F2_OG_FORMULAR`: construccion formal del OG.
   - `PROMPT_F2_OES_FORMULAR`: 3-5 OEs trazables a causas.
   - `PROMPT_F2_OG_REFINAR`: refinamiento final del OG.
   - `PROMPT_F2_JUSTIFICACION_OBJ`: justificacion narrativa de la cadena de objetivos.
4. **Output**: `og_humano`, `og_ia_sugerido`, `og_final`, `oes_humano` (JSON list), `oes_ia_mejorados` (JSON list), `oes_ia_propuestos` (JSON list), `oes_finales` (JSON list), `oes_finales_justificacion`, `oes_trazabilidad_causas` (JSON dict).
5. **Transferencia**: `og_final` y `oes_finales` son ejes de F3-F11. Inyectados en casi todos los prompts posteriores.
6. **Dependencias previas**: `solucion_final_texto`, `causa_d1-d5`, `causa_e1-e5`, `variable_dependiente_principal`.
7. **Tipo visual actual**: Wizard (StepIndicator 2/4) + ComparisonPanel para OG + DynamicList para OEs + TraceabilityPanel (checkboxes OE→causas) + 4 botones IA. Validadores: `validar_oes_cantidad`, `validar_oes_son_resultados`.

---

### F2.3 — Variables

1. **Proposito**: Definir Variable Dependiente (VD) y Variables Independientes (VIs).
2. **Inputs del usuario**:
   - VD: nombre, definicion, indicador sugerido, unidad, fuente (5 campos).
   - VIs: lista dinamica de VariableCards, cada una con: nombre, definicion, indicador, unidad, fuente.
3. **Consultas IA**:
   - `PROMPT_VARIABLES`: sugiere VD (desde VDP) y VIs con indicadores.
   - Auto-rellena VD desde F0.4 (operacionalizacion).
4. **Output**: `vd_nombre`, `vd_definicion`, `vd_indicador_sugerido`, `vd_unidad`, `vd_fuente` (str). `variables_independientes` (JSON list of dicts).
5. **Transferencia**: VIs son eje de F4.1-F4.7. `{vis}` inyectado en F3+. VD alimenta F6.
6. **Dependencias previas**: `variable_dependiente_principal`, `unidad_medida`, `oes_finales`.
7. **Tipo visual actual**: Wizard (StepIndicator 3/4) + campos texto para VD + pila scrollable de VariableCards con boton "Agregar Variable" + 2 botones IA. Validadores: `validar_variable_completa`, `validar_oes_cantidad`.

---

### F2.4 — Checklist F2

1. **Proposito**: Validacion de calidad de Fase 2 completa.
2. **Inputs del usuario**: 6 checkboxes Si/No:
   - Solucion aborda causas?
   - OEs son resultados (no actividades)?
   - OEs cubren todas las causas?
   - VD coherente con problema?
   - VIs coherentes con OEs?
   - Medibilidad definida?
3. **Consultas IA**: `PROMPT_CHECKLIST_F2` — valida coherencia automatica.
4. **Output**: 6 campos `check_f2_*` (Optional[bool]), `validado_solucion`, `validado_objetivos`, `validado_variables` (bool). Flag: `fase2_completa`.
5. **Transferencia**: Gate de acceso a Fase 3.
6. **Dependencias previas**: Todos los campos F2.
7. **Tipo visual actual**: Wizard (StepIndicator 4/4) + items checklist con radio Si/No.

---

### F3.1 — Matriz de Consistencia

1. **Proposito**: Generar matriz de consistencia logica (pregunta de investigacion, hipotesis, variables, indicadores).
2. **Inputs del usuario**: Boton "Generar Matriz con IA" (generacion bajo demanda).
3. **Consultas IA**: `FASE3_MATRIZ_PROMPT` — genera pregunta de investigacion (transformacion interrogativa del OG, misma metrica/direccion/medios/contexto), subpreguntas desde OEs, esquema de variables (VD, VI, mediadoras, control), hipotesis, matriz con indicadores/tecnicas/fuentes.
4. **Output**: `fase3_resultado_json` (JSON dict: pregunta_investigacion, variables_schema, hipotesis[], matriz). Flag: `fase3_completa`.
5. **Transferencia**: Alimenta coherencia de F4+ y referencia para documento final F11.
6. **Dependencias previas**: `problema_ampliado`, `causa_d1-d5`, `causa_e1-e5`, `solucion_final_texto`, `og_final`, `oes_finales`, `vd_nombre`, `variables_independientes`.
7. **Tipo visual actual**: Panel contexto (read-only) + boton "Generar con IA" + CTkTextbox grande monoespaciado (resultado) + boton "Confirmar y Completar".

---

### F4.1 — Corpus Antecedentes (Estrategia de Busqueda)

1. **Proposito**: Generar ecuaciones de busqueda bibliografica para corpus academico.
2. **Inputs del usuario**: Pais de referencia (dropdown), boton "Generar Estrategia".
3. **Consultas IA**: `FASE4_ANTECEDENTES_PROMPT` — genera ecuaciones de busqueda en espanol e ingles. Combinaciones VD+VI simples, dobles, triples, cuadruples. Capa de evidencia obligatoria ("evaluacion de impacto" OR "field trial"...). Output formato YAML.
4. **Output**: `pais` (str), `fase4_antecedentes_json` (JSON dict: variables, keywords, sinonimos, combinaciones, queries). Flag: `fase4_1_completa`.
5. **Transferencia**: F4.2 usa queries para descarga automatica de PDFs.
6. **Dependencias previas**: `solucion_final_texto`, `problema_ampliado`, `variables_independientes`.
7. **Tipo visual actual**: CTkComboBox (pais) + CTkTextbox (resultado) + boton IA + panel fuentes recomendadas.

---

### F4.2 — Descarga Automatica de PDFs

1. **Proposito**: Descargar PDFs academicos automaticamente desde APIs gratuitas.
2. **Inputs del usuario**: Boton "Seleccionar carpeta destino", boton "Iniciar descarga de PDFs", boton cancelar.
3. **Consultas IA**: **Ninguna**. Servicio `corpus_downloader_service.py` usa APIs: Semantic Scholar, OpenAlex, CORE, Unpaywall. Descarga con urllib (stdlib).
4. **Output**: `fase4_corpus_dir` (path absoluto), `fase4_corpus_manifest_json` (JSON list de metadatos PDF: titulo, autor, URL, fecha), `fase4_descarga_stats_json` (JSON: encontrados, descargados, fallidos). Flag: `fase4_2_completa`.
5. **Transferencia**: F4.3 lee el corpus descargado para ranking.
6. **Dependencias previas**: `fase4_antecedentes_json` (queries de F4.1).
7. **Tipo visual actual**: Panel resumen (read-only: ecuaciones, carpetas, fuentes) + botones accion + ProgressBar + CTkTextbox log (fondo oscuro, monoespaciado) + boton cancelar.

---

### F4.3 — Ranking Top-5

1. **Proposito**: Rankear PDFs descargados y seleccionar top-5 por Variable Independiente.
2. **Inputs del usuario**: Cards de ideas por VI, checkboxes de seleccion, botones editar/excluir, input manual de ideas.
3. **Consultas IA**: **No usa LLM directamente**. Servicio `fase43_ranking_service.py` usa embeddings OpenAI (cacheados localmente) + similitud semantica vs OG y cada OE. Re-ranking con "EU funding fit" score.
4. **Output**: Selecciones en `fase4_descarga_stats_json` bajo clave `"fase4_3": {"selecciones_vi": {...}}` (dict VI→lista de 5 IDs). Ranking CSV/JSON. Carpetas organizadas de PDFs. Flag: `fase4_3_completa`.
5. **Transferencia**: F4.4 usa acciones seleccionadas por VI. F4.5-F4.7 heredan las intervenciones.
6. **Dependencias previas**: `fase4_corpus_manifest_json`, `og_final`, `oes_finales`.
7. **Tipo visual actual**: Grid scrollable de secciones por VI, cada una con cards interactivas (fondo verde=seleccionado, blanco=normal, gris=excluido), badges de ranking, boton "Generar Ideas con IA" global, input manual.

---

### F4.4 — Indicadores de Ejecucion

1. **Proposito**: Definir indicadores de ejecucion (proceso/output, NO impacto) por accion por VI.
2. **Inputs del usuario**: Campos editables por indicador: nombre, definicion, unidad, formula, frecuencia, procedimiento (3-7 pasos), materiales, fuentes verificacion, alineacion. Boton "Generar con IA" por accion.
3. **Consultas IA**: `FASE44_INDICADORES_PROMPT` (con fallback deterministico). Genera exactamente 1 indicador de ejecucion por accion. Meta=null (pendiente). Salida JSON array.
4. **Output**: `fase4_4_resultado_json` (JSON dict: {"indicadores": [...]}). Flag: `fase4_4_completa`.
5. **Transferencia**: F4.5 referencia indicadores para sustento. F7 usa indicadores en marco logico oficial.
6. **Dependencias previas**: `oes_finales`, `variables_independientes`, selecciones F4.3.
7. **Tipo visual actual**: Secciones anidadas por VI (barra color), luego por accion. Filas de campos editables (label + entry/textarea). Boton IA por accion. Boton "Confirmar y Completar F4.4".

---

### F4.5 — Sustento Tecnico

1. **Proposito**: Generar informe academico-tecnico de sustento por cada accion.
2. **Inputs del usuario**: Textboxes editables por accion por VI. Botones "Generar todos (plantilla)" y "Generar con IA (individual)".
3. **Consultas IA**: `FASE45_SUSTENTO_PROMPT` (fallback deterministico). System prompt override: `_SYSTEM_PROMPT_F45` (permite soluciones, Markdown, intervenciones). **max_tokens=16000** (modo texto, NO JSON). 8 secciones obligatorias: identificacion, fundamento teorico-empirico (3-5 estudios min), diseno implementacion (5+ actividades), sistema M&E, presupuesto preliminar (EUR con costos referencia citados), integracion marco logico, tabla evidencia/verificacion, bibliografia (8+ refs APA 7). Min 200 palabras/seccion.
4. **Output**: `fase4_5_resultado_json` (JSON dict: {"sustentos": [...]}). Flag: `fase4_5_completa`.
5. **Transferencia**: F4.6 usa acciones detalladas para costear. F5+ referencia justificaciones.
6. **Dependencias previas**: `fase4_4_resultado_json`, `oes_finales`, `variables_independientes`, costos referencia Bolivia.
7. **Tipo visual actual**: Secciones por VI (barra color dinamico), sub-secciones por accion, CTkTextbox grande editable por accion, botones IA globales e individuales.

---

### F4.6 — Costos Unitarios de Acciones

1. **Proposito**: Definir costos unitarios detallados para cada accion.
2. **Inputs del usuario**: Filas de items costo (concepto, cantidad, precio unitario, total), boton "Recalcular EUR", boton "Generar con IA".
3. **Consultas IA**: `FASE46_PRESUPUESTO_PROMPT` (fallback deterministico). System prompt: `_SYSTEM_PROMPT_F46` (JSON estricto). Genera presupuesto detallado con partidas: qty x unit_cost, Gantt (LB 10%, IMP 80%, MF 10%), flujo caja mensual. **OBLIGATORIO**: costos referencia reales Bolivia, conversion BOB→EUR (7.85), costeo bottom-up, categorias (Personal, Materiales, Equipamiento, Logistica, M&E), contingencia 10%.
4. **Output**: `fase4_6_costos_unitarios_json` (JSON dict: accion→partidas). Flag: `fase4_6_completa`.
5. **Transferencia**: F4.7 agrega, F5.3 consolida con costos transversales.
6. **Dependencias previas**: `fase4_5_resultado_json`, costos referencia Bolivia (`costos_bolivia.json`).
7. **Tipo visual actual**: Cards por accion con filas editables (label + entry pairs), campos moneda, boton IA, boton recalcular.

---

### F4.7 — Presupuesto de Acciones

1. **Proposito**: Agregar y consolidar presupuesto de todas las acciones.
2. **Inputs del usuario**: Revision/ajuste manual de agregados.
3. **Consultas IA**: Calculo automatico (Unit Cost x Quantity). Flags presupuesto excedido o desbalances.
4. **Output**: `fase4_6_resultado_json` (JSON dict: presupuesto_y_planificacion). Flags: `fase4_7_completa`, `fase4_completa`.
5. **Transferencia**: F5.3 lee total como base para presupuesto integral.
6. **Dependencias previas**: `fase4_6_costos_unitarios_json`, `fase4_5_resultado_json`.
7. **Tipo visual actual**: Tabla/cards resumen con totales agregados por accion, boton "Confirmar y Completar F4.7".

---

### F5.1 — Logframe UE

1. **Proposito**: Generar Matriz de Marco Logico formato UE/PCM (4 niveles).
2. **Inputs del usuario**: Boton "Generar Logframe con IA".
3. **Consultas IA**: `FASE5_LOGFRAME_PROMPT`. Matriz 4 niveles: OBJETIVO_GENERAL (contribuye a cambio macro), OBJETIVO_ESPECIFICO (beneficio directo), RESULTADOS (1 por OE, tangibles), ACTIVIDADES (numeradas 1.1, 1.2..., medios/costos en vez de indicadores). Columnas: Logica | Indicadores QQTT | Fuentes | Supuestos.
4. **Output**: `fase5_resultado_json` (JSON dict: {"logframe": [...], "validacion_logica": "..."}). Flag: `fase5_completa` (parcial).
5. **Transferencia**: F5.2 detalla actividades. F7 usa como base para marco oficial.
6. **Dependencias previas**: `og_final`, `oes_finales`, `fase4_5_resultado_json`.
7. **Tipo visual actual**: Panel contexto (OG, OEs, VIs read-only) + boton IA + CTkTextbox monoespaciado grande (resultado tabla) + boton confirmar.

---

### F5.2 — Matriz de Actividades

1. **Proposito**: Detallar cronograma de actividades alineado a formato Activity Schedule UE.
2. **Inputs del usuario**: Boton "Generar Matriz de Actividades con IA", edicion manual.
3. **Consultas IA**: `FASE52_ACTIVIDADES_PROMPT`. Resultado→Actividades (1.1, 1.2, 2.1...), sub-actividades opcionales. Columnas: codigo, descripcion, medios_recursos, costes_estimados, cronograma, duracion, responsable, precondiciones, indicador_verificacion. **CRITICO**: incluir 100% acciones de F4.3 (NO fusionar/consolidar).
4. **Output**: `fase5_2_resultado_json` (JSON dict: {"actividades": [...], "resumen_cronograma": {...}, "resumen_costes": {...}}). Flag: `fase5_2_completa`.
5. **Transferencia**: F5.3 usa costes. F7 y F8.2 (Gantt) referencian actividades.
6. **Dependencias previas**: `fase5_resultado_json`, `fase4_5_resultado_json`, `fase4_6_costos_unitarios_json`.
7. **Tipo visual actual**: Label contexto (read-only) + boton IA + CTkTextbox monoespaciado (resultado) + boton confirmar.

---

### F5.3 — Costos Unitarios del Proyecto (Integral)

1. **Proposito**: Definir costos integrales incluyendo transversales e imprevistos.
2. **Inputs del usuario**: Tabla/filas editables de costos por linea presupuestaria, % contingencia, tipo cambio.
3. **Consultas IA**: `FASE53_PRESUPUESTO_PROMPT`. Consolida F4.6 + anade: personal (coordinador, tecnicos, evaluadores, admin), mediciones LB (M1-M2) y MF (M22-M24) por OE, admin, coordinacion, M&E, costos indirectos, contingencia. Categorias obligatorias: personal_tecnico, personal_administrativo, materiales_insumos, equipamiento, logistica_transporte, mediciones_evaluacion, costes_indirectos, contingencia. **COHERENCIA**: Total F5.3 >= Total F4.6. **Contingencia 5% solo de transversales** (acciones directas ya tienen 10%).
4. **Output**: `fase5_3_costos_unitarios_json` (JSON dict: presupuesto total + por_resultado + por_categoria, partidas[], gantt[], flujo_caja[], contrataciones[], adquisiciones[]). Flag: `fase5_3_completa`.
5. **Transferencia**: F5.4 consolida presupuesto final. F8.1 genera A.3 desde esto.
6. **Dependencias previas**: `fase4_6_costos_unitarios_json`, `fase5_2_resultado_json`, costos referencia Bolivia.
7. **Tipo visual actual**: Formulario con filas editables de costos, campos porcentaje, campos moneda, boton IA, boton confirmar.

---

### F5.4 — Presupuesto Integral

1. **Proposito**: Calcular y presentar presupuesto total del proyecto (Directo + Transversal + Contingencia).
2. **Inputs del usuario**: Revision/ajuste manual.
3. **Consultas IA**: Calculo automatico. Validacion contra limites EU (de EU.3 lineamientos).
4. **Output**: `fase5_3_resultado_json` (JSON dict: presupuesto integral). Flags: `fase5_4_completa`, `fase5_completa`.
5. **Transferencia**: F8 usa como fuente principal del presupuesto oficial.
6. **Dependencias previas**: `fase5_3_costos_unitarios_json`.
7. **Tipo visual actual**: Cards resumen con cifras agregadas, tabla totales, boton confirmar.

---

### F6.1 — Matriz de Operacionalizacion

1. **Proposito**: Crear matriz detallada de operacionalizacion de VD y VIs (como se mediran).
2. **Inputs del usuario**: Boton "Generar Matriz con IA".
3. **Consultas IA**: `FASE6_OPERACIONALIZACION_PROMPT`. Por cada variable: definicion conceptual, definicion operacional, dimension, indicador (con unidad), metodo medicion, instrumento recoleccion, frecuencia (LB/monitoreo/MF), fuente datos, responsable. **Prohibido**: opiniones, percepciones no estructuradas (solo cuantitativo).
4. **Output**: `fase6_resultado_json` (JSON dict: {"matriz_operacionalizacion": [...], "evaluacion_impacto": "..."}). Flag: `fase6_completa`.
5. **Transferencia**: F7 referencia para indicadores en marco logico oficial. F11 incluye en documento.
6. **Dependencias previas**: `vd_nombre`, `vd_definicion`, `variables_independientes`, `fase4_4_resultado_json`.
7. **Tipo visual actual**: Panel contexto (VD, VIs, OG read-only) + boton IA + CTkTextbox monoespaciado (resultado) + boton confirmar.

---

### F7.1 — Marco Logico Oficial A.2

1. **Proposito**: Generar Excel oficial A.2 de Marco Logico para la solicitud EU.
2. **Inputs del usuario**: Boton "Generar Excel A.2", edicion manual.
3. **Consultas IA**: `FASE7_MARCO_LOGICO_PROMPT`. Plantilla oficial EU con 2 tablas:
   - Tabla 1 (Logframe): 8 columnas (Resultados | Cadena Resultados | Indicador | Valor Base | Objetivo | Valor Final | Fuente | Supuestos). Niveles: impacto/efectos/productos.
   - Tabla 2 (Actividades): Productos | Actividades | Insumos/Importes | Supuestos.
   - Usa indicadores de F4.4, costos de F4.6 + F5.2.
4. **Output**: `fase7_resultado_json` (JSON dict: marco_logico + matriz_actividades). Flag: `fase7_completa`. Exporta a Excel .xlsx via openpyxl.
5. **Transferencia**: F8 referencia. F11 incluye en documento final.
6. **Dependencias previas**: `fase5_resultado_json`, `fase5_2_resultado_json`, `fase4_4_resultado_json`, `fase4_6_costos_unitarios_json`.
7. **Tipo visual actual**: Excel builder + CTkTextbox preview + boton "Descargar Excel A.2" + boton confirmar. Servicio: `fase7_docgen_service.py` (2088 LOC).

---

### F8.1 — Presupuesto A.3

1. **Proposito**: Generar presupuesto oficial EU formato A.3.
2. **Inputs del usuario**: Botones "Cargar datos", "Generar con IA", edicion manual de items.
3. **Consultas IA**: `FASE8_PRESUPUESTO_PROMPT`. Reglas EU detalladas: descripcion con DETALLE, qty + valor unitario, redondeo centimo, personal parcial (% junto a qty), dietas con PAIS, equipamiento separar compra/alquiler, servicios NO suma alzada, indirectos <=7%, contingencia <=5%, comunicacion/visibilidad presupuestados.
4. **Output**: `fase8_presupuesto_json` (JSON dict: actividades[] con categoria/descripcion/unidad/cantidad/coste_unitario/total). Flag: `fase8_1_completa`.
5. **Transferencia**: Alimenta documento final F11.
6. **Dependencias previas**: `fase5_3_costos_unitarios_json`, `fase5_2_resultado_json`.
7. **Tipo visual actual**: Botones accion + CTkTextbox log (fondo oscuro #1A1A2E) + campos editables + mensajes validacion.

---

### F8.2 — Gantt

1. **Proposito**: Generar cronograma Gantt del proyecto.
2. **Inputs del usuario**: Botones "Cargar datos", "Generar con IA", ajustes manuales.
3. **Consultas IA**: `FASE8_GANTT_PROMPT`. Duracion en MESES, respeta limites convocatoria. Meses 1-3: prep/LB. Ultimos 2-3: eval final + cierre. Incluye transversales: gestion proyecto, M&E, visibilidad.
4. **Output**: `fase8_gantt_json` (JSON dict: duracion_meses + actividades[] con codigo/resultado/mes_inicio/mes_fin/cronograma[]/coste). Flag: `fase8_2_completa`.
5. **Transferencia**: Alimenta documento final F11.
6. **Dependencias previas**: `fase5_2_resultado_json`.
7. **Tipo visual actual**: Similar a F8.1 — botones + log + datos Gantt.

---

### F8.3 — RRHH

1. **Proposito**: Definir tabla de recursos humanos con costos.
2. **Inputs del usuario**: Botones "Cargar datos", "Generar con IA", edicion manual.
3. **Consultas IA**: `FASE8_RRHH_PROMPT`. Usa costos referencia reales (personal tecnico/administrativo de tabla Bolivia). Conversion BOB→EUR con tasa oficial.
4. **Output**: `fase8_rrhh_json` (JSON dict: roles[] con rol/perfil/dedicacion_jornadas_mes/meses/coste_mensual_eur/total_eur/referencia_costo). Flags: `fase8_3_completa`, `fase8_completa`.
5. **Transferencia**: Alimenta documento final F11.
6. **Dependencias previas**: `fase5_2_resultado_json`, `fase8_presupuesto_json`, costos referencia Bolivia.
7. **Tipo visual actual**: Botones + log + tabla RRHH editable.

---

### F9.1 — Ficha Legal A.4

1. **Proposito**: Generar formulario A.4 (ficha entidad legal privada).
2. **Inputs del usuario**: Campos auto-poblados desde ONG.2/ONG.3, edicion manual: razon social, NIF/NIT, forma juridica, fecha constitucion, domicilio, representante, cargo, descripcion, sectores, paises, contacto.
3. **Consultas IA**: `FASE9_FICHA_LEGAL_PROMPT`. Campos de identidad marcados "(pendiente — completar manualmente)". Campos descriptivos generados coherentes con contexto proyecto. **NUNCA inventa nombres/numeros**.
4. **Output**: `fase9_resultado_json` (JSON dict: formulario A.4 completo). Flag: `fase9_completa`.
5. **Transferencia**: F11 incluye en paquete de solicitud.
6. **Dependencias previas**: `ong_datos_json`, `ong_fuente_texto`.
7. **Tipo visual actual**: Formulario scrollable con CTkEntry + labels + boton "Cargar datos previos" + boton IA + boton confirmar.

---

### F10.1 — Ficha Financiera A.5

1. **Proposito**: Generar formulario A.5 (ficha capacidad financiera).
2. **Inputs del usuario**: Tabla de indicadores financieros: presupuesto anual (EUR), financiacion publica/privada/propia (%), personal remunerado, voluntarios, experiencia internacional, paises experiencia, auditoria externa.
3. **Consultas IA**: `FASE10_FICHA_FINANCIERA_PROMPT`. Pre-rellena con valores plausibles (ONG debe verificar).
4. **Output**: `fase10_resultado_json` (JSON dict: indicadores financieros). Flag: `fase10_completa`.
5. **Transferencia**: F11 incluye en paquete de solicitud.
6. **Dependencias previas**: `ong_datos_json` (presupuesto/empleados).
7. **Tipo visual actual**: Formulario scrollable con CTkEntry + campos numericos + boton "Cargar datos previos" + boton IA + boton confirmar.

---

### F11.1 — Documento Interno (Tesis)

1. **Proposito**: Generar documento interno tipo tesis con toda la formulacion del proyecto.
2. **Inputs del usuario**: Autor, director, institucion, idioma (espanol/ingles), boton "Cargar archivo DOCX existente".
3. **Consultas IA**: Generacion narrativa por seccion via `call_text()` (Markdown). Secciones: Introduccion, Planteamiento del Problema, Marco Teorico (F4), Solucion y Objetivos, Marco Logico y Variables, Presupuesto y Plan de Implementacion, Conclusiones. Servicio: `fase11_tesis_service.py` (1885 LOC) + `fase11_docgen_service.py` (3477 LOC).
4. **Output**: `tesis_autor`, `tesis_director`, `tesis_institucion`, `tesis_idioma` (str). `tesis_docx_path` (path a .docx generado). `fase11_1_resultado_json` (metadata). Flag: `fase11_1_completa`.
5. **Transferencia**: Documento standalone. F11.2 y F11.3 son complementarios.
6. **Dependencias previas**: **Todas las fases F0-F10** (lee datos reales de cada una).
7. **Tipo visual actual**: Campos texto (autor, director, institucion) + CTkComboBox (idioma) + FileDialog + secciones con CTkTextbox editable por seccion + boton "Ayuda IA - Esta seccion" por seccion + boton "Generar DOCX A.1" global.

---

### F11.2 — Documento Parte 2 (Documento Completo)

1. **Proposito**: Generar documento completo de solicitud (paquete completo para EU).
2. **Inputs del usuario**: Boton "Generar Documento Completo", edicion manual por seccion.
3. **Consultas IA**: Generacion narrativa profesional. Integra todas las matrices, tablas, figuras. Formato EU compliance.
4. **Output**: `fase11_2_resultado_json` (metadata + contenido). Flag: `fase11_2_completa`. Exportable DOCX/PDF.
5. **Transferencia**: Complementa F11.1 y F11.3.
6. **Dependencias previas**: **Todas las fases F0-F10**.
7. **Tipo visual actual**: Secciones stacked de CTkTextbox editables + boton IA por seccion + boton generacion global.

---

### F11.3 — Documento Parte 1 (Sintesis)

1. **Proposito**: Generar documento de sintesis/resumen ejecutivo (10-15 paginas).
2. **Inputs del usuario**: Boton "Generar Documento Sintesis", edicion manual.
3. **Consultas IA**: Condensa proyecto completo. Destaca metricas clave e impacto esperado.
4. **Output**: `fase11_resultado_json` (JSON dict: contenido sintesis). Flags: `fase11_3_completa`, `fase11_completa`.
5. **Transferencia**: Ultimo entregable del pipeline.
6. **Dependencias previas**: **Todas las fases F0-F10**.
7. **Tipo visual actual**: CTkTextbox + boton IA + boton generacion.

---

## PANTALLAS AUXILIARES

### Home

- **Proposito**: Gestion de casos (crear, abrir, duplicar, eliminar).
- **Inputs**: Nombre caso (dialog), seleccion caso existente.
- **Output**: Crea/carga CasoModel.
- **Visual**: Cards scrollables con botones "Abrir", "Duplicar", "Eliminar" + boton "Nuevo Caso".

### Config

- **Proposito**: Configurar proveedor LLM y API key.
- **Inputs**: Provider dropdown (openai/anthropic), API Key (masked), modelo, boton probar conexion.
- **Output**: Settings persistidos en `~/.formulador/config/settings.json` + keyring.
- **Visual**: Formulario con OptionMenu + Entry + botones.

### Resumen F0 / Resumen F1

- **Proposito**: Revision read-only de datos antes de pasar a siguiente fase.
- **Visual**: Cards con labels read-only + botones "Editar Fase N" / "Continuar a Fase N+1".

---

## RESUMEN DE SERVICIOS EXISTENTES

| Servicio | Archivo | LOC | Usa IA? | Funcion |
|----------|---------|-----|---------|---------|
| LLMService | `llm_service.py` | ~300 | Si (wrapper) | Interfaz unificada OpenAI/Anthropic. `call_and_parse()`, `call_text()`. JSON retry, cancellation. |
| CasoService | `caso_service.py` | ~400 | No | CRUD de casos, tracking estado, invalidacion en cascada. |
| ExportService | `export_service.py` | 1405 | No | Export a JSON detallado o Markdown legible. |
| CorpusDownloader | `corpus_downloader_service.py` | 3468 | No | Descarga PDFs via APIs academicas (Semantic Scholar, OpenAlex, CORE, Unpaywall). |
| Fase11DocGen | `fase11_docgen_service.py` | 3477 | Si | Generacion narrativa documento solicitud completo. |
| Fase11Tesis | `fase11_tesis_service.py` | 1885 | Si | Generacion documento tesis. |
| Fase7DocGen | `fase7_docgen_service.py` | 2088 | Si | Generacion Excel A.2 Marco Logico oficial. |
| Fase43Ranking | `fase43_ranking_service.py` | 1908 | Embeddings | Ranking semantico de PDFs. CLI standalone. |
| Fase53Presupuesto | `fase53_presupuesto_service.py` | 2276 | Si | Presupuesto integral con costos transversales. |
| Fase44Indicadores | `fase44_indicadores_service.py` | ~500 | Si | Indicadores ejecucion (fallback deterministico). |
| Fase45Sustento | `fase45_sustento_service.py` | ~600 | Si | Informe sustento tecnico Markdown. |
| Fase46Presupuesto | `fase46_presupuesto_service.py` | ~500 | Si | Costos unitarios por accion. |
| EUContext | `eu_context.py` | ~200 | No | Formatea condiciones EU para inyectar en prompts. |
| CostosBolivia | `costos_bolivia_service.py` | ~300 | No | Costos referencia Bolivia (BOB con conversion EUR). |

---

## RESUMEN DE PROMPTS EXISTENTES

| Archivo | Prompts | System Prompt |
|---------|---------|---------------|
| `_common.py` | — | `SYSTEM_PROMPT` (prohibe soluciones, max 15 palabras, solo JSON) |
| `_fase0.py` | (no listado, usa common) | — |
| `_fase1.py` | `PROMPT_REFINAR_PROBLEMA`, `PROMPT_PROBLEMA_AMPLIADO`, `PROMPT_OP_PASO1-6`, `PROMPT_CAUSAS_DIRECTAS`, `PROMPT_CAUSAS_ESTRUCTURALES`, `PROMPT_CONSECUENCIAS_DIRECTAS`, `PROMPT_CONSECUENCIAS_SISTEMICAS`, `PROMPT_CHECKLIST` | `SYSTEM_PROMPT` |
| `_fase2.py` | `PROMPT_SOLUCION_PROPONER`, `PROMPT_SOLUCION_MEJORADA`, `PROMPT_F2_JUSTIFICACION_SOLUCION`, `PROMPT_ANALIZAR_TRAZABILIDAD_SOLUCION`, `PROMPT_OBJETIVOS_PROPONER`, `PROMPT_OBJETIVOS_MEJORAR`, `PROMPT_F2_OG_FORMULAR`, `PROMPT_F2_OES_FORMULAR`, `PROMPT_F2_OG_REFINAR`, `PROMPT_F2_JUSTIFICACION_OBJ`, `PROMPT_VARIABLES`, `PROMPT_CHECKLIST_F2` | `SYSTEM_PROMPT_FASE2` |
| `_fase3.py` | `FASE3_MATRIZ_PROMPT` | `SYSTEM_PROMPT` |
| `_fase4.py` | `FASE4_ANTECEDENTES_PROMPT`, `FASE44_INDICADORES_PROMPT`, `FASE45_SUSTENTO_PROMPT`, `FASE46_PRESUPUESTO_PROMPT` | `_SYSTEM_PROMPT_F45`, `_SYSTEM_PROMPT_F46` |
| `_fase5.py` | `FASE5_LOGFRAME_PROMPT`, `FASE52_ACTIVIDADES_PROMPT`, `FASE53_PRESUPUESTO_PROMPT` | (usa common) |
| `_fase6.py` | `FASE6_OPERACIONALIZACION_PROMPT` | (usa common) |
| `_fase7_11.py` | `FASE7_MARCO_LOGICO_PROMPT`, `FASE8_PRESUPUESTO_PROMPT`, `FASE8_GANTT_PROMPT`, `FASE8_RRHH_PROMPT`, `FASE9_FICHA_LEGAL_PROMPT`, `FASE10_FICHA_FINANCIERA_PROMPT` | (usa common) |

---

## MODELO DE DATOS ACTUAL (CasoModel)

**Total campos**: ~231 campos en un solo dataclass.
**Patron de almacenamiento**: Todos los datos complejos (listas, dicts) serializados como JSON strings en columnas TEXT de SQLite.
**Persistencia**: SQLite3 con WAL mode, 3 tablas (casos, historial, prompts_log).
**Migracion automatica**: Compara campos del dataclass con columnas existentes y anade columnas faltantes via ALTER TABLE.

---

## UI_TYPE INFERIDO POR SUBFASE (para mapear al UI_TYPE_MAP V2)

| Subfase | Tipo visual actual | ui_type sugerido V2 |
|---------|-------------------|---------------------|
| EU.1 | Textarea + file load + IA scraping | `form` |
| EU.2 | Formulario multi-campo | `form` |
| EU.3 | Formulario + DynamicList | `form` |
| ONG.1 | Textarea + file load + IA scraping | `form` |
| ONG.2 | Formulario multi-campo | `form` |
| ONG.3 | Formulario multi-campo | `form` |
| F0.1 | Wizard + dropdowns + TextField | `form` |
| F0.2 | Wizard + TextField multilinea | `form` |
| F0.3 | Wizard + TextField + TextBox | `form` |
| F0.4 | Wizard 6 pasos secuenciales | `form` (multi-step) |
| F1.1 | 5 EntryFields + contexto + IA | `form` (list-of-5) |
| F1.2 | 5 EntryFields + contexto + IA | `form` (list-of-5) |
| F1.3 | 5 EntryFields + contexto + IA | `form` (list-of-5) |
| F1.4 | 5 EntryFields + contexto + IA | `form` (list-of-5) |
| F1.5 | 5 checkboxes Si/No | `form` (checklist) |
| F2.1 | ComparisonPanel + radio select | `mixed_form_table` (*) |
| F2.2 | ComparisonPanel + DynamicList + TraceabilityPanel | `mixed_form_table` (*) |
| F2.3 | VariableCards dinamicas | `form` (card-list) |
| F2.4 | 6 checkboxes Si/No | `form` (checklist) |
| F3.1 | Boton IA + Textbox resultado | `form` (display-matrix) |
| F4.1 | Dropdown + Textbox resultado | `form` |
| F4.2 | Botones + ProgressBar + log | `form` (progress) |
| F4.3 | Grid de cards seleccionables por VI | `mixed_form_table` (*) |
| F4.4 | Secciones anidadas VI→accion→campos | `table` (nested-editable) |
| F4.5 | Textboxes editables por accion | `form` (text-sections) |
| F4.6 | Filas costo editables por accion | `grid` (*) |
| F4.7 | Tabla resumen agregado | `grid` (*) |
| F5.1 | Boton IA + Textbox resultado | `form` (display-matrix) |
| F5.2 | Boton IA + Textbox resultado | `form` (display-matrix) |
| F5.3 | Filas costo editables | `grid` (*) |
| F5.4 | Tabla resumen agregado | `grid` (*) |
| F6.1 | Boton IA + Textbox resultado | `table` (display-matrix) |
| F7.1 | Excel builder + export | `grid` (excel-export) |
| F8.1 | Botones + log + campos editables | `grid` (*) |
| F8.2 | Botones + log + Gantt | `grid` (*) |
| F8.3 | Botones + log + tabla RRHH | `table` (*) |
| F9.1 | Formulario multi-campo | `form` |
| F10.1 | Formulario multi-campo | `form` |
| F11.1 | Secciones textbox + IA por seccion | `form` (document-sections) |
| F11.2 | Secciones textbox + IA por seccion | `form` (document-sections) |
| F11.3 | Secciones textbox + IA por seccion | `form` (document-sections) |

> (*) Subfases no listadas explicitamente en UI_TYPE_MAP de las instrucciones V2.
> Requiere aprobacion antes de asignar ui_type definitivo.

---

## WIDGETS/COMPONENTES REUTILIZABLES ACTUALES

| Componente | Archivo | Uso |
|-----------|---------|-----|
| StepIndicator | `ui/components/step_indicator.py` | Wizard multi-paso (F0, F1, F2) |
| TextField | `ui/components/text_field.py` | Texto multilinea con guia y alertas |
| EntryField | `ui/components/text_field.py` | Texto una linea con numeracion |
| ComparisonPanel | `ui/components/comparison_panel.py` | Humano vs IA side-by-side (F2) |
| DynamicList | `ui/components/dynamic_list.py` | Lista numerada add/remove (F2.2) |
| TraceabilityPanel | `ui/components/traceability_panel.py` | Grid checkboxes OE→causas (F2.2) |
| VariableCard | `ui/components/variable_card.py` | Card estructurada para VIs (F2.3) |
| LLMCallMixin | `ui/mixins/llm_call_mixin.py` | Threading + UI callbacks para llamadas LLM |

---

## REGLAS DE NEGOCIO CRITICAS

1. **Prohibicion de soluciones en F0-F1**: Palabras prohibidas (14): implementar, construir, capacitar, dotar, "falta de", "ausencia de", etc.
2. **OEs son RESULTADOS, no actividades**: Validador detecta verbos de actividad (implementar, realizar, construir, ejecutar).
3. **Minimo 5 items**: Causas directas, estructurales, consecuencias directas, sistemicas.
4. **Minimo 3-5 OEs**: No vacios.
5. **Costeo bottom-up**: Presupuesto = suma de partidas. NUNCA inflado para alcanzar target.
6. **Costos referencia reales Bolivia**: Obligatorios en F4.5, F4.6, F5.3, F8. Conversion BOB→EUR (tasa ~7.85).
7. **100% acciones incluidas**: F5.2 y F7 DEBEN incluir todas las acciones de F4.3 (no fusionar).
8. **Coherencia F5.3 >= F4.6**: Presupuesto integral >= presupuesto acciones directas.
9. **Contingencia no doble**: F5.3 aplica 5% solo sobre transversales (acciones directas ya tienen 10%).
10. **F7 usa indicadores F4.4**: No inventa nuevos.
11. **F9 nunca inventa datos identidad**: Marca como "(pendiente)".
12. **F11 no regenera datos**: Lee artefactos reales existentes.

---

> **ESTADO**: MAPA COMPLETO. Esperando aprobacion explicita para continuar con FASE A.
