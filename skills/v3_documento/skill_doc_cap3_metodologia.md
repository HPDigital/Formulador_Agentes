---
name: skill-doc-cap3-metodologia
description: >
  Capitulo III — Metodologia. Este skill es un MODULE ASSEMBLER: no genera contenido
  propio sino que lee la receta del proyecto (modulos_metodologia) y ensambla las
  secciones metodologicas desde los INV_* keys que los modulos de investigacion
  escribieron al DataBus. Estructura: enfoque y alcance (universal), diseno (modulo
  principal), poblacion y muestra, secciones por modulo, y etica investigativa.
type: skill_documento
version: 1.0.0

capitulo: "3"
word_target: 12000
tablas_requeridas:
  - "Ficha metodologica (enfoque, alcance, diseno, temporalidad, poblacion, muestra, instrumentos)"
  - "Poblacion y muestra (universo, criterios inclusion/exclusion, tamano muestral, formula)"
  - "Instrumentos de recoleccion (nombre, tipo, variables que mide, items, validez, confiabilidad)"
  - "Plan de analisis (tecnica, software, variables involucradas, prueba estadistica)"
  - "Matriz de consistencia metodologica (OE x variable x instrumento x analisis)"
rag_budget: 8000

requires:
  - Keys.INV_ENFOQUE
  - Keys.INV_ALCANCE
  - Keys.INV_DISENO
  - Keys.INV_TEMPORALIDAD
  - Keys.INV_HIPOTESIS_GENERAL
  - Keys.INV_HIPOTESIS_ESPECIFICAS
  - Keys.INV_MUESTRA
  - Keys.INV_INSTRUMENTOS
  - Keys.INV_PLAN_ANALISIS
  - Keys.INV_AMENAZAS_VALIDEZ
  - Keys.INV_ETICA
  - Keys.INV_GRUPO_EXPERIMENTAL
  - Keys.INV_GRUPO_CONTROL
  - Keys.INV_DISENO_PREPOST
  - Keys.INV_SATURACION
  - Keys.INV_CODIFICACION
  - Keys.INV_INTEGRACION
  - Keys.INV_TRIANGULACION
  - Keys.DONDE
  - Keys.QUIEN_QUE
  - Keys.UNIDAD_ANALISIS
  - Keys.VDP
  - Keys.VD_NOMBRE
  - Keys.VARIABLES_INDEPENDIENTES
  - Keys.F6_MATRIZ_OPERACIONALIZACION
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.RECETA_ID
  - Keys.COMPLETED_MODULOS

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "research_methodology"
  - "statistics_references"
---

# Skill Doc Cap 3 — Metodologia (MODULE ASSEMBLER)

## 1. Proposito

Este skill es un **MODULE ASSEMBLER** — no genera contenido metodologico propio. En su lugar:

1. Lee la receta del proyecto (`Keys.RECETA_ID`) para obtener la lista `modulos_metodologia`
2. Lee los `Keys.COMPLETED_MODULOS` para saber que modulos ejecutaron exitosamente
3. Ensambla las secciones del capitulo de metodologia desde los `INV_*` keys que cada modulo escribio al DataBus
4. Anade secciones universales (enfoque, alcance, etica) que aplican a cualquier diseno

La complejidad y extension del capitulo varia segun la receta:
- Receta cuantitativa simple: ~8,000 palabras (encuesta + analisis estadistico)
- Receta cuasi-experimental: ~12,000 palabras (grupos, pre/post, amenazas validez)
- Receta mixta: ~15,000 palabras (cuanti + cuali + integracion + triangulacion)

## 2. Contrato de Datos

### Requires (inputs del DataBus)

**Universales (siempre presentes):**

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.INV_ENFOQUE` (`datos.inv.enfoque`) | `str` | Enfoque: cuantitativo, cualitativo, mixto |
| `Keys.INV_ALCANCE` (`datos.inv.alcance`) | `str` | Alcance: exploratorio, descriptivo, correlacional, explicativo |
| `Keys.INV_DISENO` (`datos.inv.diseno`) | `str` | Diseno de investigacion principal |
| `Keys.INV_TEMPORALIDAD` (`datos.inv.temporalidad`) | `str` | Transversal o longitudinal |
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Poblacion, muestra, formula, criterios |
| `Keys.INV_INSTRUMENTOS` (`datos.inv.instrumentos`) | `list[dict]` | Instrumentos de recoleccion |
| `Keys.INV_PLAN_ANALISIS` (`datos.inv.plan_analisis`) | `dict` | Plan de analisis de datos |
| `Keys.INV_ETICA` (`datos.inv.etica`) | `dict` | Consideraciones eticas |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Localizacion |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo |
| `Keys.UNIDAD_ANALISIS` (`datos.f0.unidad_analisis`) | `str` | Unidad de analisis |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.RECETA_ID` (`meta.receta_id`) | `str` | Identificador de la receta activa |
| `Keys.COMPLETED_MODULOS` (`meta.completed_modulos`) | `list[str]` | Modulos completados |

**Condicionales (segun modulos de la receta):**

| Clave DataBus | Presente si modulo... | Descripcion |
|---|---|---|
| `Keys.INV_HIPOTESIS_GENERAL` | cuantitativo/mixto | Hipotesis general |
| `Keys.INV_HIPOTESIS_ESPECIFICAS` | cuantitativo/mixto | Hipotesis por OE |
| `Keys.INV_GRUPO_EXPERIMENTAL` | cuasi-experimental | Grupo experimental |
| `Keys.INV_GRUPO_CONTROL` | cuasi-experimental | Grupo control |
| `Keys.INV_DISENO_PREPOST` | cuasi-experimental | Diseno pre-post test |
| `Keys.INV_AMENAZAS_VALIDEZ` | cuasi-experimental | Amenazas a validez interna/externa |
| `Keys.INV_SATURACION` | cualitativo/mixto | Criterios de saturacion |
| `Keys.INV_CODIFICACION` | cualitativo/mixto | Esquema de codificacion |
| `Keys.INV_INTEGRACION` | mixto | Estrategia de integracion |
| `Keys.INV_TRIANGULACION` | mixto | Protocolo de triangulacion |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Capitulo Metodologia | document buffer | Secciones ensambladas, 8,000-15,000 palabras |

## 3. Prompt Especializado — Ensamblador

```
CAPITULO: METODOLOGIA
TIPO: MODULE ASSEMBLER — ensamblar desde INV_* keys, NO generar contenido nuevo
EXTENSION: 8,000-15,000 palabras (segun complejidad de la receta)
RECETA ACTIVA: {RECETA_ID}
MODULOS COMPLETADOS: {COMPLETED_MODULOS}

CLAVES DATABUS UNIVERSALES:
  Keys.INV_ENFOQUE — "{INV_ENFOQUE}"
  Keys.INV_ALCANCE — "{INV_ALCANCE}"
  Keys.INV_DISENO — "{INV_DISENO}"
  Keys.INV_TEMPORALIDAD — "{INV_TEMPORALIDAD}"
  Keys.INV_MUESTRA — {INV_MUESTRA}
  Keys.INV_INSTRUMENTOS — {INV_INSTRUMENTOS}
  Keys.INV_PLAN_ANALISIS — {INV_PLAN_ANALISIS}
  Keys.INV_ETICA — {INV_ETICA}
  Keys.DONDE — "{DONDE}"
  Keys.QUIEN_QUE — "{QUIEN_QUE}"
  Keys.UNIDAD_ANALISIS — "{UNIDAD_ANALISIS}"
  Keys.OG_FINAL — "{OG_FINAL}"
  Keys.OES_FINALES — {OES_FINALES}
  Keys.VDP — "{VDP}"
  Keys.VD_NOMBRE — "{VD_NOMBRE}"
  Keys.VARIABLES_INDEPENDIENTES — {VARIABLES_INDEPENDIENTES}
  Keys.F6_MATRIZ_OPERACIONALIZACION — {F6_OPERACIONALIZACION}

CLAVES CONDICIONALES (solo si presentes en DataBus):
  Keys.INV_HIPOTESIS_GENERAL — "{INV_HIPOTESIS_GENERAL}" (si existe)
  Keys.INV_HIPOTESIS_ESPECIFICAS — {INV_HIPOTESIS_ESPECIFICAS} (si existe)
  Keys.INV_GRUPO_EXPERIMENTAL — {INV_GRUPO_EXPERIMENTAL} (si existe)
  Keys.INV_GRUPO_CONTROL — {INV_GRUPO_CONTROL} (si existe)
  Keys.INV_DISENO_PREPOST — {INV_DISENO_PREPOST} (si existe)
  Keys.INV_AMENAZAS_VALIDEZ — {INV_AMENAZAS_VALIDEZ} (si existe)
  Keys.INV_SATURACION — {INV_SATURACION} (si existe)
  Keys.INV_CODIFICACION — {INV_CODIFICACION} (si existe)
  Keys.INV_INTEGRACION — {INV_INTEGRACION} (si existe)
  Keys.INV_TRIANGULACION — {INV_TRIANGULACION} (si existe)

CONTEXTO RAG: {rag_context} (budget: 8,000 chars)
RAG QUERY: "metodologia investigacion {INV_ENFOQUE} {INV_DISENO} {INV_ALCANCE}
  muestra instrumentos validez confiabilidad analisis datos etica"

LOGICA DE ENSAMBLAJE:

=== SECCION 3.1 — ENFOQUE Y ALCANCE (UNIVERSAL, 1,500+ palabras) ===

Siempre presente, independientemente de la receta.

Contenido:
- Definicion y justificacion del enfoque "{INV_ENFOQUE}" — por que es el mas
  apropiado para investigar "{PROBLEMA}" con la poblacion "{QUIEN_QUE}"
- Definicion del alcance "{INV_ALCANCE}" — que nivel de profundidad analitica
  permite (descriptivo, correlacional, explicativo) y por que
- Temporalidad "{INV_TEMPORALIDAD}" — justificacion del corte temporal
- Citaciones metodologicas: Hernandez-Sampieri et al. (2014), Creswell (2018),
  Bryman (2016) segun enfoque

TABLA OBLIGATORIA — FICHA METODOLOGICA:
| Aspecto | Descripcion |
|---------|-------------|
| Enfoque | {INV_ENFOQUE} |
| Alcance | {INV_ALCANCE} |
| Diseno | {INV_DISENO} |
| Temporalidad | {INV_TEMPORALIDAD} |
| Poblacion | {QUIEN_QUE} en {DONDE} |
| Unidad de analisis | {UNIDAD_ANALISIS} |
| Variable dependiente | {VD_NOMBRE} |
| Variables independientes | {lista de VIs} |

=== SECCION 3.2 — DISENO DE INVESTIGACION (desde modulo principal, 2,000+ palabras) ===

Ensamblar desde Keys.INV_DISENO y keys del modulo principal:

SI enfoque == "cuantitativo" Y diseno contiene "cuasi-experimental":
  - Describir diseno cuasi-experimental con grupos: {INV_GRUPO_EXPERIMENTAL} vs {INV_GRUPO_CONTROL}
  - Esquema pre-post: {INV_DISENO_PREPOST}
  - Amenazas a la validez interna y externa: {INV_AMENAZAS_VALIDEZ}
  - Estrategias de control de amenazas
  - Notacion de Campbell y Stanley del diseno

SI enfoque == "cuantitativo" Y diseno es "no experimental":
  - Describir diseno no experimental (transversal/longitudinal)
  - Justificar por que no se manipulan variables

SI enfoque == "cualitativo":
  - Describir tradicion cualitativa (fenomenologia, etnografia, teoria fundamentada, etc.)
  - Criterios de saturacion: {INV_SATURACION}
  - Esquema de codificacion: {INV_CODIFICACION}
  - Rigor cualitativo: credibilidad, transferibilidad, dependibilidad, confirmabilidad

SI enfoque == "mixto":
  - Describir estrategia de integracion: {INV_INTEGRACION}
  - Diseno mixto especifico (convergente, explicativo secuencial, exploratorio secuencial)
  - Fase cuantitativa (ensamblar del modulo cuantitativo)
  - Fase cualitativa (ensamblar del modulo cualitativo)
  - Protocolo de triangulacion: {INV_TRIANGULACION}

HIPOTESIS (si enfoque cuantitativo o mixto):
  - Hipotesis general: {INV_HIPOTESIS_GENERAL}
  - Hipotesis especificas: {INV_HIPOTESIS_ESPECIFICAS}
  - Formato: H0 (nula) y H1 (alternativa) para cada hipotesis

=== SECCION 3.3 — POBLACION Y MUESTRA (2,000+ palabras) ===

Ensamblar desde Keys.INV_MUESTRA:

- Definicion del universo/poblacion: "{QUIEN_QUE}" en "{DONDE}"
- Tamano de la poblacion con fuente (censo, registro, estimacion)
- Tipo de muestreo y justificacion
- Formula de calculo muestral (si aplica) con parametros
- Tamano muestral resultante
- Criterios de inclusion y exclusion (lista detallada)
- Procedimiento de seleccion de participantes

TABLA OBLIGATORIA — POBLACION Y MUESTRA:
| Parametro | Valor |
|-----------|-------|
| Universo | {INV_MUESTRA.universo} |
| Poblacion objetivo | {INV_MUESTRA.poblacion} |
| Tipo de muestreo | {INV_MUESTRA.tipo_muestreo} |
| Tamano muestral | {INV_MUESTRA.tamano} |
| Nivel de confianza | {INV_MUESTRA.confianza} |
| Margen de error | {INV_MUESTRA.error} |
| Criterios inclusion | {INV_MUESTRA.inclusion} |
| Criterios exclusion | {INV_MUESTRA.exclusion} |

=== SECCIONES 3.4 a 3.N — SECCIONES POR MODULO (variable) ===

Para CADA modulo en COMPLETED_MODULOS, generar una seccion con el contenido
que el modulo escribio al DataBus. Secciones tipicas:

- Instrumentos de recoleccion de datos (desde INV_INSTRUMENTOS)
- Plan de analisis de datos (desde INV_PLAN_ANALISIS)
- Validez y confiabilidad de instrumentos
- Procedimiento de campo

TABLA OBLIGATORIA — INSTRUMENTOS:
| # | Instrumento | Tipo | Variables que mide | Items | Validez | Confiabilidad |
|---|-------------|------|-------------------|-------|---------|---------------|
| 1 | {INV_INSTRUMENTOS[0].nombre} | ... | ... | ... | ... | ... |
| ... | (todos los instrumentos) |

TABLA OBLIGATORIA — PLAN DE ANALISIS:
| OE | Variable(s) | Tecnica de analisis | Prueba estadistica | Software |
|----|-------------|--------------------|--------------------|----------|
| OE1 | {vars} | {tecnica} | {prueba} | {software} |
| ... | (1 fila por OE) |

=== SECCION 3.N+1 — ETICA INVESTIGATIVA (UNIVERSAL, 800+ palabras) ===

Siempre presente como ultima seccion. Ensamblar desde Keys.INV_ETICA:

- Consentimiento informado: procedimiento, formato, idioma
- Proteccion de datos personales: anonimizacion, almacenamiento seguro
- Autorizaciones institucionales requeridas
- Comite de etica (si aplica)
- Principios eticos: beneficencia, no maleficencia, autonomia, justicia
- Consideraciones especificas para poblaciones vulnerables (si aplica)

=== TABLA FINAL — MATRIZ DE CONSISTENCIA METODOLOGICA ===

| OE | Pregunta | Hipotesis | Variable | Indicador | Instrumento | Analisis |
|----|----------|-----------|----------|-----------|-------------|----------|
| OE1 | ¿...? | H1: ... | {var} | {ind} | {inst} | {tecnica} |
| ... | (1 fila por OE, cruzando datos de multiple keys) |

PROHIBIDO:
- Inventar datos metodologicos que no esten en los INV_* keys
- Describir metodos que los modulos no generaron
- Contradicciones entre la ficha metodologica y el contenido de las secciones
- Frases de relleno: "Es importante mencionar...", "Cabe destacar..."

PROFUNDIDAD:
Nivel metodologico riguroso. Cada decision metodologica justificada con
referencia academica. Formulas estadisticas con parametros. Instrumentos
con validez y confiabilidad documentadas.
```

## 4. Logica de Ensamblaje (Pseudocodigo)

```python
def assemble_methodology_chapter(bus, receta):
    sections = []

    # 3.1 — Universal
    sections.append(build_enfoque_alcance(bus))

    # 3.2 — Desde modulo principal
    if bus.get(Keys.INV_DISENO):
        sections.append(build_diseno(bus))

    # 3.3 — Poblacion y muestra
    if bus.get(Keys.INV_MUESTRA):
        sections.append(build_muestra(bus))

    # 3.4+ — Secciones por modulo completado
    for modulo in bus.get(Keys.COMPLETED_MODULOS, []):
        if modulo.startswith("mod_inv_"):
            section = build_module_section(bus, modulo)
            if section:
                sections.append(section)

    # Final — Etica (universal)
    sections.append(build_etica(bus))

    return sections
```

## 5. Reglas de Calidad

1. Solo ensamblar contenido que existe en el DataBus — NUNCA inventar datos metodologicos
2. La ficha metodologica debe ser consistente con todas las secciones del capitulo
3. Hipotesis solo si el enfoque es cuantitativo o mixto
4. La matriz de consistencia debe cruzar TODOS los OEs con variables, instrumentos y analisis
5. Cada instrumento debe tener validez y confiabilidad documentadas
6. Formulas estadisticas deben mostrar parametros y resultado numerico

## 6. Validacion

- [ ] 8,000-15,000 palabras (segun complejidad de receta)
- [ ] 5+ tablas nativas Word: ficha, muestra, instrumentos, analisis, consistencia
- [ ] Todas las keys INV_* presentes en el DataBus utilizadas
- [ ] Sin contradicciones entre ficha metodologica y contenido
- [ ] Hipotesis H0/H1 para cada OE (si enfoque cuantitativo)
- [ ] Etica investigativa como seccion final
- [ ] Sin datos metodologicos inventados (solo los de los modulos)
