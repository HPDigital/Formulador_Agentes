# RAG diferenciado por seccion - Tabla completa

## Como usar esta referencia

Al crear una plantilla, consulta esta tabla para asignar los bloques RAG 
correctos a cada seccion. NUNCA copies el mismo bloque para multiples secciones.

## Convencion

- **E1** = RAG_ETAPA_1_FILTRO (keywords de categoria)
- **E2** = RAG_ETAPA_2_SELECCION (campos exactos de memoria)

---

## PRELIMINARES

### Presentacion
- E1: `identificacion_proyecto | organizacion_ejecutora | datos_basicos`
- E2: `Nombre legal de la organizacion | Pais de ejecucion | Region de ejecucion | Duracion en meses | Presupuesto total EUR | Nombre del autor | Nombre del financiador`

### Resumen ejecutivo
- E1: `problema_central | objetivos | metodologia | resultados | sostenibilidad`
- E2: `Problema central formulado como estado negativo | Objetivo general | Objetivos especificos | Zona geografica exacta | Beneficiarios directos con cifras | Resultados esperados con indicadores | Justificacion de sostenibilidad`

### Glosario
- E1: `terminologia | siglas | sector_tematico`
- E2: `Sector tematico principal | Instrumento de financiacion EU | ODS vinculados`

---

## CAPITULO 1 - INTRODUCCION Y ANTECEDENTES

### 1.1.1 Contexto internacional y regional
- E1: `contexto_internacional | marco_ODS | sector_tematico | pais`
- E2: `Pais de ejecucion | Sector tematico principal | ODS vinculados | Problema central con datos cuantitativos`

### 1.1.2 Situacion nacional y local
- E1: `contexto_nacional | datos_territoriales | indicadores_socioeconomicos`
- E2: `Pais de ejecucion | Zona geografica exacta | Diagnostico situacional | Poblacion total del area`

### 1.1.3 Acciones previas ONG
- E1: `experiencia_ONG | proyectos_previos | lecciones_aprendidas`
- E2: `Experiencia relevante de la organizacion | Nombre legal de la ONG | Areas tematicas de trabajo`

### 1.2.1 Descripcion del problema central
- E1: `problema_central | causas_directas | causas_estructurales | consecuencias`
- E2: `Problema central como estado negativo | Version ampliada con datos cuantitativos | Causas directas (5) | Causas estructurales (5) | Consecuencias directas (5) | Consecuencias sistemicas (5)`

### 1.2.2 Arbol de problemas
- E1: `arbol_problemas | causas | efectos | cadena_causal`
- E2: `Causas directas del problema | Causas estructurales | Consecuencias directas | Consecuencias sistemicas`

### 1.2.3 Magnitud e impacto
- E1: `datos_cuantitativos | indicadores_problema | poblacion_afectada`
- E2: `Version ampliada con datos cuantitativos | Beneficiarios directos con cifras | Zona geografica exacta | Poblacion total del area`

### 1.3 Delimitacion del problema
- E1: `zona_intervencion | beneficiarios | delimitacion_geografica`
- E2: `Pais | Region | Zona geografica exacta | Beneficiarios directos desagregados | Beneficiarios indirectos | Porcentaje de mujeres | Criterios de seleccion`

### 1.6.3 Relevancia practica (EU)
- E1: `convocatoria_EU | instrumento_financiacion | alineacion`
- E2: `Instrumento de financiacion EU | Sectores prioritarios convocatoria | Criterios de evaluacion | Prioridades transversales | Acciones elegibles`

---

## CAPITULO 2 - OBJETIVOS

### 2.2 Objetivos especificos
- E1: `objetivos_especificos | indicadores_OE | resultados | trazabilidad`
- E2: `Objetivo general | Objetivos especificos (4) | Trazabilidad OE hacia medios directos | Resultados esperados con indicadores y metas`

### 2.3 Coherencia vertical
- E1: `marco_logico | coherencia_vertical | test_IF_THEN | supuestos`
- E2: `Matriz de marco logico completa | Test IF-THEN | Supuestos del marco logico por nivel`

---

## CAPITULOS 3-13: seguir el mismo patron

Cada seccion con E1 de categoria y E2 de campos especificos.
Consultar el SKILL.md para la tabla resumen por capitulo.

### 9.5 Presupuesto consolidado
- E1: `presupuesto | costos | financiamiento | rubros`
- E2: `Presupuesto total EUR | Presupuesto detallado por rubro | Porcentaje cofinanciamiento | Costos por categoria`

### 10.2 Matriz de riesgos
- E1: `riesgos | probabilidad | impacto | mitigacion`
- E2: `Riesgos identificados | Medidas de mitigacion | Supuestos del marco logico`

### 10.4 Analisis de sostenibilidad
- E1: `sostenibilidad | continuidad | transferencia`
- E2: `Justificacion de sostenibilidad | Justificacion economica | Justificacion ambiental`

### 11.2 Plan M&E
- E1: `plan_ME | monitoreo | evaluacion | indicadores`
- E2: `Indicadores objetivamente verificables | Fuentes de verificacion | Plan MEAL`
