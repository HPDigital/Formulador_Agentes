---
name: skill-doc-referencias-anexos
description: >
  Genera la seccion de Referencias Bibliograficas (APA 7th, 25+ entradas) y 21 Anexos
  del documento de tesis. Los anexos incluyen matrices completas (consistencia, stakeholders,
  riesgos), instrumentos de recoleccion, presupuesto detallado, cronograma Gantt, marco
  logico oficial, fichas tecnicas, consentimiento informado, y documentos de soporte.
  Lee TODAS las keys del DataBus para compilar los anexos.
type: skill_documento
version: 1.0.0

capitulo: "anexos"
word_target: 15000
tablas_requeridas:
  - "Referencias bibliograficas APA 7 (25+ entradas)"
  - "Anexo 1: Matriz de consistencia completa"
  - "Anexo 2: Arbol de problemas (tabla expandida)"
  - "Anexo 3: Arbol de objetivos (tabla expandida)"
  - "Anexo 4: Matriz de stakeholders detallada"
  - "Anexo 5: Matriz de riesgos"
  - "Anexo 6: Marco logico oficial completo (A.2)"
  - "Anexo 7: Presupuesto detallado (A.3)"
  - "Anexo 8: Cronograma Gantt detallado"
  - "Anexo 9-12: Instrumentos de recoleccion de datos"
  - "Anexo 13: Consentimiento informado"
  - "Anexo 14: Operacionalizacion de variables"
  - "Anexo 15: Ficha legal (A.4)"
  - "Anexo 16: Ficha financiera (A.5)"
  - "Anexo 17-21: Documentos de soporte adicionales"
rag_budget: 8000

requires:
  - Keys.PROBLEMA
  - Keys.PROBLEMA_AMPLIADO
  - Keys.DONDE
  - Keys.QUIEN_QUE
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.CAUSAS_DIRECTAS
  - Keys.CAUSAS_ESTRUCTURALES
  - Keys.CONSECUENCIAS_DIRECTAS
  - Keys.CONSECUENCIAS_SISTEMICAS
  - Keys.SOLUCION_FINAL_TEXTO
  - Keys.VARIABLES_INDEPENDIENTES
  - Keys.VDP
  - Keys.VD_NOMBRE
  - Keys.VD_DEFINICION
  - Keys.VD_INDICADOR
  - Keys.F4_ANTECEDENTES
  - Keys.F4_INDICADORES
  - Keys.F4_SUSTENTO
  - Keys.F5_LOGFRAME
  - Keys.F5_ACTIVIDADES
  - Keys.F5_PRESUPUESTO_INTEGRAL
  - Keys.F6_MATRIZ_OPERACIONALIZACION
  - Keys.F7_MARCO_LOGICO
  - Keys.F8_PRESUPUESTO
  - Keys.F8_GANTT
  - Keys.F8_RRHH
  - Keys.F9_FICHA_LEGAL
  - Keys.F10_FICHA_FINANCIERA
  - Keys.F11_TESIS_METADATA
  - Keys.MATRIZ_CONSISTENCIA
  - Keys.INV_MUESTRA
  - Keys.INV_INSTRUMENTOS
  - Keys.INV_PLAN_ANALISIS
  - Keys.INV_ETICA
  - Keys.EU_CONDICIONES_FORMATEADAS
  - Keys.ONG_DATOS
  - Keys.PAIS
  - Keys.SECTOR
  - Keys.TITULO
  - Keys.DURACION_MESES
  - Keys.PRESUPUESTO_TOTAL
  - Keys.MONEDA

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "academic_literature"
  - "apa_citation_guide"
---

# Skill Doc Referencias y Anexos

## 1. Proposito

Generar dos secciones finales del documento de tesis:

1. **Referencias Bibliograficas**: Compilacion de TODAS las fuentes citadas en el documento, formateadas en APA 7ma edicion. Minimo 25 entradas unicas.

2. **Anexos (21 secciones)**: Documentos de soporte que complementan el cuerpo principal de la tesis. Incluyen matrices completas, instrumentos, presupuestos detallados, cronogramas, fichas oficiales y documentos de respaldo. Los anexos contienen las versiones completas y detalladas de tablas que en los capitulos aparecen resumidas.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

TODAS las keys del DataBus son potencialmente necesarias. Las principales:

| Clave DataBus | Usado en | Descripcion |
|---|---|---|
| `Keys.MATRIZ_CONSISTENCIA` | Anexo 1 | Matriz de consistencia completa |
| `Keys.CAUSAS_DIRECTAS`, `Keys.CAUSAS_ESTRUCTURALES`, `Keys.CONSECUENCIAS_*` | Anexos 2-3 | Arboles completos |
| `Keys.F7_MARCO_LOGICO` | Anexo 6 | Marco logico oficial A.2 |
| `Keys.F8_PRESUPUESTO` | Anexo 7 | Presupuesto detallado A.3 |
| `Keys.F8_GANTT` | Anexo 8 | Cronograma Gantt |
| `Keys.INV_INSTRUMENTOS` | Anexos 9-12 | Instrumentos de recoleccion |
| `Keys.INV_ETICA` | Anexo 13 | Consentimiento informado |
| `Keys.F6_MATRIZ_OPERACIONALIZACION` | Anexo 14 | Operacionalizacion variables |
| `Keys.F9_FICHA_LEGAL` | Anexo 15 | Ficha legal A.4 |
| `Keys.F10_FICHA_FINANCIERA` | Anexo 16 | Ficha financiera A.5 |
| `Keys.F4_ANTECEDENTES`, `Keys.F4_SUSTENTO` | Referencias | Fuentes bibliograficas |
| `Keys.F5_LOGFRAME`, `Keys.F5_ACTIVIDADES` | Anexos 6, 8 | Logframe y actividades |
| `Keys.F8_RRHH` | Anexo 17 | Recursos humanos |
| `Keys.ONG_DATOS` | Anexo 18 | Perfil organizacional |
| `Keys.EU_CONDICIONES_FORMATEADAS` | Anexo 19 | Condiciones convocatoria |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Referencias + 21 Anexos | document buffer | 15,000+ palabras con 21+ tablas |

## 3. Prompt Especializado — Referencias

```
SECCION: REFERENCIAS BIBLIOGRAFICAS
FORMATO: APA 7ma Edicion (American Psychological Association, 7th ed.)
MINIMO: 25 referencias unicas

FUENTES DE REFERENCIAS:
1. Del marco teorico (Keys.F4_ANTECEDENTES, Keys.F4_SUSTENTO):
   - Extraer autores, anos, titulos de los antecedentes recopilados
   - Incluir fichas de evidencia del estado del arte

2. De la metodologia (referencias metodologicas estandar):
   - Hernandez-Sampieri, R., Fernandez-Collado, C., & Baptista-Lucio, P. (2014).
     Metodologia de la investigacion (6a ed.). McGraw-Hill.
   - Creswell, J. W., & Creswell, J. D. (2018). Research design: Qualitative,
     quantitative, and mixed methods approaches (5th ed.). SAGE.
   - Bryman, A. (2016). Social research methods (5th ed.). Oxford University Press.

3. De marcos institucionales:
   - Documentos EU: reglamentos IVCDCI, guias PCM, manuales GCP
   - Documentos ODS: Agenda 2030, informes PNUD
   - Documentos nacionales: PDES, planes sectoriales, leyes citadas

4. De la RAG context:
   - Fuentes acadamicas recuperadas durante la generacion de capitulos
   - Informes de organismos internacionales (BM, BID, CEPAL, OMS, UNESCO)

REGLAS APA 7:
- Articulo de revista: Autor, A. A., & Autor, B. B. (Ano). Titulo del articulo.
  Nombre de la Revista, volumen(numero), paginas. https://doi.org/xxx
- Libro: Autor, A. A. (Ano). Titulo del libro (Xma ed.). Editorial.
- Informe institucional: Organizacion. (Ano). Titulo del informe.
  https://url
- Pagina web: Autor/Organizacion. (Ano, fecha). Titulo. Sitio Web.
  https://url
- Ordenar alfabeticamente por apellido del primer autor
- Sangria francesa (hanging indent) de 1.27 cm
- Interlineado doble

COMPOSICION OBLIGATORIA DE REFERENCIAS (minimo 25):
- 8+ articulos academicos (revistas indexadas)
- 5+ libros o capitulos de libro
- 5+ informes institucionales (ONU, BM, EU, gobierno)
- 3+ documentos legales/normativos
- 2+ tesis o disertaciones
- 2+ fuentes electronicas (bases de datos, sitios oficiales)

PROHIBIDO:
- Referencias inventadas (autores, titulos o anos ficticios)
- URLs rotas o genéricas (ejemplo.com)
- Mezclar formatos APA 6 y APA 7
- Wikipedia, blogs, fuentes no academicas como referencia principal
- Duplicados (misma fuente con formato diferente)
```

## 4. Prompt Especializado — Anexos

```
SECCION: ANEXOS (21 secciones)
EXTENSION TOTAL: 12,000+ palabras (las tablas completas son extensas)

CONTEXTO RAG: {rag_context} (budget: 8,000 chars)

=== ANEXO 1: MATRIZ DE CONSISTENCIA COMPLETA ===
Fuente: Keys.MATRIZ_CONSISTENCIA
Contenido: Tabla cruzada completa:
| Problema | OG | OE | Hipotesis | Variables | Dimensiones | Indicadores | Metodologia | Instrumentos |
Incluir TODAS las filas (1 por OE + 1 fila de OG). Version expandida de la
tabla del capitulo de metodologia.

=== ANEXO 2: ARBOL DE PROBLEMAS EXPANDIDO ===
Fuente: Keys.CAUSAS_DIRECTAS, Keys.CAUSAS_ESTRUCTURALES, Keys.CONSECUENCIAS_*
Contenido: Tabla de 20+ ramas con descripcion ampliada de cada causa/efecto
(150+ palabras por rama), evidencia cuantitativa, y conexion con las variables
de estudio. Incluir narrativa causal entre niveles.

=== ANEXO 3: ARBOL DE OBJETIVOS EXPANDIDO ===
Fuente: Keys.OG_FINAL, Keys.OES_FINALES, inversion del arbol de problemas
Contenido: Inversion logica del arbol de problemas → arbol de objetivos.
Para cada rama: objetivo derivado, indicador de logro, medio de verificacion.

=== ANEXO 4: MATRIZ DE STAKEHOLDERS DETALLADA ===
Fuente: Keys.ONG_DATOS, Keys.DONDE, Keys.QUIEN_QUE
Contenido: Tabla expandida con 12+ actores:
| Actor | Tipo | Contacto | Interes | Influencia | Poder | Estrategia | Riesgo |
Incluir analisis de poder/interes (matriz 2x2) y plan de gestion de cada actor.

=== ANEXO 5: MATRIZ DE RIESGOS ===
Fuente: Keys.F5_LOGFRAME (supuestos), contexto PESTEL
Contenido:
| # | Riesgo | Probabilidad (1-5) | Impacto (1-5) | Nivel | Estrategia mitigacion | Responsable | Indicador alerta |
Minimo 10 riesgos en categorias: tecnico, operativo, financiero, politico, ambiental, social.

=== ANEXO 6: MARCO LOGICO OFICIAL COMPLETO (A.2) ===
Fuente: Keys.F7_MARCO_LOGICO
Contenido: Reproduccion EXACTA del marco logico oficial en formato tabular completo:
| Nivel | Descripcion | Indicadores IOV | Fuentes Verificacion | Supuestos |
| Objetivo General | {OG} | {IOV_OG} | {FV_OG} | {sup} |
| OE1 | {OE1} | {IOV1} | {FV1} | {sup1} |
| RE1.1 | {RE1.1} | {IOV_RE} | {FV_RE} | {sup} |
| A1.1.1 | {actividad} | {medios} | {costos} | {sup} |
| ... | (COMPLETO, sin omisiones) |

=== ANEXO 7: PRESUPUESTO DETALLADO (A.3) ===
Fuente: Keys.F8_PRESUPUESTO, Keys.F5_PRESUPUESTO_INTEGRAL
Contenido: Presupuesto desglosado por linea presupuestaria:
| Linea | Concepto | Unidad | Cantidad | Costo unitario | Subtotal | Cofinanciacion | EU | ONG |
Incluir: recursos humanos, viajes, equipos, subcontratos, otros costos directos,
costos indirectos. Totales por OE y total general. Moneda: {MONEDA} y EUR.

=== ANEXO 8: CRONOGRAMA GANTT DETALLADO ===
Fuente: Keys.F8_GANTT
Contenido: Gantt completo con TODAS las actividades:
| Cod | Actividad | Responsable | M1 | M2 | ... | M{DURACION_MESES} | Hitos |
Usar "XX" para meses activos. Incluir hitos de verificacion.

=== ANEXO 9: INSTRUMENTO 1 — CUESTIONARIO/ENCUESTA ===
Fuente: Keys.INV_INSTRUMENTOS[0]
Contenido: Instrumento completo con:
- Ficha tecnica (poblacion, muestra, items, escalas, validez, confiabilidad)
- Instrucciones para el encuestador/participante
- Items completos organizados por dimension/variable
- Escalas de respuesta
- Hoja de registro

=== ANEXO 10: INSTRUMENTO 2 — GUIA DE ENTREVISTA/OBSERVACION ===
Fuente: Keys.INV_INSTRUMENTOS[1] (si existe)
Contenido: Guia semiestructurada o ficha de observacion completa.

=== ANEXO 11: INSTRUMENTO 3 — FICHA DE REGISTRO/LISTA DE COTEJO ===
Fuente: Keys.INV_INSTRUMENTOS[2] (si existe)

=== ANEXO 12: INSTRUMENTO 4 — PRUEBA/TEST (si aplica) ===
Fuente: Keys.INV_INSTRUMENTOS[3] (si existe)

=== ANEXO 13: CONSENTIMIENTO INFORMADO ===
Fuente: Keys.INV_ETICA
Contenido: Formulario completo de consentimiento informado:
- Titulo del estudio: {TITULO}
- Investigador principal: de Keys.F11_TESIS_METADATA
- Proposito del estudio (parrafo explicativo)
- Procedimientos (que se le pedira al participante)
- Riesgos y beneficios
- Confidencialidad y anonimato
- Voluntariedad y derecho a retirarse
- Contacto del investigador
- Firma del participante y fecha
- Firma del investigador y fecha

=== ANEXO 14: MATRIZ DE OPERACIONALIZACION DE VARIABLES ===
Fuente: Keys.F6_MATRIZ_OPERACIONALIZACION
Contenido: Tabla completa expandida:
| Variable | Tipo | Definicion conceptual | Definicion operacional | Dimensiones | Indicadores | Items | Instrumento | Escala |

=== ANEXO 15: FICHA LEGAL (A.4) ===
Fuente: Keys.F9_FICHA_LEGAL
Contenido: Reproduccion de la ficha legal del proyecto con todos los campos.

=== ANEXO 16: FICHA FINANCIERA (A.5) ===
Fuente: Keys.F10_FICHA_FINANCIERA
Contenido: Reproduccion de la ficha financiera con capacidad financiera de la ONG.

=== ANEXO 17: ORGANIGRAMA Y PERFILES RRHH ===
Fuente: Keys.F8_RRHH
Contenido: Estructura organizacional del proyecto con:
- Organigrama jerarquico
- Perfil de cada cargo: titulo, funciones, requisitos, dedicacion, costo mensual

=== ANEXO 18: PERFIL ORGANIZACIONAL DE LA ONG ===
Fuente: Keys.ONG_DATOS
Contenido: Datos completos de la ONG ejecutora:
- Datos legales, mision, vision, experiencia, capacidades, proyectos previos

=== ANEXO 19: EXTRACTO DE LA CONVOCATORIA EU ===
Fuente: Keys.EU_CONDICIONES_FORMATEADAS
Contenido: Extracto relevante de la convocatoria con condiciones de elegibilidad,
prioridades tematicas y criterios de evaluacion.

=== ANEXO 20: PLAN DE MONITOREO Y EVALUACION (MEAL) ===
Fuente: Keys.F5_LOGFRAME, Keys.F4_INDICADORES
Contenido: Plan MEAL completo:
| Indicador | Frecuencia | Responsable | Instrumento | Fuente datos | Reporte |
Incluir: indicadores de proceso, resultado e impacto. Hitos de evaluacion.

=== ANEXO 21: GLOSARIO TECNICO EXPANDIDO ===
Fuente: Compilacion de todo el documento
Contenido: Glosario expandido (50+ terminos) con definiciones tecnicas completas
agrupadas por categoria: PCM, metodologia, sector, EU, estadistica.

PROHIBIDO:
- Anexos vacios o con contenido placeholder
- Tablas con menos de 5 filas sustantivas
- Instrumentos incompletos (sin items reales)
- Referencias inventadas o con datos ficticios
- Presupuestos o cronogramas diferentes a los del DataBus (Regla 6)
```

## 5. Reglas de Calidad

1. Referencias: minimo 25, todas en formato APA 7 correcto, sin duplicados
2. Anexo 6 (marco logico) IDENTICO a Keys.F7_MARCO_LOGICO
3. Anexo 7 (presupuesto) IDENTICO a Keys.F8_PRESUPUESTO
4. Anexo 8 (Gantt) IDENTICO a Keys.F8_GANTT
5. Instrumentos completos con items reales, no placeholders
6. Consentimiento informado con todos los elementos eticos
7. Cada anexo autocontenido — debe poder leerse independientemente
8. Todas las tablas con encabezados completos y notas al pie cuando aplique

## 6. Validacion

- [ ] 25+ referencias APA 7 unicas y correctamente formateadas
- [ ] 8+ articulos academicos en las referencias
- [ ] 21 anexos completos (ningun anexo vacio)
- [ ] Anexo 1: Matriz de consistencia con TODOS los OEs
- [ ] Anexo 6: Marco logico = F7_MARCO_LOGICO exacto
- [ ] Anexo 7: Presupuesto = F8_PRESUPUESTO exacto
- [ ] Anexo 8: Gantt = F8_GANTT exacto
- [ ] Anexos 9-12: Al menos 2 instrumentos completos con items reales
- [ ] Anexo 13: Consentimiento informado con firma y todos los elementos
- [ ] 15,000+ palabras totales en la seccion
