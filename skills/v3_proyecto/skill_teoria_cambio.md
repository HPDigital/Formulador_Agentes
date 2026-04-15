---
name: skill-teoria-cambio
description: >
  Articula la Teoria del Cambio (ToC) del proyecto: logica causal que explica
  COMO y POR QUE el proyecto producira los cambios esperados. Cadena completa
  Insumos → Actividades → Productos → Resultados → Impacto con supuestos
  criticos y mecanismos de cambio por eslabon. Trazable al arbol de problemas
  y arbol de objetivos canonicos.
interaction_type: autonomous
---

# Skill — Teoria del Cambio (Theory of Change)

## 1. Proposito

Articular la Teoria del Cambio (ToC) del proyecto, explicando la logica
causal completa que sustenta COMO y POR QUE la intervencion producira los
cambios esperados en la poblacion objetivo. La ToC va mas alla del marco
logico — mientras el logframe describe QUE se hara y QUE se lograra, la
ToC explica los MECANISMOS CAUSALES por los cuales cada eslabon de la
cadena conduce al siguiente.

La Teoria del Cambio debe ser trazable a la cadena canonica del proyecto:
**Problema → Arbol de Objetivos → OG/OEs → Resultados → Actividades**.
Cada elemento de la ToC debe poder rastrearse hasta un dato canonico
especifico.

**FUNCION EN EL DOCUMENTO:**
La ToC sirve como narrativa integradora que demuestra al evaluador:
1. El proyecto tiene una logica causal solida, no solo una lista de actividades
2. Se han identificado los supuestos criticos en cada eslabon
3. Se han analizado las condiciones habilitantes necesarias
4. La intervencion esta basada en evidencia, no solo en intuicion

**CADENA DE DERIVACION:**
```
Situacion actual (Problema central + causas)
  → Insumos (recursos movilizados)
    → Actividades (acciones ejecutadas)
      → Productos (entregables tangibles)
        → Resultados (cambios a corto/mediano plazo)
          → Impacto (cambio a largo plazo = OG)
```

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.problema_texto` | `str` | Problema central del proyecto |
| `canonical.obj_central` | `str` | Objetivo central del arbol de objetivos |
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Objetivos Especificos |
| `canonical.medio_d1`..`canonical.medio_d5` | `str` | Medios directos (arbol de objetivos) |
| `canonical.fin_d1`..`canonical.fin_d5` | `str` | Fines directos (arbol de objetivos) |
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados esperados por OE |
| `canonical.causa_d1`..`canonical.causa_d5` | `str` | Causas directas del problema |
| `canonical.consecuencia_d1`..`canonical.consecuencia_d5` | `str` | Consecuencias directas |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos |
| `canonical.duracion_meses` | `str` | Duracion del proyecto |

### Provides (outputs — ContextMemory)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `toc.narrativa_completa` | `str` | Narrativa de la Teoria del Cambio |
| `toc.cadena_causal` | `str` | Cadena causal esquematica |
| `toc.supuestos_criticos` | `list[str]` | Supuestos criticos por eslabon |
| `toc.mecanismos_cambio` | `list[str]` | Mecanismos de cambio por eslabon |

## 3. Metodologia de Formulacion

### Principio fundamental

La Teoria del Cambio responde a la pregunta:
**"¿Por que creemos que hacer ESTO (actividades) producira AQUELLO
(resultados e impacto) para ESTA POBLACION en ESTE CONTEXTO?"**

NO es una simple cadena lineal de actividades → resultados. Es una
explicacion CAUSAL que incluye los mecanismos, los supuestos y las
condiciones que hacen que cada paso conduzca al siguiente.

### Elementos de la ToC

**1. Situacion actual (punto de partida):**
El problema central y sus causas directas y estructurales. Describe la
situacion que el proyecto pretende transformar, con datos cuantitativos
que evidencien la brecha.

**2. Situacion deseada (punto de llegada):**
El OG y los OEs cumplidos. Describe como se vera el contexto cuando
el proyecto haya logrado sus objetivos.

**3. Cadena causal (eslabones):**
Cada eslabon conecta un nivel con el siguiente:
- Insumos → Actividades: Los recursos permiten ejecutar las acciones
- Actividades → Productos: Las acciones generan entregables tangibles
- Productos → Resultados: Los entregables producen cambios observables
- Resultados → Impacto: Los cambios contribuyen al objetivo de largo plazo

**4. Supuestos criticos (por eslabon):**
Condiciones externas que deben cumplirse para que cada eslabon funcione.
Si un supuesto no se cumple, la cadena se rompe.

**5. Mecanismos de cambio:**
La explicacion de POR QUE cada eslabon conduce al siguiente. Basados en
evidencia, teoria o experiencia previa documentada.

**6. Condiciones habilitantes:**
Factores del contexto que deben existir para que la intervencion funcione
(marco normativo favorable, capacidad institucional minima, voluntad
politica, etc.).

### Vinculacion con el arbol de problemas y objetivos

La ToC debe ser 100% coherente con la cadena canonica:

```
PROBLEMA CENTRAL        →  OBJETIVO CENTRAL (arbol de objetivos)
  Causas directas       →  Medios directos (= OEs)
  Causas estructurales  →  Medios indirectos
  Consecuencias         →  Fines directos (= contribucion al OG)
```

Cada causa directa del problema tiene un medio directo correspondiente
en el arbol de objetivos, que se traduce en un OE, que produce resultados,
que se logran mediante actividades. La ToC narra esta cadena completa.

### Criterios de una buena ToC

1. **Trazable**: Cada elemento puede rastrearse al arbol de problemas/objetivos
2. **Causal**: Explica POR QUE, no solo QUE
3. **Basada en evidencia**: Cita estudios, experiencias previas, datos
4. **Falsificable**: Los supuestos son verificables y pueden resultar falsos
5. **Completa**: Cubre todos los eslabones, sin saltos logicos

## 4. Formato de Salida (Markdown con headings obligatorios)

IMPORTANTE: El LLM DEBE usar los headings exactos indicados abajo.

```markdown
## Teoria del Cambio del Proyecto

### Situacion actual (punto de partida)

[Parrafo de 150+ palabras describiendo el problema central, sus causas
y consecuencias, con datos cuantitativos. COPIAR TEXTUALMENTE el problema
central canonico y vincularlo con las causas directas canonicas.]

### Situacion deseada (punto de llegada)

[Parrafo de 150+ palabras describiendo la situacion cuando el OG y los
OEs se hayan logrado. COPIAR TEXTUALMENTE el OG y los OEs canonicos.]

### Narrativa de la Teoria del Cambio

[Parrafo principal de 200+ palabras que narra la logica causal completa:
desde la movilizacion de insumos hasta el impacto de largo plazo. Debe
explicar COMO y POR QUE cada paso conduce al siguiente.]

### Cadena causal del proyecto

#### Insumos → Actividades

[Parrafo de 150+ palabras explicando que recursos se movilizan y como
permiten ejecutar las actividades. Incluir tipos de insumos: humanos,
materiales, financieros, tecnicos.]

**Supuesto critico:** [condicion externa necesaria]
**Mecanismo de cambio:** [POR QUE los insumos permiten ejecutar actividades]

#### Actividades → Productos

[Parrafo de 150+ palabras explicando como las actividades generan
productos/entregables tangibles.]

**Supuesto critico:** [condicion externa necesaria]
**Mecanismo de cambio:** [POR QUE las actividades generan esos productos]

#### Productos → Resultados

[Parrafo de 150+ palabras explicando como los productos se traducen
en cambios observables en la poblacion objetivo.]

**Supuesto critico:** [condicion externa necesaria]
**Mecanismo de cambio:** [POR QUE los productos generan cambios — con
evidencia de proyectos similares o literatura]

#### Resultados → Impacto

[Parrafo de 150+ palabras explicando como los resultados contribuyen
al objetivo de largo plazo (OG).]

**Supuesto critico:** [condicion externa necesaria]
**Mecanismo de cambio:** [POR QUE los resultados contribuyen al impacto]

### Condiciones habilitantes

[Parrafo de 150+ palabras describiendo las condiciones del contexto
que deben existir para que la ToC funcione.]

| Condicion habilitante | Estado actual | Estrategia si no se cumple |
|----------------------|--------------|---------------------------|
| [condicion 1] | [cumplida/parcial/pendiente] | [accion] |
| [condicion 2] | [cumplida/parcial/pendiente] | [accion] |

### Diagrama narrativo de la Teoria del Cambio

| Nivel | Contenido | Supuesto critico |
|-------|-----------|-----------------|
| IMPACTO | OG: [COPIA TEXTUAL] | (sin supuesto — nivel superior) |
| RESULTADOS | OE1: [COPIA TEXTUAL] → R1.1, R1.2 | [supuesto OE→OG] |
| RESULTADOS | OE2: [COPIA TEXTUAL] → R2.1, R2.2 | [supuesto OE→OG] |
| PRODUCTOS | [entregables tangibles por resultado] | [supuesto Resultado→OE] |
| ACTIVIDADES | [acciones principales por producto] | [precondiciones] |
| INSUMOS | [recursos movilizados] | [disponibilidad confirmada] |

### Vinculacion con el arbol de problemas

| Causa directa (problema) | Medio directo (objetivo) | OE | Resultado esperado |
|--------------------------|-------------------------|----|--------------------|
| [causa D1 TEXTUAL] | [medio D1 TEXTUAL] | OE1 | R1.1, R1.2 |
| [causa D2 TEXTUAL] | [medio D2 TEXTUAL] | OE2 | R2.1, R2.2 |
| ... | ... | ... | ... |
```

## 5. Ejemplo Completo

### Input (datos canonicos)

- Problema: Baja productividad agricola en el Altiplano Central por
  degradacion de suelos y escasez de agua
- OG: Contribuir a la mejora de la seguridad alimentaria de 5.000 familias
- OE1: Mayor retencion de humedad en los suelos agricolas
- OE2: Mayor disponibilidad de agua para riego comunitario
- Causa D1: Suelos degradados con baja capacidad de retencion hidrica
- Causa D2: Infraestructura de riego deteriorada e insuficiente
- Medio D1: Suelos con capacidad de retencion hidrica restaurada
- Medio D2: Infraestructura de riego rehabilitada y ampliada
- R1.1: Parcelas con cobertura vegetal protectora establecida
- R2.1: Sistema de riego comunitario rehabilitado y operativo

### Output (extracto de narrativa)

**Cadena causal — Productos → Resultados:**
El proyecto parte de la premisa, respaldada por estudios de FAO (2019) en
contextos similares del Altiplano andino, de que la instalacion de cobertura
vegetal protectora en parcelas agricolas reduce la evapotranspiracion en un
30-40% durante la estacion seca. Este mecanismo de cambio opera porque las
plantas de cobertura crean una barrera fisica contra la radiacion solar
directa y el viento, manteniendo la humedad del suelo disponible para los
cultivos principales. El supuesto critico es que los productores adopten
y mantengan las practicas de cobertura vegetal despues de la capacitacion,
lo cual sera monitoreado mediante visitas de campo trimestrales.

## 6. Reglas de Negocio

- **C18 coherencia textual**: Problema, OG, OEs, causas, medios, fines y
  resultados se copian TEXTUALMENTE de datos canonicos. Cero parafraseo.
- **Trazabilidad 100%**: Cada elemento de la ToC debe vincularse a un dato
  canonico especifico. No inventar eslabones ni causas no documentadas.
- **Mecanismos con evidencia**: Los mecanismos de cambio deben citar
  evidencia (estudios, proyectos previos, datos) siempre que sea posible.
- **Supuestos verificables**: Cada supuesto critico debe poder verificarse
  con una fuente concreta.
- **Meses relativos**: PROHIBIDO usar anios absolutos. Solo meses relativos.
- **C14**: Si la ToC menciona supuestos del OG, deben ser cadena vacia.
- **PROHIBIDO**: ToC generica no vinculada al proyecto, eslabones sin
  mecanismo de cambio explicado, supuestos vagos, datos inventados.

## 7. Estandar de Calidad

- Extension minima: 1500 palabras
- Cada eslabon de la cadena causal con parrafo minimo de 150 palabras con
  estructura: afirmacion → evidencia → analisis → conexion
- Datos cuantitativos concretos en cada parrafo
- Tono: consultor senior PCM/EuropeAid con 20+ anos de experiencia
- El diagrama narrativo de la ToC es OBLIGATORIO
- La tabla de vinculacion con el arbol de problemas es OBLIGATORIA
- La tabla de condiciones habilitantes es OBLIGATORIA
- PROHIBIDO: frases genericas, eslabones sin explicacion causal, texto sin
  datos, parrafos menores a 3 oraciones
- Referencias APA 7 cuando se citen estudios o marcos teoricos

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por parrafo introductorio (80+ palabras)
- CADA tabla seguida por parrafo analitico (100+ palabras)
- NUNCA tablas de texto con "|" como separador en el documento final
