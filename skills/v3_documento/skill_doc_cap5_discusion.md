---
name: skill-doc-cap5-discusion
description: >
  Genera Capitulo V — Discusion: Diagnostico Territorial, Linea Base, Stakeholders,
  Analisis PESTEL y Resultados Proyectados. Cruza datos de TODAS las fases para
  construir un analisis integrado del contexto de intervencion, mapeo de actores,
  analisis del entorno y proyeccion de resultados esperados vs linea base. Requiere
  RAG budget alto (12,000 chars) para datos territoriales y socioeconomicos.
type: skill_documento
version: 1.0.0

capitulo: "5"
word_target: 8000
tablas_requeridas:
  - "Diagnostico territorial (indicadores socioeconomicos de la zona: educacion, salud, economia, infraestructura)"
  - "Linea base (indicador, valor actual, fuente, ano, meta proyecto)"
  - "Mapeo de stakeholders (actor, tipo, interes, influencia, estrategia de participacion)"
  - "Analisis PESTEL (factor, descripcion, impacto en el proyecto, oportunidad/amenaza)"
  - "Resultados proyectados vs linea base (indicador, baseline, meta, cambio esperado %)"
rag_budget: 12000

requires:
  - Keys.PROBLEMA
  - Keys.PROBLEMA_AMPLIADO
  - Keys.DONDE
  - Keys.QUIEN_QUE
  - Keys.F0_DEPARTAMENTO
  - Keys.F0_PROVINCIA
  - Keys.F0_CANTON
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.CAUSAS_DIRECTAS
  - Keys.CAUSAS_ESTRUCTURALES
  - Keys.CONSECUENCIAS_DIRECTAS
  - Keys.CONSECUENCIAS_SISTEMICAS
  - Keys.F4_ANTECEDENTES
  - Keys.F4_INDICADORES
  - Keys.F5_LOGFRAME
  - Keys.F5_ACTIVIDADES
  - Keys.F7_MARCO_LOGICO
  - Keys.F8_PRESUPUESTO
  - Keys.F8_GANTT
  - Keys.EU_CONDICIONES_FORMATEADAS
  - Keys.ONG_DATOS
  - Keys.PAIS
  - Keys.SECTOR
  - Keys.VDP
  - Keys.VARIABLES_INDEPENDIENTES
  - Keys.SOLUCION_FINAL_TEXTO
  - Keys.SOLUCION_JUSTIFICACION

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "country_statistics"
  - "territorial_data"
  - "stakeholder_analysis"
  - "pestel_frameworks"
---

# Skill Doc Cap 5 — Discusion: Diagnostico, Linea Base, Stakeholders, PESTEL

## 1. Proposito

Generar el capitulo de discusion que integra el diagnostico territorial del area de intervencion, la linea base del proyecto, el mapeo de actores involucrados, el analisis del entorno (PESTEL) y la proyeccion de resultados esperados. Este capitulo cruza datos de TODAS las fases anteriores para construir una vision integrada del contexto de intervencion.

Estructura interna obligatoria:

- 7.1 Diagnostico territorial (2,000+ palabras)
  - 7.1.1 Contexto socioeconomico del area de intervencion
  - 7.1.2 Indicadores clave del territorio (TABLA)
  - 7.1.3 Brechas identificadas respecto a promedios nacionales
- 7.2 Linea base del proyecto (1,500+ palabras)
  - 7.2.1 Indicadores de linea base por OE (TABLA)
  - 7.2.2 Metodologia de levantamiento de linea base
- 7.3 Mapeo de stakeholders (1,500+ palabras)
  - 7.3.1 Actores clave: beneficiarios, socios, instituciones (TABLA)
  - 7.3.2 Estrategia de participacion y gestion de relaciones
- 7.4 Analisis PESTEL (2,000+ palabras)
  - 7.4.1 Factores politicos
  - 7.4.2 Factores economicos
  - 7.4.3 Factores sociales
  - 7.4.4 Factores tecnologicos
  - 7.4.5 Factores ambientales (ecologicos)
  - 7.4.6 Factores legales
  - 7.4.7 Tabla PESTEL consolidada (TABLA)
- 7.5 Resultados proyectados (1,000+ palabras)
  - 7.5.1 Escenario de cambio esperado (baseline → endline)
  - 7.5.2 Tabla comparativa baseline vs meta (TABLA)

**Nota sobre numeracion**: En la tesis de 13 capitulos, este contenido corresponde al Capitulo 7 (Diagnostico y Formulacion). Esta skill genera ese contenido.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.PROBLEMA` | `str` | Problema central |
| `Keys.PROBLEMA_AMPLIADO` | `str` | Descripcion ampliada |
| `Keys.DONDE` | `str` | Localizacion |
| `Keys.QUIEN_QUE` | `str` | Poblacion objetivo |
| `Keys.F0_DEPARTAMENTO` | `str` | Departamento |
| `Keys.F0_PROVINCIA` | `str` | Provincia |
| `Keys.F0_CANTON` | `str` | Canton/municipio |
| `Keys.OG_FINAL` | `str` | Objetivo general |
| `Keys.OES_FINALES` | `list[str]` | Objetivos especificos |
| `Keys.CAUSAS_DIRECTAS` | `list[str]` | Causas directas |
| `Keys.CAUSAS_ESTRUCTURALES` | `list[str]` | Causas estructurales |
| `Keys.CONSECUENCIAS_DIRECTAS` | `list[str]` | Consecuencias directas |
| `Keys.CONSECUENCIAS_SISTEMICAS` | `list[str]` | Consecuencias sistemicas |
| `Keys.F4_ANTECEDENTES` | `list[dict]` | Antecedentes |
| `Keys.F4_INDICADORES` | `list[dict]` | Indicadores |
| `Keys.F5_LOGFRAME` | `dict` | Marco logico |
| `Keys.F7_MARCO_LOGICO` | `dict` | Marco logico oficial |
| `Keys.F8_PRESUPUESTO` | `dict` | Presupuesto |
| `Keys.F8_GANTT` | `dict` | Cronograma |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU |
| `Keys.ONG_DATOS` | `dict` | Datos ONG |
| `Keys.PAIS` | `str` | Pais |
| `Keys.SECTOR` | `str` | Sector |
| `Keys.VDP` | `str` | Variable dependiente principal |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | Variables independientes |
| `Keys.SOLUCION_FINAL_TEXTO` | `str` | Solucion seleccionada |
| `Keys.SOLUCION_JUSTIFICACION` | `str` | Justificacion de la solucion |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Capitulo Discusion | document buffer | 5 secciones, 5+ tablas, 8,000+ palabras |

## 3. Prompt Especializado

```
CAPITULO: DISCUSION — DIAGNOSTICO, LINEA BASE, STAKEHOLDERS, PESTEL
EXTENSION MINIMA: 8,000+ palabras
CLAVES DATABUS: (TODAS las fases — este capitulo es integrador)
  Keys.PROBLEMA — "{PROBLEMA}"
  Keys.PROBLEMA_AMPLIADO — "{PROBLEMA_AMPLIADO}"
  Keys.DONDE — "{DONDE}"
  Keys.QUIEN_QUE — "{QUIEN_QUE}"
  Keys.F0_DEPARTAMENTO — "{F0_DEPARTAMENTO}"
  Keys.F0_PROVINCIA — "{F0_PROVINCIA}"
  Keys.F0_CANTON — "{F0_CANTON}"
  Keys.OG_FINAL — "{OG_FINAL}"
  Keys.OES_FINALES — {OES_FINALES}
  Keys.CAUSAS_DIRECTAS — {CAUSAS_DIRECTAS}
  Keys.CAUSAS_ESTRUCTURALES — {CAUSAS_ESTRUCTURALES}
  Keys.CONSECUENCIAS_DIRECTAS — {CONSECUENCIAS_DIRECTAS}
  Keys.CONSECUENCIAS_SISTEMICAS — {CONSECUENCIAS_SISTEMICAS}
  Keys.F4_INDICADORES — {F4_INDICADORES}
  Keys.F5_LOGFRAME — {F5_LOGFRAME}
  Keys.F7_MARCO_LOGICO — {F7_MARCO_LOGICO}
  Keys.F8_PRESUPUESTO — {F8_PRESUPUESTO}
  Keys.F8_GANTT — {F8_GANTT}
  Keys.EU_CONDICIONES_FORMATEADAS — "{EU_CONDICIONES}"
  Keys.ONG_DATOS — {ONG_DATOS}
  Keys.PAIS — "{PAIS}"
  Keys.SECTOR — "{SECTOR}"
  Keys.VDP — "{VDP}"
  Keys.VARIABLES_INDEPENDIENTES — {VARIABLES_INDEPENDIENTES}
  Keys.SOLUCION_FINAL_TEXTO — "{SOLUCION_FINAL_TEXTO}"
  Keys.SOLUCION_JUSTIFICACION — "{SOLUCION_JUSTIFICACION}"

CONTEXTO RAG: {rag_context} (budget: 12,000 chars)
RAG QUERY: "diagnostico territorial {F0_DEPARTAMENTO} {F0_CANTON} indicadores
  socioeconomicos linea base pobreza educacion salud stakeholders PESTEL
  {SECTOR} {PAIS} desarrollo social"

=== 7.1 DIAGNOSTICO TERRITORIAL (2,000+ palabras) ===

7.1.1 Contexto socioeconomico (800+ palabras):
- Ubicacion geografica precisa: {F0_DEPARTAMENTO}, {F0_PROVINCIA}, {F0_CANTON}
- Datos demograficos: poblacion total, estructura etaria, ruralidad, etnicidad
- Indicadores de desarrollo humano del area (IDH, NBI, pobreza multidimensional)
- Comparacion con promedios nacionales y departamentales
- Usar RAG context para datos estadisticos actualizados

7.1.2 Indicadores clave del territorio (800+ palabras + TABLA):
TABLA OBLIGATORIA — DIAGNOSTICO TERRITORIAL:
| Dimension | Indicador | Valor local | Valor nacional | Brecha | Fuente | Ano |
|-----------|-----------|-------------|----------------|--------|--------|-----|
| Educacion | Tasa analfabetismo | {local} | {nacional} | {brecha} | INE | {ano} |
| Salud | Mortalidad infantil | ... | ... | ... | ... | ... |
| Economia | Ingreso per capita | ... | ... | ... | ... | ... |
| Infraestructura | Acceso agua potable | ... | ... | ... | ... | ... |
| Genero | Brecha salarial | ... | ... | ... | ... | ... |
| (minimo 10 indicadores en 5+ dimensiones) |

7.1.3 Brechas identificadas (400+ palabras):
- Conectar brechas del territorio con las causas del arbol de problemas
- Priorizar brechas segun relevancia para "{PROBLEMA}"

=== 7.2 LINEA BASE DEL PROYECTO (1,500+ palabras) ===

7.2.1 Indicadores de linea base (1,000+ palabras + TABLA):
TABLA OBLIGATORIA — LINEA BASE:
| OE | Indicador | Valor baseline | Fuente | Ano | Meta proyecto | Cambio esperado |
|----|-----------|---------------|--------|-----|---------------|----------------|
| OE1 | {ind1} | {bl1} | {fuente} | {ano} | {meta1} | {cambio%} |
| OE2 | {ind2} | ... | ... | ... | ... | ... |
| (1+ indicador por OE, extraidos de Keys.F4_INDICADORES y Keys.F7_MARCO_LOGICO) |

- Indicadores DEBEN coincidir con F4_INDICADORES y F7_MARCO_LOGICO (Regla 6)
- Valores baseline con fuente y ano de referencia

7.2.2 Metodologia de levantamiento de linea base (500+ palabras):
- Instrumentos utilizados para medir baseline
- Periodo y alcance del levantamiento
- Limitaciones y estrategia de complementacion

=== 7.3 MAPEO DE STAKEHOLDERS (1,500+ palabras) ===

7.3.1 Actores clave (1,000+ palabras + TABLA):
TABLA OBLIGATORIA — STAKEHOLDERS:
| Actor | Tipo | Interes en el proyecto | Nivel de influencia | Estrategia de participacion |
|-------|------|----------------------|--------------------|-----------------------------|
| Beneficiarios directos ({QUIEN_QUE}) | Beneficiario | Alto — mejora de {VDP} | Medio | Participacion activa |
| ONG ejecutora ({ONG_DATOS.nombre}) | Ejecutor | Alto — implementacion | Alto | Liderazgo |
| Gobierno local ({F0_CANTON}) | Institucional | Medio — politicas publicas | Alto | Coordinacion |
| Delegacion EU | Financiador | Alto — resultados | Alto | Supervision |
| (minimo 8 actores en 4+ categorias) |

Categorias obligatorias: beneficiarios directos, beneficiarios indirectos,
socios implementadores, financiadores, autoridades, academia, sociedad civil.

7.3.2 Estrategia de participacion (500+ palabras):
- Mecanismos de consulta y retroalimentacion
- Frecuencia de interaccion con cada grupo de actores
- Gestion de expectativas y conflictos potenciales

=== 7.4 ANALISIS PESTEL (2,000+ palabras) ===

Para CADA factor, analizar con datos concretos de "{PAIS}" y "{DONDE}":

7.4.1 Factores politicos (300+ palabras):
- Estabilidad politica, ciclos electorales, voluntad gubernamental
- Politicas publicas relevantes al sector "{SECTOR}"
- Relaciones EU-{PAIS} en materia de cooperacion

7.4.2 Factores economicos (300+ palabras):
- PIB, inflacion, tipo de cambio, empleo en la zona
- Presupuesto publico para el sector
- Capacidad adquisitiva de la poblacion beneficiaria

7.4.3 Factores sociales (300+ palabras):
- Estructura social, desigualdad, cohesion comunitaria
- Patrones culturales relevantes al problema
- Capital social y organizacion comunitaria existente

7.4.4 Factores tecnologicos (200+ palabras):
- Acceso a tecnologia y conectividad en la zona
- Oportunidades de innovacion para el proyecto
- Barreras tecnologicas para la implementacion

7.4.5 Factores ambientales (200+ palabras):
- Riesgos climaticos y ambientales de la zona
- Sostenibilidad ambiental del proyecto
- Impacto ambiental de las actividades propuestas

7.4.6 Factores legales (200+ palabras):
- Regulaciones relevantes al sector y la intervencion
- Requisitos legales para operacion de ONG extranjeras
- Normativa de proteccion de datos y participantes

7.4.7 Tabla PESTEL consolidada:
TABLA OBLIGATORIA — PESTEL:
| Factor | Descripcion | Impacto en el proyecto | Tipo (O/A) | Estrategia de gestion |
|--------|-------------|----------------------|------------|----------------------|
| Politico: {factor} | {desc} | {impacto} | Oportunidad | {estrategia} |
| Economico: {factor} | ... | ... | Amenaza | ... |
| Social: ... | ... | ... | ... | ... |
| Tecnologico: ... | ... | ... | ... | ... |
| Ambiental: ... | ... | ... | ... | ... |
| Legal: ... | ... | ... | ... | ... |
| (minimo 12 factores, 2 por dimension) |

=== 7.5 RESULTADOS PROYECTADOS (1,000+ palabras) ===

7.5.1 Escenario de cambio esperado (600+ palabras):
- Narrativa de como el proyecto transforma la situacion baseline
- Teoria del cambio aplicada al contexto territorial
- Estimacion de impacto directo e indirecto

7.5.2 Tabla comparativa (400+ palabras + TABLA):
TABLA OBLIGATORIA — PROYECCION:
| Indicador | Baseline | Meta (endline) | Cambio absoluto | Cambio % | Contribucion a ODS |
|-----------|----------|---------------|-----------------|----------|-------------------|
| {ind1} | {bl} | {meta} | {cambio} | {%} | ODS {n}, meta {x.y} |
| (todos los indicadores del proyecto) |

PROHIBIDO:
- Inventar datos estadisticos sin fuente
- Stakeholders genericos sin nombre especifico o tipo concreto
- PESTEL sin datos del pais/zona (analisis generico)
- Baselines o metas diferentes a las de F4/F7 (coherencia Regla 6)
- Frases de relleno: "Es importante mencionar...", "Cabe destacar..."

PROFUNDIDAD:
Diagnostico basado en datos reales del territorio. Stakeholders con nombres
institucionales concretos. PESTEL con datos macroeconomicos del pais. Cada
afirmacion cuantitativa con fuente y ano.
```

## 4. Reglas de Calidad

1. Diagnostico territorial con datos reales del area (no genericos) — usar RAG para estadisticas
2. Linea base con indicadores IDENTICOS a F4/F7 — coherencia transversal (Regla 6)
3. Stakeholders con minimo 8 actores concretos en 4+ categorias
4. PESTEL con datos especificos del pais y zona, no analisis generico
5. Proyecciones coherentes con las metas del logframe
6. Todas las tablas con minimo 5 filas sustantivas (Regla 4)

## 5. Validacion

- [ ] 8,000+ palabras totales
- [ ] 5+ tablas nativas: diagnostico, linea base, stakeholders, PESTEL, proyeccion
- [ ] Diagnostico con 10+ indicadores del territorio con fuente y ano
- [ ] Linea base coherente con F4_INDICADORES y F7_MARCO_LOGICO
- [ ] 8+ stakeholders mapeados con estrategia de participacion
- [ ] 12+ factores PESTEL (2 por dimension)
- [ ] Proyecciones vinculadas a ODS
