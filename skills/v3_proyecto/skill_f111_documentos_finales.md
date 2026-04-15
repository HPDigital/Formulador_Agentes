---
name: skill-f111-documentos-finales
description: >
  Subfase F11.1/2/3 - Documentos Finales del proyecto. Genera 3 documentos: Tesis
  academica (DOCX 105,000+ palabras / 260+ paginas), Documento Completo de solicitud,
  y Sintesis ejecutiva. Lee TODAS las fases F0-F10. Prompts especializados por capitulo
  con char_budget RAG diferenciado. Genera DOCX nativo via python-docx con 130+ headings,
  65+ tablas nativas, 400+ parrafos academicos. Type: input_requerido (autor, director,
  institucion). Aplica 9 reglas de calidad documental obligatorias.
interaction_type: input_required
---

# Skill F11.1/2/3 — Documentos Finales

## 1. Proposito

Generar los metadatos, estructura y contenido para 3 documentos finales del proyecto:

1. **F11.1 — Tesis Academica** (`fase11_tesis_service.py`): Documento academico completo de tesis/maestria con estructura de 13 capitulos + anexos. Genera un DOCX nativo (python-docx) con portada, preliminares, 13 capitulos completos, referencias y 21 anexos. Cada seccion tiene su propio prompt especializado con char_budget RAG diferenciado. **DEBE producir un documento de 105,000+ palabras / 260+ paginas con 130+ headings, 65+ tablas nativas Word, y 400+ parrafos academicos de 150+ palabras.** Sigue la estructura canonica de 13 capitulos definida en la seccion 5.

2. **F11.2 — Documento Completo de Solicitud** (`fase11_docgen_service.py`): Formulario A.1 completo de solicitud UE con todas las secciones narrativas generadas por LLM con contexto RAG.

3. **F11.3 — Sintesis Ejecutiva**: Resumen condensado del proyecto.

El bloque de metadatos (V2) captura titulo, datos de autoria, palabras clave, abstract y estructura de capitulos. La generacion del DOCX se delega a servicios de exportacion que leen TODAS las fases F0-F10 del DataBus. El usuario debe completar datos de autoria (autor, director, institucion) antes de generar los documentos. Este es un bloque de tipo `input_requerido`.

**Especificaciones de volumen obligatorias (F11.1):**
- Palabras totales: 105,000+ (minimo absoluto 80,000)
- Paginas estimadas: 260+ (Times New Roman 12pt, interlineado 1.5)
- Headings totales (H1+H2+H3): 130+
- Tablas nativas Word: 65+
- Parrafos >100 palabras: 400+
- Parrafos >200 palabras: 80+
- Figuras/diagramas: 15+
- Referencias bibliograficas APA: 25+

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General definitivo del proyecto |
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central identificado |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Solucion final seleccionada |

Los servicios de generacion DOCX leen adicionalmente (via `extraer_datos_completos`):
- Todas las claves de F0 a F10 del DataBus (delimitacion, arbol de problemas, objetivos, logframe, actividades, indicadores, presupuesto, Gantt, RRHH, fichas legal/financiera, etc.).
- `Keys.PROBLEMA_AMPLIADO`, `Keys.DONDE`, `Keys.QUIEN_QUE`, `Keys.OES_FINALES`, `Keys.SOLUCION_JUSTIFICACION`
- `Keys.VDP`, `Keys.VARIABLES_INDEPENDIENTES`, `Keys.UNIDAD_MEDIDA`, `Keys.UNIDAD_ANALISIS`
- `Keys.F4_ANTECEDENTES`, `Keys.F4_SUSTENTO`, `Keys.F4_INDICADORES`
- `Keys.F5_LOGFRAME`, `Keys.F5_ACTIVIDADES`
- `Keys.F6_MATRIZ_OPERACIONALIZACION`
- `Keys.F7_MARCO_LOGICO`
- Y todas las demas claves disponibles en el bus.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F11_TESIS_METADATA` (`datos.f11.tesis_metadata`) | `dict` | Metadatos del documento final (titulo, autoria, abstract, estructura) |

## 3. Fuentes RAG

- `rag_sources = ["pcm_knowledge", "project_history"]`
- Query RAG del bloque: `"tesis informe investigacion estructura capitulos metodologia abstract {problema}"`

### Char Budget RAG por Capitulo (REGLA 5)

Cada capitulo tiene un presupuesto de caracteres RAG diferenciado segun la densidad de evidencia externa requerida:

| Capitulo | char_budget | Justificacion |
|----------|-------------|---------------|
| Cap 1 — Introduccion y Antecedentes | 12,000 | Alto: contexto internacional, datos ODS, situacion nacional, indicadores |
| Cap 2 — Objetivos | 5,000 | Medio: principalmente datos internos del proyecto |
| Cap 3 — Resultados Esperados | 5,000 | Medio: indicadores y metas del proyecto |
| Cap 4 — Plan de Acciones | 5,000 | Medio: datos operativos internos |
| Cap 5 — Marco Teorico | 15,000 | Muy alto: 6,000+ palabras de estado del arte, teorias, literatura cientifica, evidencia empirica |
| Cap 6 — Metodologia | 8,000 | Alto: diseno cuasi-experimental, tecnicas estadisticas, referencias metodologicas |
| Cap 7 — Diagnostico | 12,000 | Alto: datos territoriales, socioeconomicos, linea de base, PESTEL |
| Cap 8 — Formulacion PCM | 12,000 | Alto: marco logico, indicadores IOV, alineacion con instrumentos EU |
| Cap 9 — Planificacion | 8,000 | Alto: presupuesto, adquisiciones, estructura organizacional |
| Cap 10 — Riesgos | 10,000 | Alto: matriz de riesgos, amenazas validez, sostenibilidad |
| Cap 11 — MEAL | 10,000 | Alto: plan M&E, evaluacion impacto, gestion conocimiento |
| Cap 12 — Resultados | 10,000 | Alto: contraste hipotesis, tamano efecto, literatura comparativa |
| Cap 13 — Conclusiones | 10,000 | Alto: recomendaciones politicas, lineas investigacion futura |
| Preliminares | 3,000 | Bajo: resumen ejecutivo, glosario |
| Anexos | 8,000 | Medio: contenido autocontenido con tablas reales |

## 4. Prompts de IA — Especializados por Capitulo (REGLA 6)

**REGLA CRITICA**: Cada capitulo DEBE tener un prompt especializado que especifique: (a) claves exactas del DataBus a leer, (b) estructura interna obligatoria del capitulo, (c) tipo de evidencia requerida, (d) que NO repetir de capitulos anteriores, (e) nivel de profundidad exigido. NO se permiten prompts genericos.

### 4.1 Prompt Especializado — Capitulo 1 (Introduccion y Antecedentes)

```
CAPITULO: 1 — INTRODUCCION Y ANTECEDENTES
EXTENSION MINIMA: 8,000-10,000 palabras
CLAVES DATABUS: Keys.PROBLEMA, Keys.PROBLEMA_AMPLIADO, Keys.DONDE, Keys.QUIEN_QUE,
  Keys.F4_ANTECEDENTES, Keys.CAUSAS_DIRECTAS, Keys.CAUSAS_ESTRUCTURALES,
  Keys.CONSECUENCIAS_DIRECTAS, Keys.CONSECUENCIAS_SISTEMICAS, Keys.EU_CONDICIONES,
  Keys.ONG_DATOS, Keys.OES_FINALES, Keys.SOLUCION_JUSTIFICACION
ESTRUCTURA INTERNA OBLIGATORIA:
  1.1 Antecedentes del problema (2,000+ palabras)
    1.1.1 Contexto internacional y regional (800+ palabras con datos ODS, Global Gateway, EU-LAC)
    1.1.2 Situacion nacional y local relevante (800+ palabras con indicadores cuantitativos del pais/departamento)
    1.1.3 Acciones previas de la ONG y lecciones aprendidas (500+ palabras)
  1.2 Planteamiento del problema (2,500+ palabras)
    1.2.1 Descripcion del problema central (800+ palabras)
    1.2.2 Arbol de problemas: causas y efectos — TABLA NATIVA WORD con 20 ramas (1,000+ palabras contexto)
    1.2.3 Magnitud e impacto del problema — evidencia cuantitativa (700+ palabras)
  1.3 Delimitacion del problema (600+ palabras: territorial, poblacional, temporal, tematica)
  1.4 Formulacion del problema — pregunta central de investigacion (300+ palabras)
  1.5 Preguntas secundarias de investigacion — 1 por OE (300+ palabras)
  1.6 Justificacion del estudio (1,500+ palabras)
    1.6.1 Relevancia social (500+ palabras)
    1.6.2 Relevancia cientifica y academica (500+ palabras)
    1.6.3 Relevancia practica — alineacion con instrumentos EU (500+ palabras)
  1.7 Estructura del documento — descripcion de los 13 capitulos (500+ palabras)
TIPO DE EVIDENCIA: Datos cuantitativos (ODS, INE Bolivia, indicadores departamentales),
  literatura de contexto, datos de convocatoria EU, experiencia ONG documentada.
NO REPETIR: No incluir marco teorico (Cap 5), no detallar metodologia (Cap 6),
  no presentar marco logico completo (Cap 8).
PROFUNDIDAD: Cada parrafo debe anclar en datos concretos del proyecto — nombres de
  comunidades, cifras poblacionales, indicadores especificos. Prohibido parrafos genericos.
TABLAS OBLIGATORIAS: Arbol de problemas (20 ramas), Delimitacion (4 dimensiones),
  Preguntas de investigacion (OE x pregunta).
```

### 4.2 Prompt Especializado — Capitulo 2 (Objetivos)

```
CAPITULO: 2 — OBJETIVOS DEL PROYECTO-TESIS
EXTENSION MINIMA: 3,000-4,000 palabras
CLAVES DATABUS: Keys.OG_FINAL, Keys.OES_FINALES, Keys.CAUSAS_DIRECTAS,
  Keys.CAUSAS_ESTRUCTURALES, Keys.CONSECUENCIAS_DIRECTAS, Keys.CONSECUENCIAS_SISTEMICAS,
  Keys.F5_LOGFRAME, Keys.F5_ACTIVIDADES
ESTRUCTURA INTERNA OBLIGATORIA:
  2.1 Objetivo General (800+ palabras)
    2.1.1 Formulacion academica del objetivo general (400+ palabras)
    2.1.2 Correspondencia con el arbol de objetivos — TABLA: Arbol de objetivos (400+ palabras)
  2.2 Objetivos Especificos — lista completa de OEs (1,000+ palabras, 200+ por OE)
  2.3 Coherencia vertical: cadena OG-OE-RE-Acciones — TABLA: Cadena de resultados completa (1,200+ palabras)
TIPO DE EVIDENCIA: Datos del proyecto (OG, OEs), inversion logica del arbol de problemas,
  cadena de resultados del logframe.
NO REPETIR: No desarrollar el arbol de problemas completo (ya en Cap 1.2.2).
  No detallar indicadores por OE (Cap 3). No describir actividades (Cap 4).
PROFUNDIDAD: Analisis academico de cada OE — por que es un resultado y no una actividad,
  como se deriva logicamente de la causa correspondiente, que cambio observable produce.
TABLAS OBLIGATORIAS: Arbol de objetivos (inversion), Cadena de resultados (OG-OE-RE-Acciones).
```

### 4.3 Prompt Especializado — Capitulo 3 (Resultados Esperados)

```
CAPITULO: 3 — RESULTADOS ESPERADOS POR OBJETIVO ESPECIFICO
EXTENSION MINIMA: 5,000-6,000 palabras
CLAVES DATABUS: Keys.OES_FINALES, Keys.F5_LOGFRAME, Keys.F4_INDICADORES,
  Keys.F7_MARCO_LOGICO
ESTRUCTURA INTERNA OBLIGATORIA:
  3.1-3.5 Un resultado esperado por OE (800+ palabras cada uno con indicador, meta, narrativa)
  3.6 Tabla-resumen: OE-RE-Indicadores-Fuentes de verificacion — TABLA consolidada
TIPO DE EVIDENCIA: Indicadores SMART del logframe, fuentes de verificacion, metas cuantitativas.
NO REPETIR: No repetir la cadena completa de resultados (Cap 2.3). No detallar actividades (Cap 4).
PROFUNDIDAD: Cada resultado con justificacion causal, indicador con formula de calculo,
  meta con baseline y endline, fuentes de verificacion con protocolo de medicion.
TABLAS OBLIGATORIAS: 1 tabla por OE (indicadores), 1 tabla resumen consolidada.
```

### 4.4 Prompt Especializado — Capitulo 4 (Plan de Acciones)

```
CAPITULO: 4 — PLAN DE ACCIONES POR RESULTADO ESPERADO
EXTENSION MINIMA: 6,000-8,000 palabras
CLAVES DATABUS: Keys.F5_ACTIVIDADES, Keys.F4_COSTOS, Keys.F8_GANTT,
  Keys.F8_RRHH, Keys.OES_FINALES, Keys.F5_LOGFRAME
ESTRUCTURA INTERNA OBLIGATORIA:
  4.1 Estructura de acciones vinculadas a cada resultado (500+ palabras)
  4.2-4.6 Acciones del OE1-OE5 — TABLA por OE: actividad, recursos, responsable, plazo, costo
    (800+ palabras cada seccion)
  4.7 Tabla-resumen consolidada: OE-RE-Accion-Recursos-Responsable-Plazo-Costo
  4.8 Cronograma general (Diagrama de Gantt por OE) — TABLA GANTT: 24 meses
TIPO DE EVIDENCIA: Datos operativos del proyecto, costos unitarios, asignacion de personal.
NO REPETIR: No repetir indicadores (Cap 3). No desarrollar presupuesto detallado (Cap 9).
PROFUNDIDAD: Cada accion con justificacion operativa, recursos cuantificados,
  secuencia logica, dependencias entre actividades.
TABLAS OBLIGATORIAS: 5 tablas de actividades (1 por OE), 1 tabla consolidada, 1 Gantt.
```

### 4.5 Prompt Especializado — Capitulo 5 (Marco Teorico)

```
CAPITULO: 5 — MARCO TEORICO Y CONCEPTUAL
EXTENSION MINIMA: 12,000-15,000 palabras (incluyendo 6,000+ para estado del arte)
CLAVES DATABUS: Keys.F4_SUSTENTO, Keys.F4_ANTECEDENTES, Keys.VDP,
  Keys.VARIABLES_INDEPENDIENTES, Keys.F6_MATRIZ_OPERACIONALIZACION,
  Keys.F5_LOGFRAME, Keys.F5_ACTIVIDADES, Keys.EU_CONDICIONES, Keys.SOLUCION_FINAL_TEXTO
ESTRUCTURA INTERNA OBLIGATORIA:
  5.1 Fundamentos teoricos del area de intervencion social (2,500+ palabras)
    5.1.1 Teorias del cambio social relevantes (1,000+ palabras: Kabeer, Sen, empoderamiento)
    5.1.2 Enfoques de desarrollo (HRBA, genero, interseccionalidad) (1,000+ palabras)
  5.2 Marco conceptual de las variables de estudio (2,500+ palabras)
    5.2.1 Conceptualizacion de la variable independiente (VI) (800+ palabras)
    5.2.2 Conceptualizacion de la variable dependiente (VD) (800+ palabras)
    5.2.3 Variables moderadoras, mediadoras y de control — TABLA (800+ palabras)
  5.3 Revision del estado del arte — 15 fichas de evidencia (6,000+ palabras) [VER REGLA 7]
  5.4 Marco normativo y de politicas (1,500+ palabras: legislacion, marco EU, ODS)
  5.5 Teoria del cambio del proyecto (1,500+ palabras: cadena causal completa)
TIPO DE EVIDENCIA: Literatura cientifica peer-reviewed, metanalisis, evaluaciones de impacto,
  documentos de politica EU, legislacion nacional, marcos teoricos canonicos.
NO REPETIR: No repetir el arbol de problemas (Cap 1). No detallar metodologia (Cap 6).
  No repetir indicadores del logframe (Cap 3).
PROFUNDIDAD: Nivel doctoral — cada teoria con autores seminales, cada variable con
  definicion operacional y conceptual, cada ficha de evidencia con DOI y hallazgos cuantitativos.
TABLAS OBLIGATORIAS: Variables del estudio, 15 fichas de evidencia, Marco normativo.
```

### 4.6 Prompt Especializado — Capitulo 6 (Metodologia)

```
CAPITULO: 6 — MARCO METODOLOGICO: DISENO CUASI-EXPERIMENTAL
EXTENSION MINIMA: 8,000-10,000 palabras
CLAVES DATABUS: Keys.SOLUCION_FINAL_TEXTO, Keys.VDP, Keys.VARIABLES_INDEPENDIENTES,
  Keys.F6_MATRIZ_OPERACIONALIZACION, Keys.QUIEN_QUE, Keys.F4_INDICADORES,
  Keys.F3_MATRIZ_CONSISTENCIA
ESTRUCTURA INTERNA OBLIGATORIA:
  6.1 Paradigma y enfoque de investigacion (800+ palabras)
    6.1.1 Enfoque cuantitativo con componentes cualitativos (400+ palabras)
    6.1.2 Nivel de investigacion: explicativo-evaluativo (400+ palabras)
  6.2 Diseno cuasi-experimental (1,500+ palabras)
    6.2.1 Seleccion del diseno pre-test / post-test (500+ palabras)
    6.2.2 Razones por las que no es posible aleatorizacion (500+ palabras)
    6.2.3 Controles metodologicos para mitigar sesgos (500+ palabras: propensity score, DiD)
  6.3 Variables de la investigacion (1,500+ palabras)
    6.3.1 Variable Dependiente (VD): resultados sociales medibles (500+ palabras)
    6.3.2 Variables moderadoras, mediadoras y de control (500+ palabras)
    6.3.3 Tabla de operacionalizacion de variables — TABLA COMPLETA (500+ palabras contexto)
  6.4 Hipotesis de investigacion — H0 y H1 por OE (800+ palabras)
  6.5 Poblacion, muestra y muestreo — calculo muestral con formula (800+ palabras)
  6.6 Tecnicas e instrumentos de recoleccion de datos (800+ palabras)
    6.6.1 Validez y confiabilidad (Alpha Cronbach, validez contenido) (400+ palabras)
  6.7 Procedimiento de recoleccion de datos (500+ palabras)
  6.8 Plan de analisis estadistico — pruebas por hipotesis (800+ palabras)
  6.9 Consideraciones eticas (500+ palabras)
TIPO DE EVIDENCIA: Referencias metodologicas (Campbell & Stanley, Shadish, Cook & Campbell),
  tecnicas estadisticas, protocolos de campo, marcos eticos.
NO REPETIR: No desarrollar marco teorico (Cap 5). No presentar resultados (Cap 12).
PROFUNDIDAD: Justificacion formal de cada decision metodologica con referencia bibliografica.
  Formula de calculo muestral explicita. Pruebas estadisticas con condiciones de aplicacion.
TABLAS OBLIGATORIAS: Operacionalizacion completa, Hipotesis (OE x H0 x H1 x prueba),
  Calculo muestral, Instrumentos (tipo x variable x items x escala).
```

### 4.7 Prompt Especializado — Capitulo 7 (Diagnostico)

```
CAPITULO: 7 — DIAGNOSTICO Y ANALISIS DEL CONTEXTO
EXTENSION MINIMA: 6,000-8,000 palabras
CLAVES DATABUS: Keys.DONDE, Keys.PROBLEMA_AMPLIADO, Keys.QUIEN_QUE,
  Keys.CAUSAS_DIRECTAS, Keys.CAUSAS_ESTRUCTURALES, Keys.CONSECUENCIAS_DIRECTAS,
  Keys.CONSECUENCIAS_SISTEMICAS, Keys.F4_INDICADORES, Keys.ONG_DATOS
ESTRUCTURA INTERNA OBLIGATORIA:
  7.1 Analisis territorial y socioeconomico (1,500+ palabras con datos cuantitativos)
  7.2 Analisis de partes interesadas (Stakeholder Analysis) — TABLA (1,000+ palabras)
  7.3 Diagnostico de necesidades del grupo meta (1,000+ palabras)
  7.4 Linea de base (Baseline) — valores T0 de indicadores (1,500+ palabras)
    7.4.1 Comparacion estadistica entre grupo experimental y comparacion — TABLA (500+ palabras)
  7.5 Analisis PESTEL del entorno de la intervencion — TABLA (1,000+ palabras)
  7.6 Sintesis del diagnostico (500+ palabras)
TIPO DE EVIDENCIA: Datos INE/UDAPE Bolivia, indicadores municipales, censos,
  informes de desarrollo humano, datos de la ONG.
NO REPETIR: No repetir el arbol de problemas completo (Cap 1.2.2 y Anexo A).
PROFUNDIDAD: Datos cuantitativos en cada parrafo — tasas, porcentajes, indices,
  comparaciones temporales, brechas respecto a promedios nacionales/regionales.
TABLAS OBLIGATORIAS: Stakeholders (6+ actores), Linea de base (indicadores T0),
  Comparacion GE vs GC, PESTEL (6 dimensiones).
```

### 4.8 Prompt Especializado — Capitulo 8 (Formulacion PCM)

```
CAPITULO: 8 — FORMULACION DEL PROYECTO (Marco Logico / PCM)
EXTENSION MINIMA: 8,000-10,000 palabras
CLAVES DATABUS: Keys.CAUSAS_DIRECTAS, Keys.CAUSAS_ESTRUCTURALES,
  Keys.CONSECUENCIAS_DIRECTAS, Keys.CONSECUENCIAS_SISTEMICAS, Keys.OG_FINAL,
  Keys.OES_FINALES, Keys.SOLUCION_FINAL_TEXTO, Keys.SOLUCION_JUSTIFICACION,
  Keys.F5_LOGFRAME, Keys.F5_ACTIVIDADES, Keys.F7_MARCO_LOGICO, Keys.F4_INDICADORES,
  Keys.EU_CONDICIONES, Keys.F3_MATRIZ_CONSISTENCIA
ESTRUCTURA INTERNA OBLIGATORIA:
  8.1 Arbol de problemas y arbol de objetivos — TABLAS: ambos arboles completos (1,500+ palabras)
  8.2 Analisis de alternativas y seleccion de la estrategia (1,000+ palabras)
  8.3 Matriz del Marco Logico completa — TABLA: Marco Logico A.2 completo (2,000+ palabras)
    8.3.1 Indicadores Objetivamente Verificables (IOV) — TABLA: IOVs por nivel (800+ palabras)
  8.4 Descripcion narrativa de la intervencion (2,000+ palabras)
    8.4.1 Metodologia de la intervencion (600+ palabras)
    8.4.2 Enfoque de genero, diversidad y derechos humanos (600+ palabras)
    8.4.3 Mecanismos de coordinacion con la ONG e instituciones (400+ palabras)
  8.5 Instrumento EU seleccionado: analisis de alineacion (800+ palabras)
  8.6 Coherencia del diseno — verificacion logica horizontal y vertical (800+ palabras)
TIPO DE EVIDENCIA: Marco logico real del proyecto, indicadores IOV, condiciones de la
  convocatoria EU, analisis de alternativas con criterios ponderados.
NO REPETIR: No repetir el arbol de problemas narrativo extenso (Cap 1.2).
  Presentar en formato tabla. No detallar presupuesto (Cap 9).
PROFUNDIDAD: Marco logico completo con 4 niveles x 7 columnas. Cada IOV con formula,
  baseline, meta, fuente, frecuencia. Alineacion explicita con prioridades de la convocatoria.
TABLAS OBLIGATORIAS: Arbol de problemas (20 ramas), Arbol de objetivos, Marco Logico A.2
  (4 niveles x 7 columnas), IOVs por nivel, Analisis de alternativas (3+ opciones x 5+ criterios).
```

### 4.9 Prompt Especializado — Capitulo 9 (Planificacion)

```
CAPITULO: 9 — PLANIFICACION OPERATIVA Y PRESUPUESTO
EXTENSION MINIMA: 6,000-8,000 palabras
CLAVES DATABUS: Keys.F5_ACTIVIDADES, Keys.F8_GANTT, Keys.F8_PRESUPUESTO,
  Keys.F8_RRHH, Keys.F10_FICHA_FINANCIERA, Keys.EU_CONDICIONES, Keys.F4_COSTOS
ESTRUCTURA INTERNA OBLIGATORIA:
  9.1 Estructura de Desglose del Trabajo (EDT/WBS) (800+ palabras)
  9.2 Cronograma general (Gantt) con hitos por OE — TABLA GANTT: 24 meses (800+ palabras)
  9.3 Contrataciones — perfiles a contratar (600+ palabras)
  9.4 Plan de adquisiciones — equipos y suministros (600+ palabras)
  9.5 Presupuesto consolidado (2,500+ palabras)
    9.5.1 Parametros presupuestarios (500+ palabras: tasa cambio, reglas convocatoria)
    9.5.2 Presupuesto detallado — TABLA: Presupuesto A.3 completo por linea (1,000+ palabras)
    9.5.3 Costos por categoria — TABLA: Resumen por categoria (500+ palabras)
  9.6 Plan de cofinanciacion y fuentes de contrapartida (400+ palabras)
  9.7 Estructura organizacional — organigrama del proyecto (400+ palabras)
  9.8 Gestion de la informacion (300+ palabras)
TIPO DE EVIDENCIA: Datos presupuestarios reales del proyecto, costos unitarios Bolivia (BOB-EUR),
  perfiles RRHH con salarios, cronograma con dependencias.
NO REPETIR: No repetir la cadena de resultados (Cap 2.3). No repetir actividades narrativas (Cap 4).
PROFUNDIDAD: Presupuesto con TODAS las lineas desglosadas (unidad x cantidad x precio unitario x total).
  Gantt con 24 columnas mensuales. RRHH con dedicacion en persona-mes.
TABLAS OBLIGATORIAS: EDT/WBS, Gantt (24 meses), Presupuesto A.3 completo,
  Resumen por categoria, RRHH (cargo x perfil x dedicacion x salario), Adquisiciones.
```

### 4.10 Prompt Especializado — Capitulo 10 (Riesgos)

```
CAPITULO: 10 — GESTION DE RIESGOS Y SOSTENIBILIDAD
EXTENSION MINIMA: 4,000-5,000 palabras
CLAVES DATABUS: Keys.F7_MARCO_LOGICO (supuestos), Keys.F5_LOGFRAME,
  Keys.EU_CONDICIONES, Keys.DONDE
ESTRUCTURA INTERNA OBLIGATORIA:
  10.1 Identificacion y clasificacion de riesgos (800+ palabras)
  10.2 Matriz de riesgos (probabilidad x impacto) — TABLA: 10+ riesgos (800+ palabras)
  10.3 Riesgos especificos del diseno cuasi-experimental (800+ palabras)
    10.3.1 Amenazas a la validez interna (400+ palabras)
    10.3.2 Amenazas a la validez externa (400+ palabras)
  10.4 Analisis de sostenibilidad — financiera, institucional, politica, ambiental (800+ palabras)
  10.5 Estrategia de salida y transferencia de capacidades (500+ palabras)
TIPO DE EVIDENCIA: Supuestos del marco logico, literatura sobre amenazas a validez
  (Shadish, Cook & Campbell), marcos de sostenibilidad EU (OECD/DAC).
NO REPETIR: No repetir el marco logico completo (Cap 8.3). Referenciar supuestos por codigo.
PROFUNDIDAD: Cada riesgo con probabilidad cuantificada (1-5), impacto (1-5), nivel resultante,
  medida de mitigacion especifica, indicador de alerta temprana, responsable.
TABLAS OBLIGATORIAS: Matriz de riesgos (P x I), Amenazas validez interna,
  Amenazas validez externa, Analisis de sostenibilidad (4 dimensiones), Estrategia de salida.
```

### 4.11 Prompt Especializado — Capitulo 11 (MEAL)

```
CAPITULO: 11 — SISTEMA DE SEGUIMIENTO, EVALUACION Y APRENDIZAJE (MEAL)
EXTENSION MINIMA: 5,000-6,000 palabras
CLAVES DATABUS: Keys.F5_LOGFRAME, Keys.F4_INDICADORES, Keys.F7_MARCO_LOGICO,
  Keys.F8_GANTT, Keys.EU_CONDICIONES
ESTRUCTURA INTERNA OBLIGATORIA:
  11.1 Marco de Resultados del proyecto (cadena de valor) (800+ palabras)
  11.2 Plan de M&E: indicadores, metas, frecuencia y responsable — TABLA completa (1,200+ palabras)
  11.3 Medicion post-intervencion (post-test) — protocolo T2 (600+ palabras)
  11.4 Evaluacion de impacto: diferencia en diferencias — diseno DiD (800+ palabras)
  11.5 Informes de progreso y formato de reporte EU (600+ palabras)
  11.6 Gestion del conocimiento y aprendizaje organizacional (600+ palabras)
  11.7 Plan de cierre — actividades de cierre mes 23-24 (400+ palabras)
TIPO DE EVIDENCIA: Indicadores del logframe, protocolos de evaluacion de impacto (DiD),
  formatos de reporte EU (ROM, DEVCO), marcos MEAL (CRS, DFID).
NO REPETIR: No repetir indicadores ya detallados en Cap 3. Referenciar por codigo.
  No repetir el Gantt completo (Cap 9.2).
PROFUNDIDAD: Plan M&E con 18+ filas (todos los indicadores). Protocolo DiD con ecuacion
  formal. Calendario de informes con fechas especificas.
TABLAS OBLIGATORIAS: Plan M&E completo (18+ filas), Calendario de informes,
  Protocolo DiD (GE vs GC x T0 vs T2), Plan de cierre.
```

### 4.12 Prompt Especializado — Capitulo 12 (Resultados)

```
CAPITULO: 12 — RESULTADOS ESPERADOS Y ANALISIS PROSPECTIVO
EXTENSION MINIMA: 6,000-8,000 palabras
CLAVES DATABUS: Keys.F4_INDICADORES, Keys.F7_MARCO_LOGICO, Keys.F4_SUSTENTO,
  Keys.OES_FINALES, Keys.F5_LOGFRAME
ESTRUCTURA INTERNA OBLIGATORIA:
  12.1 Resultados cuantitativos por OE y VD — metas con intervalos de confianza (1,500+ palabras)
  12.2 Contraste de hipotesis y significacion estadistica — pruebas previstas (1,200+ palabras)
  12.3 Tamano del efecto e interpretacion practica — Cohen's d esperado (800+ palabras)
  12.4 Resultados cualitativos complementarios (800+ palabras)
  12.5 Discusion: comparacion con el estado del arte y la teoria (1,200+ palabras)
  12.6 Limitaciones del estudio y amenazas a la validez (800+ palabras)
NATURALEZA PROSPECTIVA: Este capitulo DEBE declarar explicitamente en su parrafo introductorio
  que el proyecto es ex-ante y los resultados son proyecciones basadas en evidencia y linea de base.
  Los resultados cuantitativos se presentan como METAS con intervalos de confianza, NO como hallazgos.
TIPO DE EVIDENCIA: Indicadores con baseline y endline proyectado, literatura comparativa
  (metanalisis de intervenciones similares), tamanos de efecto de referencia.
NO REPETIR: No repetir la descripcion de indicadores (Cap 3). No repetir metodologia (Cap 6).
PROFUNDIDAD: Cada OE con resultado cuantitativo proyectado, intervalo de confianza,
  tamano de efecto esperado, comparacion con benchmarks internacionales.
TABLAS OBLIGATORIAS: Resultados proyectados por OE (baseline, meta, IC95%, d de Cohen),
  Contraste de hipotesis (H0, H1, prueba, alfa, potencia), Comparacion con literatura.
```

### 4.13 Prompt Especializado — Capitulo 13 (Conclusiones)

```
CAPITULO: 13 — CONCLUSIONES Y RECOMENDACIONES
EXTENSION MINIMA: 4,000-5,000 palabras
CLAVES DATABUS: Keys.OG_FINAL, Keys.OES_FINALES, Keys.EU_CONDICIONES,
  Keys.SOLUCION_FINAL_TEXTO, Keys.ONG_DATOS
ESTRUCTURA INTERNA OBLIGATORIA:
  13.1 Conclusiones por objetivo especifico — 1 conclusion por OE (1,500+ palabras, 300+ por OE)
  13.2 Conclusiones generales sobre la hipotesis central (600+ palabras)
  13.3 Recomendaciones para la ONG — operativas y estrategicas (600+ palabras)
  13.4 Recomendaciones para politicas publicas y financiadores EU (600+ palabras)
  13.5 Lineas de investigacion futura (500+ palabras)
TIPO DE EVIDENCIA: Sintesis de resultados esperados (Cap 12), alineacion con ODS,
  prioridades EU para la region.
NO REPETIR: No repetir la descripcion detallada de cada OE. Cada conclusion es una sintesis
  evaluativa, no una repeticion del capitulo 3.
PROFUNDIDAD: Cada conclusion con evaluacion de factibilidad, cada recomendacion con
  destinatario especifico, cada linea futura con pregunta de investigacion formulada.
TABLAS OBLIGATORIAS: Conclusiones por OE (OE, conclusion, recomendacion vinculada).
```

### 4.14 Prompt Especializado — Preliminares

```
SECCION: PRELIMINARES
EXTENSION MINIMA: 3,000-4,000 palabras
CLAVES DATABUS: Keys.OG_FINAL, Keys.PROBLEMA, Keys.SOLUCION_FINAL_TEXTO,
  Keys.OES_FINALES, Keys.F11_TESIS_METADATA
ESTRUCTURA INTERNA OBLIGATORIA:
  Portada (institucion, titulo, autor, director, programa, pais, ONG, ano)
  Pagina de aprobacion del tribunal
  Declaracion de autoria y originalidad
  Dedicatoria y agradecimientos
  Resumen ejecutivo (max 300 palabras: OG, problema, solucion, resultados esperados)
  Abstract en ingles (max 300 palabras)
  Glosario de terminos, siglas y abreviaturas (50+ terminos)
  Indice general (con numeros de pagina)
  Indice de tablas
  Indice de figuras
TIPO DE EVIDENCIA: Datos de autoria del usuario, datos del proyecto.
NO REPETIR: El resumen ejecutivo es una sintesis, no una copia de la introduccion.
PROFUNDIDAD: Glosario completo con definiciones operacionales de todos los terminos tecnicos.
```

### 4.15 Prompt Especializado — Anexos

```
SECCION: ANEXOS (A-U, 21 anexos)
EXTENSION MINIMA: 15,000-20,000 palabras
CLAVES DATABUS: TODAS las claves de F0-F10 disponibles en el bus.
REGLA CARDINAL: Cada anexo DEBE contener su tabla, cuadro o instrumento COMPLETO y
  AUTOCONTENIDO. Un anexo que solo dice "Ver Tabla X.Y en el Capitulo Z" NO es valido.
TIPO DE EVIDENCIA: Tablas reales con datos del proyecto, instrumentos de recoleccion
  con preguntas numeradas, formularios completos.
NO REPETIR: Los anexos complementan los capitulos, no los duplican. Los capitulos
  referencian los anexos con "Ver Anexo X" para detalles completos.
PROFUNDIDAD: Tablas con TODAS las filas y columnas. Instrumentos con TODAS las preguntas.
  Formularios con TODOS los campos. Sin abreviaciones ni resumen de contenido.
```

## 5. Estructura Canonica del Documento F11.1 — Tesis Academica (13 Capitulos + Anexos)

**REGLA CRITICA**: La tesis F11.1 DEBE seguir EXACTAMENTE esta estructura de titulos y subtitulos. Cada seccion debe incluir las tablas, figuras y datos generados en las fases F0-F10 correspondientes. NO se permite omitir secciones. Cada capitulo tiene un conteo de palabras minimo obligatorio.

### ESPECIFICACIONES DE VOLUMEN POR CAPITULO (REGLA 1)

| Capitulo | Palabras Minimas | Palabras Objetivo | Paginas Est. | Headings Min. | Tablas Min. |
|----------|-----------------|-------------------|-------------|---------------|-------------|
| Preliminares | 3,000 | 4,000 | 8-10 | 8 | 2 |
| Cap 1 — Introduccion | 8,000 | 10,000 | 20-25 | 14 | 5 |
| Cap 2 — Objetivos | 3,000 | 4,000 | 8-10 | 6 | 3 |
| Cap 3 — Resultados | 5,000 | 6,000 | 12-15 | 8 | 7 |
| Cap 4 — Acciones | 6,000 | 8,000 | 15-20 | 12 | 8 |
| Cap 5 — Marco Teorico | 12,000 | 15,000 | 30-38 | 18 | 6 |
| Cap 6 — Metodologia | 8,000 | 10,000 | 20-25 | 16 | 8 |
| Cap 7 — Diagnostico | 6,000 | 8,000 | 15-20 | 10 | 6 |
| Cap 8 — Formulacion PCM | 8,000 | 10,000 | 20-25 | 12 | 7 |
| Cap 9 — Planificacion | 6,000 | 8,000 | 15-20 | 12 | 8 |
| Cap 10 — Riesgos | 4,000 | 5,000 | 10-13 | 8 | 5 |
| Cap 11 — MEAL | 5,000 | 6,000 | 12-15 | 10 | 5 |
| Cap 12 — Resultados | 6,000 | 8,000 | 15-20 | 8 | 4 |
| Cap 13 — Conclusiones | 4,000 | 5,000 | 10-13 | 6 | 2 |
| Referencias | 1,000 | 1,500 | 3-4 | 1 | 0 |
| Anexos (A-U) | 15,000 | 20,000 | 38-50 | 21 | 25 |
| **TOTAL** | **100,000** | **128,500** | **260+** | **170** | **101** |

**Conteo minimo absoluto**: 105,000 palabras. Si el servicio genera menos de 80,000 palabras, el documento se rechaza y se vuelve a generar con parametros expandidos.

### PRELIMINARES
- Portada (institucion, titulo, autor, director, programa, pais, ONG, ano)
- Pagina de aprobacion del tribunal
- Declaracion de autoria y originalidad
- Dedicatoria y agradecimientos
- **Resumen ejecutivo** (max 300 palabras — datos del OG, problema, solucion, resultados esperados)
- **Abstract en ingles** (max 300 palabras)
- **Glosario de terminos, siglas y abreviaturas** (50+ terminos con definicion operacional)
- **Indice general** (con numeros de pagina)
- **Indice de tablas** (65+ entradas)
- **Indice de figuras** (15+ entradas)

### CAPITULO 1 — INTRODUCCION Y ANTECEDENTES (8,000-10,000 palabras)
| Seccion | Contenido | Fuente de datos (Fases) | Palabras Min. |
|---------|-----------|------------------------|---------------|
| 1.1 Antecedentes del problema | Narrativa contextual del problema | F0.3 problema ampliado, F4.1 antecedentes | 2,000 |
| 1.1.1 Contexto internacional y regional | Marco EU, ODS, Global Gateway, LAC | EU condiciones, convocatoria | 800 |
| 1.1.2 Situacion nacional y local relevante | Bolivia, departamento, municipio, indicadores | F0.1 donde, datos ONG | 800 |
| 1.1.3 Acciones previas de la ONG y lecciones aprendidas | Experiencia INPADE | Datos ONG | 500 |
| 1.2 Planteamiento del problema | Descripcion del problema central + arbol | F0.3, F1.1-F1.4 | 2,500 |
| 1.2.1 Descripcion del problema central | Problema + problema ampliado | F0.3 | 800 |
| 1.2.2 Arbol de problemas: causas y efectos | **TABLA NATIVA WORD: Arbol completo (20 ramas)** | F1.1 causas directas, F1.2 estructurales, F1.3 consecuencias directas, F1.4 sistemicas | 1,000 |
| 1.2.3 Magnitud e impacto del problema (evidencia cuantitativa) | Datos cuantitativos del diagnostico | F0.2 quien_que, F0.3 | 700 |
| 1.3 Delimitacion del problema | Territorial, poblacional, temporal, tematica | F0.1, F0.2, F0.4 | 600 |
| 1.4 Formulacion del problema (pregunta central de investigacion) | Pregunta de investigacion derivada del problema | F3.1 matriz consistencia | 300 |
| 1.5 Preguntas secundarias de investigacion | 1 por OE | F2.2 OEs | 300 |
| 1.6 Justificacion del estudio | Triple perspectiva | F2.1 justificacion solucion | 1,500 |
| 1.6.1 Relevancia social | Impacto en poblacion | F0.2, F1.3, F1.4 | 500 |
| 1.6.2 Relevancia cientifica y academica | Aporte al conocimiento | F4.1 antecedentes, F4.5 sustento | 500 |
| 1.6.3 Relevancia practica (alineacion con instrumentos EU) | Convocatoria EU-LAC | EU condiciones | 500 |
| 1.7 Estructura del documento | Descripcion de los 13 capitulos | Auto | 500 |

### CAPITULO 2 — OBJETIVOS DEL PROYECTO-TESIS (3,000-4,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 2.1 Objetivo General | OG completo | F2.2 OG_FINAL | 800 |
| 2.1.1 Formulacion academica del objetivo general | Analisis academico del OG | F2.2 | 400 |
| 2.1.2 Correspondencia con el arbol de objetivos | **TABLA NATIVA WORD: Arbol de objetivos** (inversion del arbol de problemas) | F1.1-F1.4 invertidos, F2.2 | 400 |
| 2.2 Objetivos Especificos | Lista de OEs con analisis individual | F2.2 OES_FINALES | 1,000 |
| 2.3 Coherencia vertical: cadena OG → OE → RE → Acciones | **TABLA NATIVA WORD: Cadena de resultados completa** | F2.2, F5.1 logframe, F5.2 actividades | 1,200 |

### CAPITULO 3 — RESULTADOS ESPERADOS POR OBJETIVO ESPECIFICO (5,000-6,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 3.1 Resultados esperados del OE1 | Resultado + indicadores + narrativa | F5.1, F4.4 indicadores | 800 |
| 3.2 Resultados esperados del OE2 | Resultado + indicadores + narrativa | F5.1, F4.4 | 800 |
| 3.3 Resultados esperados del OE3 | Resultado + indicadores + narrativa | F5.1, F4.4 | 800 |
| 3.4 Resultados esperados del OE4 | Resultado + indicadores + narrativa | F5.1, F4.4 | 800 |
| 3.5 Resultados esperados del OE5 | Resultado + indicadores + narrativa | F5.1, F4.4 | 800 |
| 3.6 Tabla-resumen: OE → RE → Indicadores → Fuentes de verificacion | **TABLA NATIVA WORD: Indicadores completos** | F4.4, F7 marco logico | 1,000 |

### CAPITULO 4 — PLAN DE ACCIONES POR RESULTADO ESPERADO (6,000-8,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 4.1 Estructura de acciones vinculadas a cada resultado | Narrativa de la logica operativa | F5.2 actividades | 500 |
| 4.2 Acciones del OE1 por resultado esperado | **TABLA NATIVA WORD: Actividades OE1** con recursos, responsable, plazo | F5.2, F4.6 costos | 800 |
| 4.3 Acciones del OE2 por resultado esperado | **TABLA NATIVA WORD: Actividades OE2** | F5.2, F4.6 | 800 |
| 4.4 Acciones del OE3 por resultado esperado | **TABLA NATIVA WORD: Actividades OE3** | F5.2, F4.6 | 800 |
| 4.5 Acciones del OE4 por resultado esperado | **TABLA NATIVA WORD: Actividades OE4** | F5.2, F4.6 | 800 |
| 4.6 Acciones del OE5 por resultado esperado | **TABLA NATIVA WORD: Actividades OE5** | F5.2, F4.6 | 800 |
| 4.7 Tabla-resumen: OE → RE → Accion → Recursos → Responsable → Plazo | **TABLA NATIVA WORD CONSOLIDADA** | F5.2, F8.1 | 800 |
| 4.8 Cronograma general de actividades (Diagrama de Gantt por OE) | **TABLA NATIVA WORD GANTT: 24 meses** | F8.2 Gantt | 500 |

### CAPITULO 5 — MARCO TEORICO Y CONCEPTUAL (12,000-15,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 5.1 Fundamentos teoricos del area de intervencion social | Bases teoricas del sector | F4.5 sustento teorico | 2,500 |
| 5.1.1 Teorias del cambio social relevantes | Kabeer, Sen, empoderamiento | F4.5, RAG pcm_knowledge | 1,000 |
| 5.1.2 Enfoques de desarrollo (HRBA, genero, interseccionalidad) | Enfoques transversales EU | EU condiciones, RAG | 1,000 |
| 5.2 Marco conceptual de las variables de estudio | Definicion de VD y VIs | F0.4, F2.3 variables | 2,500 |
| 5.2.1 Conceptualizacion de la variable independiente (VI) | Definicion conceptual de cada VI | F2.3, F6 operacionalizacion | 800 |
| 5.2.2 Conceptualizacion de la variable dependiente (VD) | Definicion conceptual de la VDP | F0.4, F6 | 800 |
| 5.2.3 Variables moderadoras, mediadoras y de control | **TABLA NATIVA WORD: Variables del estudio** | F6 operacionalizacion | 800 |
| 5.3 Revision del estado del arte (literatura cientifica) | **15 fichas de evidencia (1 por accion, 400+ palabras cada una)** | F4.5 sustento, F4.1 antecedentes | 6,000 |
| 5.4 Marco normativo y de politicas | Legislacion boliviana, marco EU, ODS | EU condiciones, RAG | 1,500 |
| 5.5 Teoria del cambio del proyecto | Cadena causal completa | F5.1 logframe | 1,500 |

### CAPITULO 6 — MARCO METODOLOGICO: DISENO CUASI-EXPERIMENTAL (8,000-10,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 6.1 Paradigma y enfoque de investigacion | Cuantitativo con componentes cualitativos | Auto | 800 |
| 6.1.1 Enfoque cuantitativo con componentes cualitativos | Justificacion del enfoque | Auto | 400 |
| 6.1.2 Nivel de investigacion: explicativo-evaluativo | Justificacion del nivel | Auto | 400 |
| 6.2 Diseno cuasi-experimental: tipo y justificacion | Pre-test/post-test con grupo comparacion | Auto | 1,500 |
| 6.2.1 Seleccion del diseno pre-test / post-test | Descripcion del diseno | Auto | 500 |
| 6.2.2 Razones por las que no es posible aleatorizacion | Justificacion etica/practica | Auto | 500 |
| 6.2.3 Controles metodologicos para mitigar sesgos | Propensity score, DiD | Auto | 500 |
| 6.3 Variable Independiente (VI): la intervencion | Descripcion de la VI (solucion) | F2.1 solucion | 1,500 |
| 6.3.1 Variable Dependiente (VD): resultados sociales medibles | VDP con indicadores | F0.4, F4.4 | 500 |
| 6.3.2 Variables moderadoras, mediadoras y de control | Listado completo | F6 operacionalizacion | 500 |
| 6.3.3 Tabla de operacionalizacion de variables | **TABLA NATIVA WORD: Operacionalizacion completa** | F6 matriz | 500 |
| 6.4 Hipotesis de investigacion | H0 y H1 por OE | F3.1 matriz consistencia | 800 |
| 6.5 Poblacion, muestra y muestreo | Calculo muestral, criterios inclusion/exclusion | F0.2 quien_que | 800 |
| 6.6 Tecnicas e instrumentos de recoleccion de datos | Encuestas, fichas, registros | F4.4 fuentes verificacion | 800 |
| 6.6.1 Validez y confiabilidad de los instrumentos | Alpha Cronbach, validez contenido | Auto | 400 |
| 6.7 Procedimiento de recoleccion de datos | Protocolo de campo | Auto | 500 |
| 6.8 Plan de analisis estadistico | Pruebas estadisticas por hipotesis | Auto | 800 |
| 6.9 Consideraciones eticas | Consentimiento, confidencialidad, comite etica | Auto | 500 |

### CAPITULO 7 — DIAGNOSTICO Y ANALISIS DEL CONTEXTO (6,000-8,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 7.1 Analisis territorial y socioeconomico | Caracteristicas territoriales y datos cuantitativos | F0.1, F0.3 problema ampliado | 1,500 |
| 7.2 Analisis de partes interesadas (Stakeholder Analysis) | **TABLA NATIVA WORD: Stakeholders (6+ actores)** | Auto, datos ONG | 1,000 |
| 7.3 Diagnostico de necesidades del grupo meta | Necesidades identificadas | F0.2, F1.1-F1.4 | 1,000 |
| 7.4 Linea de base (Baseline) | Valores T0 de indicadores | F4.4 indicadores (valores base) | 1,500 |
| 7.4.1 Comparacion estadistica entre grupo experimental y comparacion | **TABLA NATIVA WORD: GE vs GC** | F4.4 | 500 |
| 7.5 Analisis PESTEL del entorno de la intervencion | **TABLA NATIVA WORD: PESTEL (6 dimensiones)** | Auto | 1,000 |
| 7.6 Sintesis del diagnostico | Resumen integrado | F0-F1 | 500 |

### CAPITULO 8 — FORMULACION DEL PROYECTO (Marco Logico / PCM) (8,000-10,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 8.1 Arbol de problemas y arbol de objetivos | **TABLAS NATIVAS WORD: Ambos arboles completos** | F1.1-F1.4, F2.2 | 1,500 |
| 8.2 Analisis de alternativas y seleccion de la estrategia | Opciones evaluadas, seleccion | F2.1 soluciones alternativas | 1,000 |
| 8.3 Matriz del Marco Logico completa | **TABLA NATIVA WORD: Marco Logico A.2 completo (4 niveles x 7 columnas)** | F7 marco logico oficial | 2,000 |
| 8.3.1 Indicadores Objetivamente Verificables (IOV) | **TABLA NATIVA WORD: IOVs por nivel** | F4.4, F7 | 800 |
| 8.4 Descripcion narrativa de la intervencion | Narrativa del proyecto | F5.1 logframe | 2,000 |
| 8.4.1 Metodologia de la intervencion | Como se implementa | F5.2 actividades | 600 |
| 8.4.2 Enfoque de genero, diversidad y derechos humanos | Transversalizacion | EU condiciones | 600 |
| 8.4.3 Mecanismos de coordinacion con la ONG e instituciones | Gobernanza del proyecto | Datos ONG, co-solicitante | 400 |
| 8.5 Instrumento EU seleccionado: analisis de alineacion | Convocatoria EU-LAC Social Accelerator | EU condiciones | 800 |
| 8.6 Coherencia del diseno | Verificacion logica horizontal y vertical | F3.1 matriz consistencia | 800 |

### CAPITULO 9 — PLANIFICACION OPERATIVA Y PRESUPUESTO (6,000-8,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 9.1 Estructura de Desglose del Trabajo (EDT/WBS) | Jerarquia OE→RE→Actividades | F5.2 | 800 |
| 9.2 Cronograma general (Gantt) con hitos por OE | **TABLA NATIVA WORD GANTT: 24 meses con hitos** | F8.2 | 800 |
| 9.3 Contrataciones | Perfiles a contratar | F8.3 RRHH | 600 |
| 9.4 Plan de adquisiciones | Equipos y suministros | F8.1 presupuesto (cat. 3) | 600 |
| 9.5 Presupuesto consolidado | | | 2,500 |
| 9.5.1 Parametros presupuestarios | Tasa cambio, reglas convocatoria | EU condiciones | 500 |
| 9.5.2 Presupuesto detallado | **TABLA NATIVA WORD: Presupuesto A.3 completo por linea** | F8.1 | 1,000 |
| 9.5.3 Costos por categoria | **TABLA NATIVA WORD: Resumen por categoria** | F8.1 | 500 |
| 9.6 Plan de cofinanciacion y fuentes de contrapartida | UE 95% + Municipio 5% | F10 ficha financiera | 400 |
| 9.7 Estructura organizacional | Organigrama del proyecto | F8.3 RRHH | 400 |
| 9.8 Gestion de la informacion | Sistemas de registro y reporte | Auto | 300 |

### CAPITULO 10 — GESTION DE RIESGOS Y SOSTENIBILIDAD (4,000-5,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 10.1 Identificacion y clasificacion de riesgos | Riesgos por categoria | F7 supuestos | 800 |
| 10.2 Matriz de riesgos (probabilidad x impacto) | **TABLA NATIVA WORD: Matriz de riesgos (10+ riesgos)** | F7 supuestos | 800 |
| 10.3 Riesgos especificos del diseno cuasi-experimental | Amenazas validez | Auto | 800 |
| 10.3.1 Amenazas a la validez interna | Historia, maduracion, instrumentacion | Auto | 400 |
| 10.3.2 Amenazas a la validez externa | Generalizacion, replicabilidad | Auto | 400 |
| 10.4 Analisis de sostenibilidad | Financiera, institucional, politica, ambiental | Auto | 800 |
| 10.5 Estrategia de salida y transferencia de capacidades | Plan post-proyecto | Auto | 500 |

### CAPITULO 11 — SISTEMA DE SEGUIMIENTO, EVALUACION Y APRENDIZAJE (MEAL) (5,000-6,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 11.1 Marco de Resultados del proyecto (cadena de valor) | Cadena insumos→actividades→productos→resultados→impacto | F5.1 logframe | 800 |
| 11.2 Plan de M&E: indicadores, metas, frecuencia y responsable | **TABLA NATIVA WORD: Plan M&E completo (18+ filas)** | F4.4 indicadores, F7 | 1,200 |
| 11.3 Medicion post-intervencion (post-test) | Protocolo T2 | Auto | 600 |
| 11.4 Evaluacion de impacto: diferencia en diferencias | Diseno DiD con ecuacion formal | Auto | 800 |
| 11.5 Informes de progreso y formato de reporte EU | Calendario de informes | EU condiciones | 600 |
| 11.6 Gestion del conocimiento y aprendizaje organizacional | Sistematizacion de experiencias | Auto | 600 |
| 11.7 Plan de cierre | Actividades de cierre mes 23-24 | F8.2 Gantt | 400 |

### CAPITULO 12 — RESULTADOS ESPERADOS Y ANALISIS PROSPECTIVO (6,000-8,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 12.1 Resultados cuantitativos por objetivo especifico y VD | Resultados esperados por indicador como METAS con IC | F4.4, F7 | 1,500 |
| 12.2 Contraste de hipotesis y significacion estadistica | Pruebas previstas con alfa y potencia | Auto | 1,200 |
| 12.3 Tamano del efecto e interpretacion practica | Cohen's d esperado por OE | Auto | 800 |
| 12.4 Resultados cualitativos complementarios | Testimonios, grupos focales previstos | Auto | 800 |
| 12.5 Discusion: comparacion con el estado del arte y la teoria | Triangulacion con literatura | F4.5 sustento | 1,200 |
| 12.6 Limitaciones del estudio y amenazas a la validez | Limitaciones metodologicas | Auto | 800 |

### CAPITULO 13 — CONCLUSIONES Y RECOMENDACIONES (4,000-5,000 palabras)
| Seccion | Contenido | Fuente | Palabras Min. |
|---------|-----------|--------|---------------|
| 13.1 Conclusiones por objetivo especifico | 1 conclusion por OE (300+ palabras cada una) | F2.2 OEs | 1,500 |
| 13.2 Conclusiones generales sobre la hipotesis central | Conclusion global | F2.2 OG | 600 |
| 13.3 Recomendaciones para la ONG (operativas y estrategicas) | Recomendaciones INPADE | Auto | 600 |
| 13.4 Recomendaciones para politicas publicas y financiadores EU | Recomendaciones de politica | EU condiciones | 600 |
| 13.5 Lineas de investigacion futura | Temas pendientes con preguntas formuladas | Auto | 500 |

### REFERENCIAS BIBLIOGRAFICAS
- Estilo APA 7ma edicion
- Minimo 25 referencias reales y verificables (con DOI cuando sea posible)
- Incluir fuentes EU, ODS, Bolivia, sector agroecologia/genero
- Incluir referencias metodologicas canonicas (Campbell & Stanley, Shadish et al., Creswell)
- Incluir documentos de politica EU (DEVCO, DG INTPA, Regulation 2021/947)

### ANEXOS (15,000-20,000 palabras)

**REGLA CARDINAL**: Cada anexo DEBE contener su tabla, cuadro o instrumento COMPLETO y AUTOCONTENIDO. Un anexo que solo dice "Ver Tabla X.Y en el Capitulo Z" NO es un anexo valido. Todos los anexos deben usar tablas nativas Word (`doc.add_table()`).

| Anexo | Contenido | Fuente | Palabras Min. |
|-------|-----------|--------|---------------|
| Anexo A | Arbol de Problemas y Arbol de Objetivos — TABLAS COMPLETAS con 20 ramas | F1.1-F1.4, F2.2 | 1,000 |
| Anexo B | Analisis de Alternativas — MATRIZ MULTICRITERIA (5+ criterios, 3+ alternativas) | F2.1 | 800 |
| Anexo C | Operacionalizacion de Variables — TABLA: Variable, Dimension, Indicador, Items, Escala, Fuente | F6 | 1,000 |
| Anexo D | Matriz de Consistencia — TABLA: Pregunta-Hipotesis-Variable-Indicador-Instrumento-Analisis | F3.1 | 800 |
| Anexo E | Indicadores de Ejecucion — TABLA SMART: Indicador, Definicion, Base, Meta, Fuente, Frecuencia, Responsable | F4.4 | 1,000 |
| Anexo F | Matriz del Marco Logico (A.2) — TABLA COMPLETA: 4 niveles x 7 columnas | F7 | 1,000 |
| Anexo G | Presupuesto detallado (A.3) — TABLA: Linea, Descripcion, Unidad, Cant, Precio, Total (TODAS las lineas) | F8.1 | 1,500 |
| Anexo H | Cronograma de actividades (Gantt) — TABLA: Actividad x 24 meses con marcadores | F8.2 | 500 |
| Anexo I | Equipo del Proyecto — TABLA: Cargo, Perfil, Dedicacion, Meses, Salario, Total, Resultado | F8.3 | 800 |
| Anexo J | Matriz de Riesgos — TABLA: Riesgo, Probabilidad, Impacto, Nivel, Mitigacion, Responsable | Cap 10 | 800 |
| Anexo K | Ficha de Entidad Legal (A.4) — FORMULARIO completo con todos los campos | F9 | 500 |
| Anexo L | Ficha Financiera (A.5) — FORMULARIO con datos financieros reales | F10 | 500 |
| Anexo M | Formulario de Solicitud EU (borrador) — SECCIONES completas del A.1 | F11.2 | 1,500 |
| Anexo N | Tabla OE → RE → Acciones → Recursos — TABLA CONSOLIDADA completa | F5.2 | 800 |
| Anexo O | Instrumentos de recoleccion de datos — CUESTIONARIOS REALES con preguntas numeradas, escalas Likert, opciones de respuesta | Auto | 1,500 |
| Anexo P | Resultados estadisticos linea de base — TABLAS con datos T0 | Cap 7 | 500 |
| Anexo Q | Plan MEAL completo — TABLA: Indicador, Base, Meta, Frecuencia, Instrumento, Responsable, Reporte (18+ filas) | Cap 11 | 800 |
| Anexo R | Documentacion legal y cartas de apoyo | F9 | 300 |
| Anexo S | Consentimientos informados y aprobacion etica — FORMULARIOS completos | Auto | 500 |
| Anexo T | Protocolo de intervencion (manual ONG) | Auto | 800 |
| Anexo U | Resultados estadisticos post-test (proyecciones) | Cap 12 | 500 |

## 6. Logica de Validacion

### 6.1 Validacion de Inputs

- `Keys.OG_FINAL` debe ser un string no vacio con minimo 20 palabras.
- `Keys.PROBLEMA` debe ser un string no vacio con minimo 10 palabras.
- `Keys.SOLUCION_FINAL_TEXTO` debe ser un string no vacio.
- Datos de autoria (autor, director, institucion) deben estar presentes antes de generar DOCX.
- Si algun campo de autoria esta como `"(pendiente -- completar)"`, se permite generar pero se marca con `[PENDIENTE]`.

### 6.2 Validacion de Outputs

- `Keys.F11_TESIS_METADATA` debe ser un dict con claves: `titulo`, `autor`, `director`, `institucion`, `abstract`, `palabras_clave`, `estructura_capitulos`.
- El titulo debe contener las variables del estudio (VD y VI).
- El abstract no debe exceder 300 palabras.
- Las palabras clave deben ser 5-8 terminos.

### 6.3 Validacion de Frescura

- Se verifica la frescura de artefactos upstream antes de generar.
- Si algun artefacto critico (F0-F10) ha cambiado despues de la ultima generacion, se debe regenerar.

## 6.5 REGLAS DE CALIDAD DOCUMENTAL — 9 REGLAS OBLIGATORIAS

Estas reglas se aplican a TODOS los documentos generados (F11.1, F11.2, F11.3). Su incumplimiento produce documentos no entregables. Las reglas se verifican automaticamente mediante el sistema de post-generacion (Regla 9).

---

### REGLA 1 — EXTENSION MASIVA: 105,000+ PALABRAS / 260+ PAGINAS

El documento F11.1 (Tesis Academica) DEBE alcanzar las siguientes especificaciones de volumen:

**Conteos minimos por capitulo:**

| Capitulo | Palabras Minimas | Palabras Objetivo |
|----------|-----------------|-------------------|
| Preliminares | 3,000 | 4,000 |
| Cap 1 — Introduccion y Antecedentes | 8,000 | 10,000 |
| Cap 2 — Objetivos del Proyecto-Tesis | 3,000 | 4,000 |
| Cap 3 — Resultados Esperados por OE | 5,000 | 6,000 |
| Cap 4 — Plan de Acciones por Resultado | 6,000 | 8,000 |
| Cap 5 — Marco Teorico y Conceptual | 12,000 | 15,000 |
| Cap 6 — Marco Metodologico | 8,000 | 10,000 |
| Cap 7 — Diagnostico y Analisis del Contexto | 6,000 | 8,000 |
| Cap 8 — Formulacion del Proyecto (PCM) | 8,000 | 10,000 |
| Cap 9 — Planificacion Operativa y Presupuesto | 6,000 | 8,000 |
| Cap 10 — Gestion de Riesgos y Sostenibilidad | 4,000 | 5,000 |
| Cap 11 — Sistema MEAL | 5,000 | 6,000 |
| Cap 12 — Resultados Esperados y Analisis Prospectivo | 6,000 | 8,000 |
| Cap 13 — Conclusiones y Recomendaciones | 4,000 | 5,000 |
| Referencias Bibliograficas | 1,000 | 1,500 |
| Anexos (A-U) | 15,000 | 20,000 |
| **TOTAL** | **100,000** | **128,500** |

**Umbrales criticos:**
- **ACEPTABLE**: 105,000+ palabras (pasa la verificacion)
- **ALERTA**: 80,000-104,999 palabras (requiere expansion de capitulos cortos)
- **RECHAZO**: <80,000 palabras (regenerar con parametros expandidos)

**Mecanismo de expansion**: Si un capitulo no alcanza su minimo, el servicio de generacion debe:
1. Identificar las secciones mas cortas del capitulo.
2. Solicitar una segunda pasada LLM para esas secciones con prompt: "Expandir esta seccion a {minimo} palabras manteniendo la profundidad academica. Incluir datos cuantitativos adicionales, referencias bibliograficas, y analisis causal."
3. Verificar nuevamente el conteo despues de la expansion.

---

### REGLA 2 — HEADINGS DOCX NATIVOS: 130+ HEADINGS CON FORMATO PROFESIONAL

Todos los titulos y subtitulos del documento DEBEN ser headings nativos Word generados mediante `doc.add_heading()`. NUNCA insertar titulos como texto plano con formato manual.

**Niveles de heading:**
- **Level 1** (`doc.add_heading(level=1)`): Titulos de capitulo. Ejemplo: "CAPITULO 1 — INTRODUCCION Y ANTECEDENTES"
- **Level 2** (`doc.add_heading(level=2)`): Secciones principales. Ejemplo: "1.2 Planteamiento del problema"
- **Level 3** (`doc.add_heading(level=3)`): Subsecciones. Ejemplo: "1.2.1 Descripcion del problema central"

**Formato obligatorio de headings:**
- Color de fuente: RGB(0, 51, 102) — azul oscuro institucional (`#003366`)
- Tipografia: Times New Roman bold
- Heading 1: 16pt, espacio antes 24pt, espacio despues 12pt, MAYUSCULAS
- Heading 2: 14pt, espacio antes 18pt, espacio despues 8pt
- Heading 3: 12pt, espacio antes 12pt, espacio despues 6pt
- Numeracion jerarquica obligatoria: 1., 1.1, 1.1.1, etc.

**Implementacion python-docx:**
```python
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_formatted_heading(doc, text, level):
    heading = doc.add_heading(level=level)
    run = heading.runs[0] if heading.runs else heading.add_run(text)
    run.text = text
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = 'Times New Roman'
    run.bold = True
    if level == 1:
        run.font.size = Pt(16)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif level == 2:
        run.font.size = Pt(14)
    elif level == 3:
        run.font.size = Pt(12)
    return heading
```

**Conteo minimo de headings:**
- Heading 1 (capitulos): 15 (13 caps + preliminares + referencias + anexos)
- Heading 2 (secciones): 65+
- Heading 3 (subsecciones): 50+
- **Total minimo: 130 headings**

---

### REGLA 3 — PARRAFOS ACADEMICOS: MINIMO 150-200 PALABRAS CON ESTRUCTURA FORMAL

Cada parrafo del documento DEBE seguir la estructura academica de cuatro elementos:

1. **Asercion** (frase tematica): Afirmacion clara que establece el punto del parrafo.
2. **Evidencia** (datos/citas): Dato cuantitativo, referencia bibliografica, o dato del proyecto que sustenta la asercion.
3. **Analisis** (interpretacion): Explicacion de por que la evidencia sustenta la asercion, con mecanismo causal explicito.
4. **Conexion** (vinculo con la cadena de resultados): Como este punto se relaciona con la logica de intervencion del proyecto (OG→OE→RE→Accion).

**Umbrales de longitud:**
- **Parrafos >100 palabras**: Minimo 400 en todo el documento
- **Parrafos >200 palabras**: Minimo 80 en todo el documento
- **Parrafos <50 palabras**: Maximo 10% del total de parrafos (excepto elementos de lista)
- **Parrafo promedio**: 150-200 palabras

**Ejemplo de parrafo que cumple (180 palabras):**

> La inseguridad alimentaria en el municipio de Mizque afecta al 67.3% de las familias rurales segun datos del Censo Agropecuario 2013 (INE, 2014), una proporcion significativamente superior al promedio departamental de Cochabamba (48.1%) y al promedio nacional (52.7%). Esta brecha de 15.2 puntos porcentuales respecto al departamento revela que las condiciones estructurales del municipio — topografia accidentada, parcelas menores a 1.5 hectareas en promedio, y acceso limitado a riego tecnificado (solo 12% de la superficie cultivable) — configuran un escenario de vulnerabilidad agroalimentaria cronica que no ha sido revertida por las intervenciones publicas convencionales. Desde la perspectiva de la teoria de medios de vida sostenibles (Chambers & Conway, 1991), esta situacion refleja una erosion simultanea del capital natural, fisico y humano de los hogares agricolas, lo que justifica una intervencion multidimensional como la propuesta en el OE1 del presente proyecto, orientada a fortalecer las capacidades productivas agroecologicas de 300 familias en las comunidades de Vila Vila, Tin Tin y Raqaypampa.

**Parrafos PROHIBIDOS (no cumplen):**

> "Este capitulo presenta la metodologia." (7 palabras — RECHAZADO)
> "A continuacion se describen los resultados esperados del proyecto." (9 palabras — RECHAZADO)
> "Es importante mencionar que la investigacion es relevante." (8 palabras, asercion vacia — RECHAZADO)

---

### REGLA 4 — TABLAS NATIVAS WORD: `doc.add_table()` CON FORMATO PROFESIONAL

Todas las tablas del documento DEBEN ser tablas nativas Word generadas mediante `doc.add_table()`. NUNCA insertar tablas como texto con pipes (`|---|---|`), tabulaciones, o espacios alineados.

**Especificaciones de formato:**
- Estilo base: `Table Grid`
- Fila de encabezado: Fondo azul oscuro `#003366` (RGB 0, 51, 102), texto blanco, bold
- Filas de datos: Fondo blanco, texto negro, font Times New Roman 10pt
- Filas alternas (opcional): Fondo gris claro `#F2F2F2` para legibilidad
- Bordes: Todos los bordes visibles, color gris oscuro `#404040`
- Ancho de tabla: 100% del ancho de pagina disponible

**Protocolo de insercion de tablas:**
1. **Parrafo introductorio OBLIGATORIO** (80+ palabras): Contextualiza la tabla, explica que datos contiene, por que es relevante, y como se debe interpretar.
2. **Tabla nativa Word**: `doc.add_table(rows=N, cols=M, style='Table Grid')`
3. **Parrafo analitico OBLIGATORIO** (100+ palabras): Analiza los hallazgos clave de la tabla, destaca patrones, identifica valores atipicos, y conecta con la cadena de resultados del proyecto.

**Implementacion python-docx:**
```python
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_formatted_table(doc, headers, rows_data):
    # Parrafo introductorio (el llamante debe agregarlo antes)
    table = doc.add_table(rows=1 + len(rows_data), cols=len(headers), style='Table Grid')
    table.autofit = True

    # Formato de encabezado
    header_row = table.rows[0]
    for i, header_text in enumerate(headers):
        cell = header_row.cells[i]
        cell.text = header_text
        # Fondo azul oscuro
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), '003366')
        cell._tc.get_or_add_tcPr().append(shading)
        # Texto blanco bold
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.bold = True
                run.font.name = 'Times New Roman'
                run.font.size = Pt(10)

    # Filas de datos
    for row_idx, row_data in enumerate(rows_data):
        row = table.rows[row_idx + 1]
        for col_idx, cell_text in enumerate(row_data):
            cell = row.cells[col_idx]
            cell.text = str(cell_text)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(10)

    # Parrafo analitico (el llamante debe agregarlo despues)
    return table
```

**Conteo minimo de tablas nativas:**
- Capitulos 1-13: 40+ tablas con datos reales del proyecto
- Anexos A-U: 25+ tablas autocontenidas
- **Total minimo: 65 tablas nativas Word**

**Verificacion OBLIGATORIA**: El documento final DEBE tener 0 (cero) tablas pipe en texto. Cualquier ocurrencia de `|---|` o `| texto | texto |` en el cuerpo del documento es un defecto critico.

---

### REGLA 5 — CONTEXTO RAG EXPANDIDO: char_budget DIFERENCIADO POR CAPITULO

Cada capitulo tiene un presupuesto de caracteres RAG (char_budget) diferenciado segun la densidad de evidencia externa requerida. El servicio de generacion DEBE respetar estos limites al construir el contexto RAG para cada prompt de capitulo.

| Capitulo | char_budget | Contenido RAG prioritario |
|----------|-------------|---------------------------|
| Cap 1 | 12,000 | Datos ODS, Global Gateway, indicadores pais/departamento, experiencia ONG |
| Cap 5 | 15,000 | Literatura cientifica, metanalisis, marcos teoricos, evidencia empirica |
| Cap 6 | 8,000 | Referencias metodologicas, disenos cuasi-experimentales, tecnicas estadisticas |
| Cap 7 | 12,000 | Datos INE/UDAPE Bolivia, indicadores municipales, censos, PESTEL |
| Cap 8 | 12,000 | Metodologia PCM/Marco Logico, documentos DEVCO, condiciones convocatoria |
| Cap 9 | 8,000 | Formatos presupuestarios EU, regulaciones A.3, costos referencia Bolivia |
| Cap 10-13 | 10,000 (cada uno) | Marcos de sostenibilidad, evaluacion impacto, politicas EU |
| Otros | 5,000 | Datos internos del proyecto (DataBus) |

**Regla de fallback**: Si el RAG no retorna suficiente contexto para llenar el char_budget, el servicio debe complementar con datos del DataBus expandidos (leer claves adicionales de fases relacionadas).

---

### REGLA 6 — PROMPTS ESPECIALIZADOS POR CAPITULO: CERO PROMPTS GENERICOS

Cada capitulo DEBE tener un prompt especializado que especifique exactamente 5 componentes:

1. **Claves exactas del DataBus**: Lista completa de `Keys.*` que el prompt debe leer. No usar `"todos los datos"` — nombrar cada clave.
2. **Estructura interna obligatoria**: Secciones y subsecciones del capitulo con conteos de palabras minimos por seccion.
3. **Tipo de evidencia requerida**: Que clase de datos debe aparecer (cuantitativos, bibliograficos, operativos, normativos, proyecciones).
4. **Que NO repetir**: Lista explicita de contenido que ya fue cubierto en capitulos anteriores y que este capitulo DEBE referenciar en lugar de duplicar.
5. **Nivel de profundidad**: Instrucciones especificas sobre la granularidad del analisis (formulas explicitas, datos con decimales, referencias con DOI, mecanismos causales).

**PROHIBIDO**: Usar un prompt generico del tipo:
```
"Genera el capitulo {N} del documento con los datos del proyecto."
```

Este tipo de prompt produce texto superficial, repetitivo y sin estructura. Cada capitulo tiene su prompt especializado definido en la seccion 4 de este skill.

---

### REGLA 7 — ESTADO DEL ARTE EXPANDIDO (Seccion 5.3): 15 FICHAS DE EVIDENCIA

La seccion 5.3 (Revision del estado del arte) DEBE contener una ficha de evidencia por cada ACCION del proyecto. Con 15 acciones tipicas (3 por cada uno de 5 OEs), esto produce 15 fichas x 400+ palabras = 6,000+ palabras minimas solo para esta seccion.

**Estructura estandarizada de cada ficha de evidencia:**

```
FICHA DE EVIDENCIA: Accion {N.M} — {Nombre de la accion}

1. IDENTIFICACION
   - Nombre de la accion: {nombre completo}
   - Variable independiente a la que contribuye: {VI correspondiente}
   - Objetivo especifico vinculado: {OE correspondiente}
   - Resultado esperado asociado: {RE correspondiente}

2. FUNDAMENTACION TEORICA (100+ palabras)
   - Marco teorico relevante (autor(es) seminales, ano, teoria)
   - Principios del cambio social que sustentan la accion
   - Modelo logico: {input} → {mecanismo} → {output esperado}
   - Referencias APA: minimo 2 por ficha

3. EVIDENCIA EMPIRICA (100+ palabras)
   - Estudios de efectividad en contextos similares (LAC, Africa, Asia del Sur)
   - Metanalisis o revisiones sistematicas disponibles
   - Tamanos de efecto reportados (d de Cohen, odds ratio, RR)
   - Datos cuantitativos: "{X}% de mejora en {indicador} segun {autor}, {ano}"

4. MECANISMO CAUSAL (80+ palabras)
   - Cadena causal explicita: Como la accion produce el cambio en la VD
   - Variables mediadoras identificadas
   - Condiciones necesarias para que el mecanismo opere
   - Supuestos criticos

5. RELEVANCIA LOCAL (80+ palabras)
   - Aplicabilidad al contexto de {municipio/departamento}
   - Adaptaciones necesarias respecto a la evidencia internacional
   - Factores facilitadores y barreras en el contexto local
   - Experiencia previa de la ONG con acciones similares

6. LIMITACIONES Y RIESGOS (40+ palabras)
   - Limitaciones de la evidencia disponible
   - Riesgos de implementacion especificos de esta accion
   - Estrategias de mitigacion propuestas
```

**Extension total minima de la seccion 5.3**: 6,000 palabras (15 fichas x 400+ palabras promedio).

**Fuentes obligatorias**: Cada ficha debe citar al menos 2 fuentes reales verificables (journal articles, evaluaciones de impacto, documentos de politica). Total minimo para la seccion: 30 referencias.

---

### REGLA 8 — CALIDAD DE REDACCION: NIVEL CONSULTOR SENIOR EuropeAid (15+ ANOS)

Todo el texto del documento DEBE leerse como escrito por un consultor senior de EuropeAid con PhD y 15+ anos de experiencia en formulacion de proyectos de cooperacion internacional. Esta regla aplica a CADA parrafo sin excepcion.

**Caracteristicas OBLIGATORIAS de la redaccion:**

1. **Datos cuantitativos en cada parrafo**: Todo parrafo narrativo (no introductorio de seccion) debe contener al menos un dato numerico (porcentaje, cifra poblacional, indicador, costo, plazo, tasa, indice). Parrafos sin ningun dato cuantitativo son rechazados.

2. **Referencias APA en cada seccion**: Cada seccion (nivel H2) debe contener al menos 1 referencia bibliografica real. El total del documento debe tener 25+ referencias unicas.

3. **Mecanismos causales explicitos**: Cada vez que se afirma que X produce Y, se debe explicitar el mecanismo: "X produce Y porque [mecanismo], lo cual activa [proceso], generando [resultado medible]." No se aceptan afirmaciones del tipo "X contribuye a Y" sin explicacion del mecanismo.

4. **Tono y registro**: Tercera persona, voz pasiva donde sea apropiado, vocabulario tecnico de cooperacion internacional (PCM, logframe, IOV, MEAL, DiD, PSM, HRBA), sin coloquialismos ni simplificaciones excesivas.

5. **Precision terminologica**: Usar los terminos exactos de la metodologia PCM-UE. "Objetivos especificos" son resultados, no actividades. "Indicadores" son IOVs con formula, baseline y meta. "Supuestos" son condiciones externas, no riesgos internos.

**Frases PROHIBIDAS (filler academico):**
- "Es importante mencionar que..." → ELIMINAR, ir directo al punto.
- "Cabe destacar que..." → ELIMINAR.
- "En este sentido..." → REEMPLAZAR con conexion causal explicita.
- "A continuacion se presenta..." → ELIMINAR, presentar directamente.
- "Como se ha mencionado anteriormente..." → Referenciar seccion especifica.
- "La presente investigacion..." → Usar el titulo del proyecto o "el presente estudio".
- "Se puede observar que..." → Afirmar directamente.
- "Es necesario senalar que..." → ELIMINAR.
- "En el marco de..." → Ser especifico.
- "Por otro lado..." → Usar transicion con contenido causal.

**Terminologia interna del software PROHIBIDA en el documento:**
- "RAG", "DataBus", "FORMULADOR", "AIService", "prompt", "bloque", "LLM", "token"
- "Reporte F3-F8", "Keys.*", "bus", "pipeline", "orchestrator"
- "Generado automaticamente", "respuesta del modelo", "contexto RAG"
- Cualquier referencia al proceso tecnico de generacion del documento

**El documento es un producto academico independiente** que debe leerse como si hubiera sido escrito manualmente por un equipo de investigadores.

---

### REGLA 9 — VERIFICACIONES POST-GENERACION: PROTOCOLO DE CALIDAD AUTOMATIZADO

Despues de completar la generacion del documento DOCX, el servicio DEBE ejecutar un protocolo de verificacion automatizada que valida el cumplimiento de las 8 reglas anteriores. Si alguna verificacion falla, el documento se marca con alertas y se ejecutan correcciones automaticas donde sea posible.

**Verificaciones obligatorias:**

| # | Verificacion | Umbral ACEPTABLE | Umbral ALERTA | Umbral RECHAZO | Accion si falla |
|---|-------------|-----------------|--------------|----------------|-----------------|
| V1 | Conteo de headings (H1+H2+H3) | >= 130 | 100-129 | < 100 | Agregar headings faltantes a secciones sin subtitulos |
| V2 | Conteo de palabras totales | >= 105,000 | 80,000-104,999 | < 80,000 | Regenerar capitulos mas cortos con prompts expandidos |
| V3 | Tablas nativas Word con datos | >= 65 | 50-64 | < 50 | Convertir tablas pipe a nativas; agregar tablas faltantes |
| V4 | Tablas pipe en texto (artefactos) | 0 | 1-3 | > 3 | Convertir TODAS las pipe tables a doc.add_table() |
| V5 | Marcadores [PENDIENTE] | <= 10 | 11-20 | > 20 | Revisar si hay datos disponibles en el DataBus para llenar |
| V6 | Parrafos cortos (<50 palabras) | < 10% del total | 10-20% | > 20% | Expandir o fusionar parrafos cortos |
| V7 | Coherencia presupuestaria | F5.3 >= F4.6 | Diferencia < 5% | Diferencia > 5% | Alertar al usuario, no corregir automaticamente |
| V8 | Artefactos markdown en texto | 0 | 1-5 | > 5 | Limpiar: reemplazar `**` con bold run, `##` con heading, `|` con tabla |
| V9 | Palabras por capitulo vs minimo | Todos >= minimo | 1-2 caps bajo minimo | 3+ caps bajo minimo | Regenerar los capitulos que no alcanzan el minimo |
| V10 | Referencias bibliograficas APA | >= 25 unicas | 20-24 | < 20 | Agregar referencias de fuentes RAG |
| V11 | Ortografia y acentos espanoles | Sin errores detectados | 1-5 errores | > 5 errores | Ejecutar _restaurar_acentos() |

**Implementacion del protocolo:**

```python
def post_generation_verification(doc_path):
    """Ejecuta el protocolo de verificacion post-generacion."""
    results = {}

    # V1: Conteo de headings
    headings = count_headings_by_level(doc_path)
    total_headings = sum(headings.values())
    results['V1_headings'] = {
        'total': total_headings,
        'by_level': headings,
        'status': 'PASS' if total_headings >= 130 else 'WARN' if total_headings >= 100 else 'FAIL'
    }

    # V2: Conteo de palabras
    word_count = count_words(doc_path)
    results['V2_words'] = {
        'total': word_count,
        'status': 'PASS' if word_count >= 105000 else 'WARN' if word_count >= 80000 else 'FAIL'
    }

    # V3: Tablas nativas
    table_count = count_tables(doc_path)
    results['V3_tables'] = {
        'total': table_count,
        'status': 'PASS' if table_count >= 65 else 'WARN' if table_count >= 50 else 'FAIL'
    }

    # V4: Pipe tables (artefactos)
    pipe_count = count_pipe_tables(doc_path)
    results['V4_pipe_tables'] = {
        'total': pipe_count,
        'status': 'PASS' if pipe_count == 0 else 'WARN' if pipe_count <= 3 else 'FAIL'
    }

    # V5: Marcadores [PENDIENTE]
    pending_count = count_pending_markers(doc_path)
    results['V5_pending'] = {
        'total': pending_count,
        'status': 'PASS' if pending_count <= 10 else 'WARN' if pending_count <= 20 else 'FAIL'
    }

    # V6: Parrafos cortos
    short_pct = percentage_short_paragraphs(doc_path, threshold=50)
    results['V6_short_paragraphs'] = {
        'percentage': short_pct,
        'status': 'PASS' if short_pct < 10 else 'WARN' if short_pct < 20 else 'FAIL'
    }

    # V7: Coherencia presupuestaria
    budget_ok = verify_budget_coherence(doc_path)
    results['V7_budget'] = {
        'coherent': budget_ok,
        'status': 'PASS' if budget_ok else 'WARN'
    }

    # V8: Artefactos markdown
    md_artifacts = count_markdown_artifacts(doc_path)
    results['V8_markdown'] = {
        'total': md_artifacts,
        'status': 'PASS' if md_artifacts == 0 else 'WARN' if md_artifacts <= 5 else 'FAIL'
    }

    # V9: Palabras por capitulo
    chapter_words = count_words_per_chapter(doc_path)
    chapters_below = sum(1 for ch, wc in chapter_words.items()
                         if wc < CHAPTER_MINIMUMS.get(ch, 0))
    results['V9_chapter_words'] = {
        'chapters': chapter_words,
        'below_minimum': chapters_below,
        'status': 'PASS' if chapters_below == 0 else 'WARN' if chapters_below <= 2 else 'FAIL'
    }

    # V10: Referencias APA
    ref_count = count_unique_references(doc_path)
    results['V10_references'] = {
        'total': ref_count,
        'status': 'PASS' if ref_count >= 25 else 'WARN' if ref_count >= 20 else 'FAIL'
    }

    # V11: Ortografia/acentos
    accent_errors = check_spanish_accents(doc_path)
    results['V11_accents'] = {
        'errors': accent_errors,
        'status': 'PASS' if accent_errors == 0 else 'WARN' if accent_errors <= 5 else 'FAIL'
    }

    return results
```

**Reporte de verificacion**: El servicio genera un archivo `VERIFICACION_F11.json` junto al DOCX con los resultados de todas las verificaciones. Si hay FAILs, el servicio intenta corregir automaticamente; si no puede, alerta al usuario.

---

### REGLAS COMPLEMENTARIAS DE CALIDAD

#### Ortografia y acentuacion — TOLERANCIA CERO

- **OBLIGATORIO**: Todos los textos DEBEN usar acentos espanoles correctos: a, e, i, o, u, n, u.
- Palabras criticas que SIEMPRE llevan acento: investigacion, formulacion, evaluacion, innovacion, cooperacion, poblacion, participacion, inclusion, intervencion, planificacion, articulacion, certificacion, capacitacion, sensibilizacion, comercializacion, implementacion, organizacion.
- **"Ano" (year) SIEMPRE con tilde en la n** para distinguir de "ano" (anus).
- Nombres propios: "Yanez" con tilde en la n.
- NUNCA generar texto sin acentos. Si el sistema de generacion no soporta acentos, aplicar `_restaurar_acentos()` como post-proceso obligatorio.

#### Formato de salida — SIN ARTEFACTOS MARKDOWN

- **PROHIBIDO**: `**texto**` (asteriscos para negrita). Usar formato nativo Word (bold run).
- **PROHIBIDO**: `## titulo` (hashes para headings). Usar estilos Heading 1/2/3/4 de Word.
- **PROHIBIDO**: `---` (lineas horizontales). Usar saltos de seccion o espaciado.
- **PROHIBIDO**: `> cita` (blockquotes markdown). Usar estilo Quote de Word o sangria.
- **PROHIBIDO**: `` `codigo` `` (backticks). Usar estilo Monospace o italic segun contexto.
- **PROHIBIDO**: `->` para flechas. Usar simbolo Unicode (→) o flecha tipografica.
- El documento final DEBE ser Word nativo limpio, sin artefactos de markup.

#### Anexos — CONTENIDO REAL, NO REFERENCIAS CRUZADAS

Regla cardinal: **Cada anexo DEBE contener su tabla, cuadro o instrumento completo y autocontenido.** Un anexo que solo dice "Ver Tabla X.Y en el Capitulo Z" NO es un anexo valido.

| Anexo | DEBE contener | NO puede ser |
|-------|--------------|--------------|
| A - Arbol Problemas/Objetivos | Tabla completa con 20 ramas (causas + consecuencias) Y arbol de objetivos invertido | "Ver Tabla 1.1" |
| B - Alternativas | Matriz multicriteria con puntajes por alternativa (min 5 criterios, 3 alternativas) | "Se evaluaron 3 alternativas" |
| C - Operacionalizacion | Tabla completa: Variable, Dimension, Indicador, Items, Escala, Fuente (todas las VD+VIs) | "Ver Tabla 6.1" |
| D - Consistencia | Tabla cruzada: Pregunta-Hipotesis-Variable-Indicador-Instrumento-Analisis (1 fila por OE) | "La consistencia se verifica en..." |
| E - Indicadores | Tabla SMART completa: Indicador, Definicion, Base, Meta, Fuente, Frecuencia, Responsable | "Ver Capitulo 3" |
| F - Marco Logico A.2 | Matriz A.2 completa: 4 niveles x 7 columnas (Impacto, Efectos, Productos, Actividades) | "Ver Tabla 8.2" |
| G - Presupuesto A.3 | Tabla presupuestal completa: Linea, Descripcion, Unidad, Cant, Precio, Total (TODAS las lineas) | "Total EUR 190,998" |
| H - Gantt | Tabla cronograma: Actividad x 24 meses con marcadores | "Ver Tabla 4.7" |
| I - Equipo | Tabla RRHH: Cargo, Perfil, Dedicacion, Meses, Salario, Total, Resultado | "El equipo consta de..." |
| J - Riesgos | Matriz: Riesgo, Probabilidad, Impacto, Nivel, Mitigacion (con colores rojo/amarillo/verde) | "Se identificaron 10 riesgos" |
| K - Ficha Legal A.4 | Formulario completo con todos los campos llenados o marcados [PENDIENTE] | Narrativa sobre la ONG |
| L - Ficha Financiera A.5 | Formulario con datos financieros reales o [PENDIENTE] | Resumen financiero |
| N - OE-RE-Acciones | Tabla consolidada: OE, Resultado, Accion, Recursos, Responsable, Plazo, Costo | "Ver secciones 4.2-4.6" |
| O - Instrumentos | Cuestionarios REALES con preguntas numeradas, escalas Likert, opciones de respuesta | Lista de 7 instrumentos |
| Q - Plan MEAL | Tabla: Indicador, Base, Meta, Frecuencia, Instrumento, Responsable, Reporte (18+ filas) | "Ver Tabla 11.1" |

#### Capitulo 12 — Naturaleza prospectiva

- El Capitulo 12 se titula "RESULTADOS ESPERADOS Y ANALISIS PROSPECTIVO" (no "Resultados y Discusion").
- Debe declarar explicitamente en su parrafo introductorio que el proyecto es ex-ante y los resultados son proyecciones basadas en evidencia y linea de base.
- Los resultados cuantitativos se presentan como metas con intervalos de confianza, no como hallazgos.

#### Reduccion de redundancia

- El arbol de problemas completo se presenta UNA vez en Seccion 1.2.2 y UNA vez en Anexo A. Las demas menciones son resumen de 1-2 lineas con referencia cruzada.
- Los OEs se listan completos UNA vez en Seccion 2.2. Las demas menciones usan formato abreviado ("OE1", "OE2") con referencia a la tabla original.
- La cadena de resultados se presenta completa UNA vez en Seccion 2.3. Las demas menciones son referencias.
- El Marco Logico A.2 completo aparece UNA vez en Seccion 8.3 y UNA vez en Anexo F.
- El presupuesto completo aparece UNA vez en Seccion 9.5.2 y UNA vez en Anexo G.

## 7. Reglas de Negocio

### 7.1 Estructura y Contenido

- **Estructura de 13 capitulos OBLIGATORIA**: El documento F11.1 DEBE seguir la estructura definida en la seccion 5. NO se permite omitir capitulos ni secciones.
- **Extension minima 105,000 palabras**: El documento rechaza generaciones menores a 80,000 palabras y alerta entre 80,000 y 105,000. El servicio debe implementar mecanismos de expansion automatica para capitulos que no alcanzan su minimo.
- **Todas las tablas de F0-F10 incluidas**: Cada tabla generada en las fases 0-10 debe aparecer en la seccion correspondiente del documento como tabla nativa Word.
- **130+ headings obligatorios**: Cada seccion y subseccion debe tener su heading nativo Word con formato RGB(0,51,102) Times New Roman bold.
- **65+ tablas nativas Word**: Todas las tablas usan `doc.add_table()` con estilo Table Grid, header azul #003366, texto blanco. Cero tablas pipe permitidas.
- **400+ parrafos >100 palabras**: Cada parrafo sigue la estructura asercion→evidencia→analisis→conexion. Parrafos <50 palabras no deben superar el 10% del total.
- **F11 lee datos reales, no regenera**: Los documentos finales leen del DataBus; no regeneran contenido que ya existe.

### 7.2 Datos de Autoria

- **Datos de autoria pendientes**: autor, director, institucion y facultad se inicializan como `"(pendiente -- completar)"`. El usuario DEBE completarlos manualmente.
- Titulo academico debe ser preciso, con variables del estudio (VD y VI).
- Abstract maximo 300 palabras.
- Palabras clave: 5-8 terminos MeSH o equivalentes.

### 7.3 Calidad Academica (REGLA 8)

- **Nivel consultor senior EuropeAid con PhD**: Todo parrafo debe leerse como escrito por un experto con 15+ anos de experiencia.
- **Datos cuantitativos en cada parrafo**: Prohibido parrafos narrativos sin al menos un dato numerico.
- **Referencias APA 7ma edicion**: Minimo 25 fuentes reales y verificables con DOI cuando sea posible.
- **Mecanismos causales explicitos**: Toda relacion X→Y debe explicitar el mecanismo por el cual X produce Y.
- **Cero filler academico**: Prohibidas frases como "Es importante mencionar que...", "Cabe destacar que...", "A continuacion se presenta...".
- **Cero terminologia interna del software**: Prohibido mencionar "RAG", "DataBus", "FORMULADOR", "prompt", "bloque", "LLM".
- Notas al pie para aclaraciones metodologicas y definiciones operacionales.

### 7.4 Estado del Arte (REGLA 7)

- **15 fichas de evidencia obligatorias**: La seccion 5.3 contiene 1 ficha por accion del proyecto (15 acciones tipicas).
- **400+ palabras por ficha**: Cada ficha con 6 componentes (Identificacion, Fundamentacion Teorica, Evidencia Empirica, Mecanismo Causal, Relevancia Local, Limitaciones).
- **6,000+ palabras minimas** solo para la seccion 5.3.
- **30+ referencias** solo para la seccion 5.3 (2 por ficha minimo).

### 7.5 Formato DOCX (REGLAS 2 y 4)

- **Headings nativos Word**: `doc.add_heading(level=N)` para todos los titulos. Color RGB(0,51,102). Font Times New Roman bold.
- **Tablas nativas Word**: `doc.add_table()` con estilo Table Grid. Header #003366 con texto blanco. Cero tablas pipe.
- **Parrafo introductorio** (80+ palabras) antes de cada tabla.
- **Parrafo analitico** (100+ palabras) despues de cada tabla.
- **Cero artefactos markdown**: Sin `**`, `##`, `---`, `>`, backticks, `->` en el texto del documento.

### 7.6 Prompts y RAG (REGLAS 5 y 6)

- **Prompts especializados por capitulo**: Cada uno de los 13 capitulos + preliminares + anexos tiene su propio prompt con claves DataBus, estructura, evidencia, restricciones, y profundidad.
- **char_budget RAG diferenciado**: Cap 5 recibe 15,000 chars, Cap 1/7/8 reciben 12,000, Cap 10-13 reciben 10,000, otros reciben 5,000-8,000.
- **Cero prompts genericos**: Prohibido usar "Genera el capitulo N con los datos del proyecto".

### 7.7 Verificaciones Post-Generacion (REGLA 9)

- **11 verificaciones automaticas** se ejecutan despues de generar el DOCX.
- **Archivo VERIFICACION_F11.json** se genera junto al documento con resultados de todas las verificaciones.
- **Correccion automatica** donde sea posible (acentos, pipe tables, parrafos cortos).
- **Alerta al usuario** para problemas que requieren intervencion manual (presupuesto, datos pendientes).
- **Rechazo y regeneracion** para documentos que no alcanzan los umbrales minimos criticos.

### 7.8 Operacion del Servicio

- El bloque es **no opcional** (`optional = False`).
- Los servicios de generacion DOCX leen TODAS las fases F0-F10 para construir el documento completo.
- La generacion DOCX es un proceso largo (100+ secciones con llamadas LLM individuales) que se ejecuta en hilo de fondo.
- Se verifica la frescura de artefactos upstream antes de generar.
- Los servicios incluyen restauracion automatica de acentos espanoles (`_restaurar_acentos`).
- **Costeo bottom-up obligatorio**: Todos los costos del presupuesto deben tener desglose unitario (unidad x cantidad x precio unitario). Costos referencia Bolivia (BOB→EUR ~7.85).
- **F5.3 >= F4.6**: El presupuesto total (F5.3) debe ser mayor o igual a la suma de costos por accion (F4.6). La verificacion post-generacion alerta si hay incoherencia.
- **F7 usa indicadores de F4.4**: El marco logico no inventa nuevos indicadores; usa los definidos en F4.4.

## 8. Esquema JSON de Metadata

```json
{
  "titulo": "string — titulo academico con VD y VI",
  "autor": "string — nombre completo o '(pendiente -- completar)'",
  "director": "string — nombre completo o '(pendiente -- completar)'",
  "institucion": "string — nombre de la universidad",
  "facultad": "string — nombre de la facultad",
  "programa": "string — nombre del programa de maestria",
  "pais": "string — pais del proyecto",
  "ong": "string — nombre de la ONG ejecutora",
  "ano": "integer — ano de presentacion",
  "abstract": "string — max 300 palabras",
  "abstract_en": "string — max 300 palabras en ingles",
  "palabras_clave": ["string — 5-8 terminos MeSH"],
  "keywords": ["string — 5-8 MeSH terms in English"],
  "estructura_capitulos": [
    {
      "numero": "integer",
      "titulo": "string",
      "palabras_minimas": "integer",
      "secciones": ["string — lista de secciones H2"]
    }
  ],
  "verificacion": {
    "headings_count": "integer",
    "words_count": "integer",
    "tables_count": "integer",
    "pipe_tables_count": "integer",
    "pending_markers_count": "integer",
    "short_paragraphs_pct": "float",
    "references_count": "integer",
    "markdown_artifacts_count": "integer",
    "status": "string — PASS | WARN | FAIL"
  }
}
```

## 9. Interaccion con el Usuario

El usuario interactua con F11 en el punto de interaccion #13 del Agente Maestro:

1. **Input requerido**: Autor, director, institucion, facultad, programa.
2. **Confirmacion de titulo**: El sistema propone un titulo academico basado en VD/VI; el usuario puede modificarlo.
3. **Generacion**: El usuario autoriza la generacion de los 3 documentos.
4. **Entrega**: El sistema entrega los archivos DOCX generados junto con el reporte de verificacion (VERIFICACION_F11.json).

**Mensajes al usuario durante la generacion:**
- "Generando Capitulo N de 13... ({palabras_acumuladas} palabras)"
- "Generando Anexo X de 21..."
- "Ejecutando verificacion de calidad..."
- "Documento completado: {palabras_totales} palabras, {headings} headings, {tablas} tablas."
- Si hay alertas: "ALERTA: {N} verificaciones requieren atencion. Ver VERIFICACION_F11.json."

## 10. Dependencias

### Dependencias de Fases

- **Requiere**: F0, F1, F2, F3, F4, F5, F6, F7, F8, F9, F10 (todas las fases anteriores completadas)
- **Bloquea**: Nada (F11 es la fase final)

### Dependencias de Servicios

- `fase11_tesis_service.py` — Servicio principal de generacion de tesis DOCX
- `fase11_docgen_service.py` — Servicio de generacion del Documento A.1 de solicitud
- `export_service.py` — Servicio de exportacion general
- `coherence_validator.py` — Validacion de coherencia presupuestal e indicadores
- `ai_service.py` — Servicio V2 de llamadas LLM (para prompts especializados por capitulo)
- `rag_service.py` — Servicio V2 de contexto RAG (con char_budget diferenciado)
- `llm_service.py` — Servicio V1 de llamadas LLM (fallback)

### Dependencias de Librerias

- `python-docx` — Generacion de DOCX nativo (headings, tablas, parrafos, estilos)
- `openai` / `anthropic` — Llamadas LLM para generacion de contenido por capitulo
- `keyring` — Gestion de credenciales API
