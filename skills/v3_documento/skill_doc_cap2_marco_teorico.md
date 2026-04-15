---
name: skill-doc-cap2-marco-teorico
description: >
  Genera Capitulo II — Marco Teorico y Conceptual. Incluye fundamentos teoricos del area
  de intervencion social, estado del arte con 15+ fichas de evidencia, marco conceptual
  de variables de estudio con operacionalizacion, y marco normativo-legal. Es el capitulo
  mas extenso (25,000+ palabras) con el mayor presupuesto RAG (15,000 chars) por necesitar
  evidencia externa abundante.
type: skill_documento
version: 1.0.0

capitulo: "2"
word_target: 25000
tablas_requeridas:
  - "Variables de estudio (VD + VIs con definicion, dimensiones, indicadores)"
  - "15+ fichas de evidencia (autor, ano, pais, metodologia, hallazgos, relevancia)"
  - "Marco normativo (3 niveles: internacional, nacional, local con leyes y articulos)"
  - "Operacionalizacion de variables (variable, dimension, indicador, instrumento, escala)"
rag_budget: 15000

requires:
  - Keys.F4_ANTECEDENTES
  - Keys.F4_SUSTENTO
  - Keys.F6_MATRIZ_OPERACIONALIZACION
  - Keys.VD_NOMBRE
  - Keys.VD_DEFINICION
  - Keys.VD_INDICADOR
  - Keys.VD_UNIDAD
  - Keys.VD_FUENTE
  - Keys.VARIABLES_INDEPENDIENTES
  - Keys.VDP
  - Keys.PROBLEMA
  - Keys.PROBLEMA_AMPLIADO
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.PAIS
  - Keys.SECTOR
  - Keys.FENOMENO_OBSERVABLE
  - Keys.UNIDAD_MEDIDA
  - Keys.UNIDAD_ANALISIS

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "academic_literature"
  - "policy_frameworks"
  - "ods_indicators"
  - "legal_frameworks"
---

# Skill Doc Cap 2 — Marco Teorico y Conceptual

## 1. Proposito

Generar el Capitulo II completo — el capitulo mas extenso del documento (25,000+ palabras). Construye la fundamentacion teorica, el estado del arte, el marco conceptual de variables y el marco normativo que sustentan la investigacion. Requiere el mayor volumen de evidencia externa (RAG budget: 15,000 chars).

Estructura interna obligatoria:

- 5.1 Fundamentos teoricos del area de intervencion social (3,000+ palabras)
  - 5.1.1 Teorias del cambio social relevantes
  - 5.1.2 Enfoques de desarrollo (HRBA, genero, interseccionalidad)
- 5.2 Marco conceptual de las variables de estudio (4,000+ palabras)
  - 5.2.1 Variable dependiente: definicion conceptual y operacional
  - 5.2.2 Variables independientes: definicion y relacion causal
  - 5.2.3 Operacionalizacion de variables (TABLA)
- 5.3 Estado del arte (8,000+ palabras)
  - 5.3.1 Investigaciones internacionales (5+ estudios)
  - 5.3.2 Investigaciones regionales y nacionales (5+ estudios)
  - 5.3.3 Investigaciones locales y experiencias de terreno (5+ estudios)
  - 5.3.4 Sintesis del estado del arte y vacio de conocimiento
- 5.4 Marco normativo y legal (3,000+ palabras)
  - 5.4.1 Instrumentos internacionales (ODS, convenciones, tratados)
  - 5.4.2 Legislacion nacional (constitucional, leyes sectoriales)
  - 5.4.3 Normativa local y politicas publicas
- 5.5 Marco conceptual integrador (2,000+ palabras)

**Nota sobre numeracion**: En la estructura de 13 capitulos de la tesis, el Marco Teorico corresponde al Capitulo 5. Esta skill genera ese contenido aunque se denomine "cap2" en el sistema de skills por ser el segundo modulo de generacion de contenido sustantivo.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F4_ANTECEDENTES` (`datos.f4.antecedentes`) | `list[dict]` | Antecedentes de investigacion recopilados |
| `Keys.F4_SUSTENTO` (`datos.f4.sustento`) | `dict` | Sustento teorico del marco de intervencion |
| `Keys.F6_MATRIZ_OPERACIONALIZACION` (`datos.f6.matriz_operacionalizacion`) | `dict` | Matriz de operacionalizacion de variables |
| `Keys.VD_NOMBRE` (`datos.f2.vd_nombre`) | `str` | Nombre de la variable dependiente |
| `Keys.VD_DEFINICION` (`datos.f2.vd_definicion`) | `str` | Definicion de la VD |
| `Keys.VD_INDICADOR` (`datos.f2.vd_indicador`) | `str` | Indicador principal de la VD |
| `Keys.VD_UNIDAD` (`datos.f2.vd_unidad`) | `str` | Unidad de medida de la VD |
| `Keys.VD_FUENTE` (`datos.f2.vd_fuente`) | `str` | Fuente de verificacion de la VD |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables independientes con definicion |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable dependiente principal |
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.PROBLEMA_AMPLIADO` (`datos.f0.problema_ampliado`) | `str` | Problema ampliado |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.PAIS` (`proyecto.pais`) | `str` | Pais del proyecto |
| `Keys.SECTOR` (`proyecto.sector`) | `str` | Sector tematico |
| `Keys.FENOMENO_OBSERVABLE` (`datos.f0.fenomeno_observable`) | `str` | Fenomeno observable |
| `Keys.UNIDAD_MEDIDA` (`datos.f0.unidad_medida`) | `str` | Unidad de medida |
| `Keys.UNIDAD_ANALISIS` (`datos.f0.unidad_analisis`) | `str` | Unidad de analisis |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Capitulo Marco Teorico | document buffer | 5 secciones con 4+ tablas nativas Word, 25,000+ palabras |

## 3. Prompt Especializado

```
CAPITULO: MARCO TEORICO Y CONCEPTUAL
EXTENSION MINIMA: 25,000 palabras (capitulo mas extenso)
CLAVES DATABUS:
  Keys.PROBLEMA — "{PROBLEMA}"
  Keys.PROBLEMA_AMPLIADO — "{PROBLEMA_AMPLIADO}"
  Keys.VD_NOMBRE — "{VD_NOMBRE}"
  Keys.VD_DEFINICION — "{VD_DEFINICION}"
  Keys.VD_INDICADOR — "{VD_INDICADOR}"
  Keys.VD_UNIDAD — "{VD_UNIDAD}"
  Keys.VD_FUENTE — "{VD_FUENTE}"
  Keys.VDP — "{VDP}"
  Keys.VARIABLES_INDEPENDIENTES — {VARIABLES_INDEPENDIENTES}
  Keys.F4_ANTECEDENTES — {F4_ANTECEDENTES}
  Keys.F4_SUSTENTO — {F4_SUSTENTO}
  Keys.F6_MATRIZ_OPERACIONALIZACION — {F6_OPERACIONALIZACION}
  Keys.OG_FINAL — "{OG_FINAL}"
  Keys.OES_FINALES — {OES_FINALES}
  Keys.PAIS — "{PAIS}"
  Keys.SECTOR — "{SECTOR}"
  Keys.FENOMENO_OBSERVABLE — "{FENOMENO_OBSERVABLE}"
  Keys.UNIDAD_ANALISIS — "{UNIDAD_ANALISIS}"

CONTEXTO RAG: {rag_context} (budget: 15,000 chars — MAXIMO, usar para evidencia cientifica)
RAG QUERY: "marco teorico {VD_NOMBRE} {SECTOR} teoria cambio social desarrollo
  estado arte investigaciones {PROBLEMA} variables operacionalizacion marco legal
  {PAIS} ODS normativa"

INSTRUCCIONES POR SECCION:

=== 5.1 FUNDAMENTOS TEORICOS (3,000+ palabras) ===

5.1.1 Teorias del cambio social relevantes (1,500+ palabras):
- Identificar 3-4 teorias sustantivas del area tematica "{SECTOR}" que fundamentan
  la intervencion sobre "{PROBLEMA}"
- Para cada teoria: (a) autor(es) y ano original, (b) postulados centrales,
  (c) aplicabilidad al contexto del proyecto, (d) limitaciones reconocidas
- Teorias obligatorias a considerar segun sector:
  * Desarrollo social: Teoria del Cambio (Weiss, 1995), Capacidades (Sen, 1999),
    Desarrollo Humano (PNUD)
  * Educacion: Constructivismo social (Vygotsky), Aprendizaje significativo (Ausubel)
  * Salud: Determinantes sociales (OMS), Modelo ecologico (Bronfenbrenner)
  * Medio ambiente: Desarrollo sostenible (Brundtland), Economia ecologica
- Conectar explicitamente cada teoria con el objetivo general "{OG_FINAL}"

5.1.2 Enfoques de desarrollo (1,500+ palabras):
- Enfoque Basado en Derechos Humanos (HRBA) — como se aplica al proyecto
- Enfoque de genero e interseccionalidad — analisis de como "{PROBLEMA}"
  afecta diferenciadamente a grupos vulnerables
- Enfoque de Marco Logico (PCM/GCP) — vinculacion con el diseno del proyecto
- Enfoque de Gestion por Resultados (GpR) — orientacion a evidencia
- Para cada enfoque: definicion, principios, aplicacion concreta al proyecto

=== 5.2 MARCO CONCEPTUAL DE VARIABLES (4,000+ palabras) ===

5.2.1 Variable dependiente (1,500+ palabras):
- Definicion conceptual de "{VD_NOMBRE}" — multiples autores con citas APA
- Definicion operacional: como se mide con "{VD_INDICADOR}" en unidades "{VD_UNIDAD}"
- Dimensiones de la variable segun la operacionalizacion (Keys.F6_OPERACIONALIZACION)
- Evolucion historica del concepto en la literatura
- Minimo 5 fuentes academicas citadas

5.2.2 Variables independientes (1,500+ palabras):
- Para CADA variable en Keys.VARIABLES_INDEPENDIENTES:
  * Definicion conceptual con 2+ fuentes
  * Relacion teorica con la VD — mecanismo causal hipotetico
  * Evidencia empirica de la relacion (estudios previos)
- Modelo conceptual: como las VIs interactuan para influir en la VD

5.2.3 Operacionalizacion de variables (1,000+ palabras + TABLA):
TABLA OBLIGATORIA — extraer directamente de Keys.F6_MATRIZ_OPERACIONALIZACION:
| Variable | Dimension | Indicador | Instrumento | Escala |
|----------|-----------|-----------|-------------|--------|
| {VD_NOMBRE} | {dim1} | {ind1} | {inst1} | {escala1} |
| {VI_1} | ... | ... | ... | ... |
| ... | (todas las variables) |

Narrativa: justificar cada indicador y la eleccion de instrumentos de medicion.

=== 5.3 ESTADO DEL ARTE (8,000+ palabras) ===

REGLA CRITICA: Debe incluir minimo 15 fichas de evidencia organizadas en 3 niveles.

5.3.1 Investigaciones internacionales (3,000+ palabras, 5+ estudios):
- Buscar en RAG context estudios de otros paises sobre "{PROBLEMA}" y "{VD_NOMBRE}"
- Usar Keys.F4_ANTECEDENTES como punto de partida
- Para cada estudio: FICHA DE EVIDENCIA (ver tabla abajo)
- Priorizar estudios con diseno experimental/cuasi-experimental
- Incluir meta-analisis o revisiones sistematicas si existen

5.3.2 Investigaciones regionales y nacionales (3,000+ palabras, 5+ estudios):
- Estudios de America Latina y especificamente de "{PAIS}"
- Conexion con el contexto sociopolitico regional
- Fichas de evidencia con hallazgos cuantitativos

5.3.3 Investigaciones locales y experiencias de terreno (1,500+ palabras, 5+ estudios):
- Proyectos de desarrollo similares en la zona/sector
- Evaluaciones de impacto de intervenciones previas
- Informes de organismos nacionales e internacionales

5.3.4 Sintesis y vacio de conocimiento (500+ palabras):
- Que se sabe y que NO se sabe sobre el problema
- Que aporta este estudio que otros no han hecho
- Justificacion del vacio que la investigacion llena

TABLA OBLIGATORIA — 15+ FICHAS DE EVIDENCIA:
| # | Autor(es) | Ano | Pais | Titulo | Metodologia | Hallazgos principales | Relevancia para el estudio |
|---|-----------|-----|------|--------|-------------|----------------------|---------------------------|
| 1 | ... | ... | ... | ... | ... | ... | ... |
| ... | (minimo 15 filas) |

=== 5.4 MARCO NORMATIVO Y LEGAL (3,000+ palabras) ===

5.4.1 Instrumentos internacionales (1,000+ palabras):
- ODS relevantes (Agenda 2030) con metas especificas
- Convenios y tratados internacionales vinculados al sector
- Instrumentos EU: reglamentos, directrices de cooperacion
- Declaraciones universales aplicables

5.4.2 Legislacion nacional (1,000+ palabras):
- Constitucion Politica de "{PAIS}" — articulos relevantes
- Leyes sectoriales del area de intervencion
- Planes nacionales de desarrollo (PDES, planes sectoriales)
- Decretos y resoluciones aplicables

5.4.3 Normativa local y politicas publicas (1,000+ palabras):
- Legislacion departamental/municipal
- Planes de desarrollo local
- Ordenanzas y resoluciones municipales relevantes

TABLA OBLIGATORIA — MARCO NORMATIVO:
| Nivel | Instrumento | Ano | Articulo/Meta | Vinculacion con el proyecto |
|-------|-------------|-----|--------------|---------------------------|
| Internacional | ODS {n} | 2015 | Meta {x.y} | ... |
| Internacional | Convenio... | ... | Art. ... | ... |
| Nacional | Ley No. ... | ... | Art. ... | ... |
| Local | Ordenanza... | ... | Art. ... | ... |
| (minimo 15 filas en 3 niveles) |

=== 5.5 MARCO CONCEPTUAL INTEGRADOR (2,000+ palabras) ===

- Diagrama conceptual narrativo: como se articulan teorias + variables + marco legal
- Modelo teorico del proyecto: teoria del cambio especifica
- Hipotesis teoricas derivadas del marco
- Justificacion de la coherencia entre marco teorico y diseno metodologico

PROHIBIDO:
- Citas textuales largas (>40 palabras sin formato de cita en bloque)
- Definiciones de diccionario como unica fuente
- Frases de relleno: "Es importante mencionar...", "Cabe destacar..."
- Teoria sin conexion explicita con el proyecto
- Estado del arte con menos de 15 estudios referenciados
- Marco normativo sin articulos/metas especificas

PROFUNDIDAD:
Nivel consultor senior EU con 15+ anos. Cada parrafo minimo 150 palabras.
Cada afirmacion teorica respaldada con cita APA 7. Cada estudio del estado
del arte con hallazgos cuantitativos concretos.
```

## 4. Reglas de Calidad

1. Minimo 25,000 palabras — es el capitulo mas extenso del documento
2. Estado del arte con minimo 15 fichas de evidencia (estudios completos)
3. Operacionalizacion de variables debe coincidir exactamente con Keys.F6_MATRIZ_OPERACIONALIZACION
4. Marco normativo con minimo 15 instrumentos legales en 3 niveles
5. Todas las variables del proyecto (VD + VIs) definidas conceptual y operacionalmente
6. Citacion APA 7 rigurosa — minimo 3 fuentes por subseccion
7. RAG budget de 15,000 chars debe usarse prioritariamente para estado del arte

## 5. Validacion

- [ ] 25,000+ palabras totales
- [ ] 4+ tablas nativas Word: variables, fichas evidencia, normativo, operacionalizacion
- [ ] 15+ fichas de evidencia en estado del arte
- [ ] 15+ instrumentos normativos con articulos especificos
- [ ] Todas las variables definidas conceptual y operacionalmente
- [ ] Teoria del cambio especifica del proyecto articulada
- [ ] Sin citas sin fuente, sin frases de relleno
