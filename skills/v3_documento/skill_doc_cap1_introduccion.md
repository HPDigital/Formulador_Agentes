---
name: skill-doc-cap1-introduccion
description: >
  Genera Capitulo I — Introduccion y Antecedentes. Incluye antecedentes del problema
  (contexto internacional, nacional, local), planteamiento del problema con arbol de
  problemas, delimitacion (territorial, poblacional, temporal, tematica), preguntas de
  investigacion, y justificacion del estudio (social, cientifica, practica). Produce
  tablas de arbol de problemas (20 ramas), delimitacion (4 dimensiones) y preguntas
  de investigacion.
type: skill_documento
version: 1.0.0

capitulo: "1"
word_target: 6000
tablas_requeridas:
  - "Arbol de problemas (20 ramas: 5 causas directas, 5 estructurales, 5 consecuencias directas, 5 sistemicas)"
  - "Delimitacion del problema (4 dimensiones: territorial, poblacional, temporal, tematica)"
  - "Preguntas de investigacion (1 central + 1 por OE)"
rag_budget: 12000

requires:
  - Keys.PROBLEMA
  - Keys.PROBLEMA_AMPLIADO
  - Keys.DONDE
  - Keys.QUIEN_QUE
  - Keys.F0_DEPARTAMENTO
  - Keys.F0_PROVINCIA
  - Keys.F0_CANTON
  - Keys.CAUSAS_DIRECTAS
  - Keys.CAUSAS_ESTRUCTURALES
  - Keys.CONSECUENCIAS_DIRECTAS
  - Keys.CONSECUENCIAS_SISTEMICAS
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.SOLUCION_JUSTIFICACION
  - Keys.F4_ANTECEDENTES
  - Keys.EU_CONDICIONES_FORMATEADAS
  - Keys.ONG_DATOS
  - Keys.DURACION_MESES

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "ods_indicators"
  - "country_statistics"
  - "eu_policy_frameworks"
---

# Skill Doc Cap 1 — Introduccion y Antecedentes

## 1. Proposito

Generar el Capitulo I completo del documento de tesis, que establece el contexto, problema, delimitacion y justificacion del proyecto de investigacion. Este capitulo es la puerta de entrada al documento y debe convencer al lector de la relevancia y pertinencia del estudio.

Estructura interna obligatoria (7 secciones principales, 10 subsecciones):

- 1.1 Antecedentes del problema (2,000+ palabras)
  - 1.1.1 Contexto internacional y regional
  - 1.1.2 Situacion nacional y local relevante
  - 1.1.3 Acciones previas de la ONG y lecciones aprendidas
- 1.2 Planteamiento del problema (2,500+ palabras)
  - 1.2.1 Descripcion del problema central
  - 1.2.2 Arbol de problemas: causas y efectos (TABLA)
  - 1.2.3 Magnitud e impacto del problema (evidencia cuantitativa)
- 1.3 Delimitacion del problema (TABLA)
- 1.4 Formulacion del problema (pregunta central)
- 1.5 Preguntas secundarias de investigacion (TABLA)
- 1.6 Justificacion del estudio
  - 1.6.1 Relevancia social
  - 1.6.2 Relevancia cientifica y academica
  - 1.6.3 Relevancia practica (alineacion EU)
- 1.7 Estructura del documento

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central identificado |
| `Keys.PROBLEMA_AMPLIADO` (`datos.f0.problema_ampliado`) | `str` | Descripcion ampliada del problema |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Localizacion geografica |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo |
| `Keys.F0_DEPARTAMENTO` (`datos.f0.departamento`) | `str` | Departamento |
| `Keys.F0_PROVINCIA` (`datos.f0.provincia`) | `str` | Provincia |
| `Keys.F0_CANTON` (`datos.f0.canton`) | `str` | Canton/municipio |
| `Keys.CAUSAS_DIRECTAS` (`datos.f1.causas_directas`) | `list[str]` | 5+ causas directas |
| `Keys.CAUSAS_ESTRUCTURALES` (`datos.f1.causas_estructurales`) | `list[str]` | 5+ causas estructurales |
| `Keys.CONSECUENCIAS_DIRECTAS` (`datos.f1.consecuencias_directas`) | `list[str]` | 5+ consecuencias directas |
| `Keys.CONSECUENCIAS_SISTEMICAS` (`datos.f1.consecuencias_sistemicas`) | `list[str]` | 5+ consecuencias sistemicas |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.SOLUCION_JUSTIFICACION` (`datos.f2.solucion_justificacion`) | `str` | Justificacion de la solucion |
| `Keys.F4_ANTECEDENTES` (`datos.f4.antecedentes`) | `list[dict]` | Antecedentes de investigacion |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`datos.eu.condiciones_formateadas`) | `str` | Condiciones de convocatoria EU |
| `Keys.ONG_DATOS` (`datos.ong.datos`) | `dict` | Datos de la ONG ejecutora |
| `Keys.DURACION_MESES` (`proyecto.duracion_meses`) | `int` | Duracion del proyecto |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Capitulo 1 completo | document buffer | 7 secciones con 3 tablas nativas Word |

## 3. Prompt Especializado

```
CAPITULO: 1 — INTRODUCCION Y ANTECEDENTES
EXTENSION MINIMA: 6,000+ palabras
CLAVES DATABUS:
  Keys.PROBLEMA — "{PROBLEMA}"
  Keys.PROBLEMA_AMPLIADO — "{PROBLEMA_AMPLIADO}"
  Keys.DONDE — "{DONDE}"
  Keys.QUIEN_QUE — "{QUIEN_QUE}"
  Keys.F0_DEPARTAMENTO — "{F0_DEPARTAMENTO}"
  Keys.F0_PROVINCIA — "{F0_PROVINCIA}"
  Keys.F0_CANTON — "{F0_CANTON}"
  Keys.CAUSAS_DIRECTAS — {CAUSAS_DIRECTAS}
  Keys.CAUSAS_ESTRUCTURALES — {CAUSAS_ESTRUCTURALES}
  Keys.CONSECUENCIAS_DIRECTAS — {CONSECUENCIAS_DIRECTAS}
  Keys.CONSECUENCIAS_SISTEMICAS — {CONSECUENCIAS_SISTEMICAS}
  Keys.OG_FINAL — "{OG_FINAL}"
  Keys.OES_FINALES — {OES_FINALES}
  Keys.SOLUCION_JUSTIFICACION — "{SOLUCION_JUSTIFICACION}"
  Keys.F4_ANTECEDENTES — {F4_ANTECEDENTES}
  Keys.EU_CONDICIONES_FORMATEADAS — "{EU_CONDICIONES}"
  Keys.ONG_DATOS — {ONG_DATOS}
  Keys.DURACION_MESES — {DURACION_MESES}

CONTEXTO RAG: {rag_context} (budget: 12,000 chars)
RAG QUERY: "antecedentes problema {PROBLEMA} contexto internacional ODS indicadores
  {F0_DEPARTAMENTO} estadisticas nacionales desarrollo social"

INSTRUCCIONES POR SECCION:

=== 1.1 ANTECEDENTES DEL PROBLEMA (2,000+ palabras) ===

1.1.1 Contexto internacional y regional (800+ palabras):
- Abrir con datos globales del fenomeno vinculado a "{PROBLEMA}" — cifras ODS, informes
  PNUD/BM/CEPAL de los ultimos 3 anos
- Mencionar instrumentos EU relevantes: Global Gateway, EU-LAC, IVCDCI
- Incluir al menos 3 indicadores cuantitativos con fuente y ano
- Comparar la situacion regional (America Latina) con promedios globales
- Citar al menos 2 fuentes primarias (informes, bases de datos)

1.1.2 Situacion nacional y local relevante (800+ palabras):
- Datos nacionales del pais extraidos de Keys.DONDE
- Indicadores departamentales de "{F0_DEPARTAMENTO}" — INE, censos, encuestas de hogares
- Brechas especificas del municipio "{F0_CANTON}" respecto a promedios nacionales
- Politicas publicas relevantes (PDES, planes sectoriales)
- Incluir al menos 4 cifras cuantitativas con fuente

1.1.3 Acciones previas de la ONG y lecciones aprendidas (500+ palabras):
- Extraer de Keys.ONG_DATOS: experiencia previa, proyectos anteriores, capacidades
- Lecciones aprendidas documentadas de intervenciones similares
- Si no hay datos ONG, usar experiencia general del sector en la zona
- Conectar las lecciones con el diseno del proyecto actual

=== 1.2 PLANTEAMIENTO DEL PROBLEMA (2,500+ palabras) ===

1.2.1 Descripcion del problema central (800+ palabras):
- Presentar "{PROBLEMA}" como fenomeno observable y medible
- Usar "{PROBLEMA_AMPLIADO}" para profundizar la descripcion
- Anclar en datos concretos de "{DONDE}" con cifras de poblacion afectada
- Describir la cadena causal sin usar la tabla (narrativa fluida)
- Identificar la brecha entre situacion actual y situacion deseada

1.2.2 Arbol de problemas: causas y efectos (1,000+ palabras + TABLA):
- TABLA OBLIGATORIA con 20 ramas exactas:
  | Nivel | Tipo | Descripcion |
  |-------|------|-------------|
  | Causa estructural 1 | Raiz profunda | {CAUSAS_ESTRUCTURALES[0]} |
  | Causa estructural 2 | Raiz profunda | {CAUSAS_ESTRUCTURALES[1]} |
  | ... (5 estructurales) |
  | Causa directa 1 | Inmediata | {CAUSAS_DIRECTAS[0]} |
  | ... (5 directas) |
  | PROBLEMA CENTRAL | --- | {PROBLEMA} |
  | Consecuencia directa 1 | Inmediata | {CONSECUENCIAS_DIRECTAS[0]} |
  | ... (5 directas) |
  | Consecuencia sistemica 1 | Largo plazo | {CONSECUENCIAS_SISTEMICAS[0]} |
  | ... (5 sistemicas) |
- Despues de la tabla: narrativa explicando relaciones causales entre niveles
- Usar conectores causales: "genera", "provoca", "se manifiesta en"

1.2.3 Magnitud e impacto del problema (700+ palabras):
- Cuantificar la poblacion afectada con datos demograficos
- Presentar indicadores de linea base con ano y fuente
- Proyectar impacto si el problema no se atiende (escenario contrafactual)
- Usar datos RAG para evidencia cuantitativa adicional

=== 1.3 DELIMITACION DEL PROBLEMA (600+ palabras + TABLA) ===

TABLA OBLIGATORIA:
| Dimension | Delimitacion | Detalle |
|-----------|-------------|---------|
| Territorial | {F0_DEPARTAMENTO}, {F0_PROVINCIA}, {F0_CANTON} | Area geografica, extension, accesibilidad |
| Poblacional | {QUIEN_QUE} | Tamano, caracteristicas demograficas, criterios inclusion |
| Temporal | {DURACION_MESES} meses | Fecha inicio estimada, fases del proyecto |
| Tematica | {PROBLEMA} | Variables de estudio, alcance disciplinar |

Narrativa: justificar cada dimension de delimitacion con argumentos metodologicos.

=== 1.4 FORMULACION DEL PROBLEMA (300+ palabras) ===

- Formular UNA pregunta central de investigacion derivada de "{PROBLEMA}"
- La pregunta debe vincular: variable dependiente, poblacion ({QUIEN_QUE}),
  localizacion ({DONDE}), y horizonte temporal ({DURACION_MESES} meses)
- Formato: "¿En que medida [intervencion/solucion] contribuye a [cambio esperado]
  en [poblacion] de [lugar] durante [periodo]?"

=== 1.5 PREGUNTAS SECUNDARIAS (300+ palabras + TABLA) ===

TABLA OBLIGATORIA:
| # | Objetivo Especifico | Pregunta de Investigacion |
|---|---------------------|--------------------------|
| 1 | {OES_FINALES[0]} | ¿...? |
| 2 | {OES_FINALES[1]} | ¿...? |
| ... | (1 pregunta por OE) |

Cada pregunta debe ser investigable, medible y alineada con su OE correspondiente.

=== 1.6 JUSTIFICACION DEL ESTUDIO (1,500+ palabras) ===

1.6.1 Relevancia social (500+ palabras):
- Poblacion beneficiaria directa e indirecta con cifras
- Contribucion a reduccion de brechas sociales especificas
- Alineacion con ODS (identificar 2-3 ODS y metas especificas)

1.6.2 Relevancia cientifica y academica (500+ palabras):
- Vacio en la literatura que el estudio llena
- Contribucion metodologica (diseno cuasi-experimental en contexto de desarrollo)
- Generacion de evidencia replicable para intervenciones similares

1.6.3 Relevancia practica — alineacion EU (500+ palabras):
- Alineacion con prioridades de la convocatoria EU (Keys.EU_CONDICIONES)
- Contribucion a politicas publicas nacionales
- Sostenibilidad post-proyecto y escalabilidad

=== 1.7 ESTRUCTURA DEL DOCUMENTO (500+ palabras) ===

Describir brevemente cada uno de los 13 capitulos del documento y como se articulan.

PROHIBIDO:
- Desarrollar el marco teorico (Capitulo 5)
- Detallar la metodologia (Capitulo 6)
- Presentar el marco logico completo (Capitulo 8)
- Parrafos genericos sin datos concretos del proyecto
- Frases de relleno: "Es importante mencionar...", "Cabe destacar..."

PROFUNDIDAD:
Cada parrafo debe anclar en datos concretos — nombres de comunidades,
cifras poblacionales, indicadores especificos del proyecto. Minimo 150
palabras por parrafo academico.
```

## 4. Reglas de Calidad

1. Todas las causas y consecuencias del DataBus deben aparecer en la tabla del arbol de problemas (20 ramas)
2. La tabla de delimitacion debe tener exactamente 4 dimensiones con datos reales del proyecto
3. Debe haber exactamente 1 pregunta de investigacion por OE + 1 pregunta central
4. Cada subseccion de justificacion debe tener al menos 500 palabras con evidencia
5. Los datos cuantitativos deben tener fuente y ano (formato APA 7)
6. El contexto RAG (12,000 chars) debe usarse para evidencia internacional y nacional

## 5. Validacion

- [ ] 6,000+ palabras totales
- [ ] 3 tablas nativas Word: arbol problemas, delimitacion, preguntas investigacion
- [ ] Arbol de problemas con 20 ramas (5+5+5+5)
- [ ] Al menos 10 cifras cuantitativas con fuente
- [ ] 1 pregunta central + 1 por cada OE
- [ ] Todas las causas/consecuencias del DataBus presentes
- [ ] Sin frases de relleno prohibidas
