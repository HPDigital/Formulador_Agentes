# SKILL MAP — Mapeo de Skills V3 a Contextos V4

Este archivo define CUÁNDO y CÓMO usar cada skill del V3 dentro del sistema V4.
Los skills se activan según el `cell_key` o `subphase_name` de la celda que se está generando.

## Cómo funciona el mapeo

Cuando el AgentOrchestrator ejecuta una celda, debe:
1. Identificar el `cell_key` de la celda
2. Buscar en esta tabla el skill V3 correspondiente
3. Inyectar el contenido del skill como contexto adicional en el prompt

## TABLA DE MAPEO

### Skills Transversales (Nuevos)

| Skill | Carpeta | Proposito | Cuando se usa |
|-------|---------|-----------|---------------|
| `Creador_de_plantillas` | Creador_de_plantillas/ | Crear, evaluar y corregir plantillas DOCX con RAG 2 etapas | Crear plantilla, evaluar plantilla, corregir plantilla, enriquecer con META tags |

### Contexto Institucional (Pre-proyecto)

| cell_content_library ID | V3 Skill | Carpeta | Cuándo se usa |
|-------------------------|----------|---------|---------------|
| `datos_ong` | `skill_ong1_fuente.md` + `skill_ong2_datos.md` + `skill_ong3_representante.md` | v3_proyecto/ | Celda de datos ONG, perfil institucional |
| `presentacion_autor` | `skill_ong3_representante.md` | v3_proyecto/ | Portada, representante legal |
| - | `skill_eu1_fuente.md` + `skill_eu2_datos.md` + `skill_eu3_lineamientos.md` | v3_proyecto/ | Celdas de convocatoria, financiador, lineamientos EU |

### Fase 0 — Delimitación

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `donde_localizacion` | `skill_f01_donde.md` | v3_proyecto/ | Delimitación geográfica |
| `quien_poblacion` | `skill_f02_quien.md` | v3_proyecto/ | Población objetivo |
| `problema_central` | `skill_f03_problema.md` | v3_proyecto/ | Problema central |
| `operacionalizacion_vdp` | `skill_f04_operacionalizacion.md` | v3_proyecto/ | Operacionalización del problema |
| `problema_ampliado` | `skill_f03_problema.md` | v3_proyecto/ | Descripción ampliada del problema |
| `delimitacion` | `agente_fase0_delimitacion.md` | v3_agentes/ | Orquestador de toda la delimitación |

### Fase 1 — Árbol de Problemas

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `causas_directas` | `skill_f11_causas_directas.md` | v3_proyecto/ | 5 causas directas |
| `causas_estructurales` | `skill_f12_causas_estructurales.md` | v3_proyecto/ | 5 causas estructurales |
| `consecuencias_directas` | `skill_f13_consecuencias_directas.md` | v3_proyecto/ | 5 consecuencias directas |
| `consecuencias_sistemicas` | `skill_f14_consecuencias_sistemicas.md` | v3_proyecto/ | 5 consecuencias sistémicas |
| - | `skill_f15_checklist_f1.md` | v3_proyecto/ | Validación post-generación del árbol |
| - | `agente_fase1_arbol.md` | v3_agentes/ | Orquestador del árbol completo |

### Fase 2 — Objetivos y Variables

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `solucion_alternativa` | `skill_f21_solucion.md` | v3_proyecto/ | Solución propuesta |
| `objetivos` | `skill_f22_objetivos.md` | v3_proyecto/ | OG y OEs |
| `variables` | `skill_f23_variables.md` | v3_proyecto/ | VD, VI, variables de control |
| `hipotesis` | `mod_hipotesis_variables.md` | v3_modulos/ | Hipótesis de investigación |
| - | `skill_f24_checklist_f2.md` | v3_proyecto/ | Validación post-generación |
| - | `agente_fase2_objetivos.md` | v3_agentes/ | Orquestador de objetivos |

### Fase 3 — Consistencia

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `matriz_consistencia` | `skill_f31_matriz_consistencia.md` | v3_proyecto/ | Matriz de consistencia lógica |
| - | `agente_fase3_consistencia.md` | v3_agentes/ | Orquestador de consistencia |

### Fase 4 — Marco Teórico

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `antecedentes_bibliograficos` | `skill_f41_antecedentes.md` | v3_proyecto/ | Estado del arte |
| `marco_teorico` | `skill_f45_sustento.md` | v3_proyecto/ | Sustento teórico |
| `indicadores` | `skill_f44_indicadores.md` | v3_proyecto/ | Indicadores de ejecución |
| `costos_unitarios` | `skill_f46_costos.md` | v3_proyecto/ | Costos por indicador |
| `sustento_tecnico` | `skill_f45_sustento.md` | v3_proyecto/ | Fundamentación técnica |
| - | `agente_fase4_marco_teorico.md` | v3_agentes/ | Orquestador del marco teórico |

### Fase 5 — Marco Lógico

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `logframe_marco_logico` | `skill_f51_logframe.md` | v3_proyecto/ | Logframe EU 4 niveles |
| `actividades` | `skill_f52_actividades.md` | v3_proyecto/ | Matriz de actividades |
| `presupuesto` (parcial) | `skill_f53_costos_integrales.md` | v3_proyecto/ | Costos integrales |
| - | `agente_fase5_marco_logico.md` | v3_agentes/ | Orquestador del marco lógico |

### Fase 6-7 — Operacionalización

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `metodologia` | `skill_f61_operacionalizacion.md` + `agente_fase6_7_operacional.md` | v3_proyecto/ + v3_agentes/ | Operacionalización de variables |
| `logframe_marco_logico` (A.2) | `skill_f71_marco_logico_oficial.md` | v3_proyecto/ | Marco Lógico formato oficial A.2 |

### Fase 8 — Planificación Operativa

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `presupuesto` | `skill_f81_presupuesto.md` | v3_proyecto/ | Presupuesto EU formato A.3 |
| `gantt_cronograma` | `skill_f82_gantt.md` | v3_proyecto/ | Cronograma Gantt |
| `rrhh_recursos_humanos` | `skill_f83_rrhh.md` | v3_proyecto/ | Recursos humanos |
| - | `agente_fase8_planificacion.md` | v3_agentes/ | Orquestador de planificación |

### Fase 9-10 — Legal y Financiero

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| `ficha_legal` | `skill_f91_ficha_legal.md` | v3_proyecto/ | Ficha legal A.4 |
| `ficha_financiera` | `skill_f101_ficha_financiera.md` | v3_proyecto/ | Ficha financiera A.5 |
| - | `agente_fase9_10_legal_fin.md` | v3_agentes/ | Orquestador legal/financiero |

### Fase 11 — Documentos Finales

| cell_content_library ID | V3 Skill | Carpeta | Cuándo |
|-------------------------|----------|---------|--------|
| (export DOCX) | `skill_f111_documentos_finales.md` | v3_proyecto/ | Pipeline de generación de documentos |
| (export DOCX) | `agente_docgen.md` + `agente_fase11_documentos.md` | v3_agentes/ | Orquestadores de DocGen |

### Capítulos del Documento (Skills de redacción por capítulo)

| Capítulo | V3 Skill | Carpeta | Cuándo |
|----------|----------|---------|--------|
| Preliminares | `skill_doc_preliminares.md` | v3_documento/ | Portada, resumen, glosario, índice |
| Cap 1 Introducción | `skill_doc_cap1_introduccion.md` | v3_documento/ | Antecedentes, problema, justificación |
| Cap 2 Marco Teórico | `skill_doc_cap2_marco_teorico.md` | v3_documento/ | Marco teórico y conceptual |
| Cap 3 Metodología | `skill_doc_cap3_metodologia.md` | v3_documento/ | Diseño metodológico |
| Cap 4 Resultados | `skill_doc_cap4_resultados.md` | v3_documento/ | Resultados esperados |
| Cap 5 Discusión | `skill_doc_cap5_discusion.md` | v3_documento/ | Discusión y análisis |
| Cap 6 Conclusiones | `skill_doc_cap6_conclusiones.md` | v3_documento/ | Conclusiones y recomendaciones |
| Referencias + Anexos | `skill_doc_referencias_anexos.md` | v3_documento/ | Bibliografía y anexos |

### Módulos Metodológicos (se activan según el diseño de investigación)

| Módulo | V3 Skill | Cuándo se activa |
|--------|----------|------------------|
| Diseño cuasi-experimental | `mod_pretest_postest.md` + `mod_control_sin_aleatorizacion.md` | Si el diseño es cuasi-experimental |
| Amenazas validez | `mod_amenazas_validez.md` | Sección de riesgos metodológicos |
| Diseño muestral | `mod_diseno_muestral.md` | Sección de población y muestra |
| Hipótesis y variables | `mod_hipotesis_variables.md` | Sección de variables |
| Instrumentos | `mod_instrumentos_recoleccion.md` | Técnicas de recolección |
| Ética | `mod_etica_consentimiento.md` | Consideraciones éticas |
| Teoría del cambio | `mod_teoria_cambio_evaluativa.md` | Teoría del cambio del proyecto |
| Triangulación | `mod_triangulacion.md` | Diseños mixtos |
| Análisis causal | `mod_analisis_causal.md` | Árbol de problemas |
| Codificación temática | `mod_codificacion_tematica.md` | Análisis cualitativo |
| Saturación teórica | `mod_saturacion_teorica.md` | Investigación cualitativa |
| Descripción densa | `mod_descripcion_densa.md` | Etnografía/fenomenología |
| Bracketing fenomenológico | `mod_bracketing_fenomenologico.md` | Enfoque fenomenológico |
| Ciclos acción-reflexión | `mod_ciclos_accion_reflexion.md` | Investigación-acción |
| Integración mixta | `mod_integracion_mixta.md` + `mod_justificacion_mezcla.md` | Diseños mixtos |
| Teoría fundamentada | `mod_teoria_fundamentada.md` | Grounded theory |

### Orquestadores Maestros

| Skill | Carpeta | Propósito |
|-------|---------|-----------|
| `AGENTE_MAESTRO.md` | v3_maestro/ | Orquestador principal de todo el proceso |
| `AUDIT_SKILLS.md` | v3_maestro/ | Auditoría y validación de skills |
| `A1_SKILL.md` | v3_maestro/ | Skill raíz / configuración inicial |
