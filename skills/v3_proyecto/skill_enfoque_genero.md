---
name: skill-enfoque-genero
description: >
  Integra la perspectiva de genero de forma transversal en el proyecto. Diagnostico
  de brechas de genero, estrategia de transversalizacion, indicadores desagregados
  por sexo (minimo 1 por resultado en el logframe, regla C23), y presupuesto
  sensible al genero. Requisito obligatorio EU/EuropeAid.
interaction_type: autonomous
---

# Skill — Enfoque de Genero

## 1. Proposito

Integrar la perspectiva de genero de forma transversal en todo el proyecto,
cumpliendo con los requisitos de igualdad de genero de la Union Europea (Gender
Action Plan III, 2021-2025) y los estandares de los principales financiadores
internacionales (FAO, UNDP, IFAD).

**REGLA C23 (GENERO OPERACIONALIZADO):** Al menos 1 indicador desagregado por
genero por cada resultado del logframe. Esta regla se valida automaticamente
en el nodo `validate_rules` del grafo LangGraph.

Este skill NO es un "parrafo de genero" agregado al final del documento. Es una
estrategia operativa que:

1. **Diagnostica** las brechas de genero en el contexto del problema central
2. **Identifica** como el problema afecta diferenciadamente a mujeres y hombres
3. **Define** indicadores desagregados por sexo para CADA resultado
4. **Asigna** presupuesto especifico para acciones de genero
5. **Establece** metas diferenciadas para mujeres y hombres

**DATOS CANONICOS REFERENCIADOS:**

| Dato Canonico | Clave en ContextMemory | Uso en Enfoque de Genero |
|---------------|----------------------|--------------------------|
| Objetivo General | `canonical.og_texto` | Marco de referencia para brechas |
| Objetivos Especificos | `canonical.oes_textos` | Vinculacion genero-resultados |
| Resultados por OE | `canonical.re_oe1`..`canonical.re_oe5` | Base para indicadores genero-sensibles |
| Beneficiarios directos | `canonical.poblacion_directa` | Desagregacion por sexo |
| Porcentaje mujeres | `canonical.pct_mujeres` | Meta de participacion femenina |
| Problema central | `canonical.problema_texto` | Analisis diferenciado |

**REGLA C18:** Copiar OG, OEs, resultados y beneficiarios TEXTUALMENTE.

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Lista de 3-5 Objetivos Especificos |
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados esperados por cada OE |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos (cantidad, tipo, ubicacion) |
| `canonical.pct_mujeres` | `str` | Porcentaje de mujeres beneficiarias |
| `canonical.problema_texto` | `str` | Problema central del proyecto |
| `canonical.duracion_meses` | `str` | Duracion del proyecto (opcional) |
| `canonical.presupuesto_total_eur` | `str` | Presupuesto total (opcional, para % genero) |

### Provides (outputs)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `output_text` | `str` | Texto narrativo + tablas de indicadores genero-sensibles |

Nota: Los indicadores desagregados generados aqui deben ser coherentes con los
indicadores del logframe (skill F5.1) y las fichas de indicadores (skill F4.4).

## 3. Metodologia de Formulacion

### Principio fundamental: Genero como eje transversal, no como seccion aislada

El enfoque de genero NO es un capitulo aparte. Es una lente analitica que atraviesa
TODO el proyecto: diagnostico, objetivos, actividades, indicadores, presupuesto y
evaluacion. Sin embargo, este skill produce una seccion especifica que DOCUMENTA
como se integra la perspectiva de genero.

### Paso 1: Diagnostico de genero en el contexto del proyecto

- Analizar como el problema central (canonical.problema_texto) afecta de manera
  diferenciada a mujeres y hombres
- Identificar brechas de genero existentes en el sector/territorio
- Usar datos cuantitativos desagregados por sexo (fuentes: INE, CEPAL, ONU Mujeres)
- Vincular brechas de genero con las causas directas del arbol de problemas

### Paso 2: Brechas de genero relacionadas con el problema

Para cada causa directa (CD1-CD5), identificar si existe una dimension de genero:

| Causa Directa | Brecha de genero asociada | Dato cuantitativo |
|---------------|--------------------------|-------------------|
| CD1 | [Brecha especifica] | [Dato %/cifra] |
| CD2 | [Brecha especifica] | [Dato %/cifra] |
| ... | ... | ... |

### Paso 3: Estrategia de transversalizacion

Definir acciones concretas para integrar genero en cada componente del proyecto:

1. **En el diagnostico**: Datos desagregados por sexo
2. **En los objetivos**: OEs con perspectiva de genero explicita
3. **En las actividades**: Acciones especificas para cerrar brechas
4. **En los indicadores**: Desagregacion por sexo obligatoria (C23)
5. **En el presupuesto**: Lineas presupuestarias genero-sensibles
6. **En la evaluacion**: Criterios de evaluacion con perspectiva de genero

### Paso 4: Indicadores desagregados por sexo (REGLA C23)

**OBLIGATORIO:** Al menos 1 indicador genero-sensible por cada resultado del logframe.

Tipos de indicadores genero-sensibles:
- **Desagregados**: Mismo indicador medido separadamente para mujeres y hombres
- **Especificos**: Indicadores que miden cambios exclusivos en la situacion de las mujeres
- **De proceso**: Indicadores que miden la participacion equitativa en actividades

### Paso 5: Presupuesto sensible al genero

- Identificar lineas presupuestarias con impacto directo en igualdad de genero
- Recomendar porcentaje del presupuesto dedicado a acciones de genero (referencia EU: min 5%)
- Incluir costos de capacitacion en genero para el equipo del proyecto

## 4. Formato de Salida (Markdown con headings obligatorios)

```markdown
## Enfoque de Genero

### Diagnostico de genero

[Parrafo 1: Analisis de como el problema central afecta diferenciadamente a mujeres
y hombres. Datos cuantitativos desagregados por sexo. Fuentes oficiales.
COPIA TEXTUAL del problema central (C18). Min 150 palabras.]

[Parrafo 2: Brechas de genero identificadas en el sector/territorio. Datos
estadisticos nacionales e internacionales. Vinculacion con causas directas.
Min 150 palabras.]

### Brechas de genero vinculadas al problema

| Causa directa | Brecha de genero asociada | Dato cuantitativo | Fuente |
|---------------|--------------------------|-------------------|--------|
| [CD1 textual] | [Brecha especifica] | [Dato %/cifra] | [Fuente] |
| [CD2 textual] | [Brecha especifica] | [Dato %/cifra] | [Fuente] |
| [CD3 textual] | [Brecha especifica] | [Dato %/cifra] | [Fuente] |

### Estrategia de transversalizacion de genero

[Parrafo 3: Descripcion de la estrategia de transversalizacion. Como se integra
genero en cada componente del proyecto. Acciones concretas. Min 150 palabras.]

### Indicadores genero-sensibles por resultado

| Resultado | Indicador genero-sensible | Meta mujeres | Meta hombres | Brecha a cerrar | Medio de verificacion |
|-----------|--------------------------|-------------|-------------|----------------|----------------------|
| [R1.1 — COPIA TEXTUAL de canonical.re_oe1] | [Indicador desagregado] | [Meta cuantitativa] | [Meta cuantitativa] | [Descripcion brecha] | [Fuente de verificacion] |
| [R1.2] | [Indicador desagregado] | [Meta cuantitativa] | [Meta cuantitativa] | [Descripcion brecha] | [Fuente de verificacion] |
| [R2.1 — COPIA TEXTUAL de canonical.re_oe2] | [Indicador desagregado] | [Meta cuantitativa] | [Meta cuantitativa] | [Descripcion brecha] | [Fuente de verificacion] |
| ... | ... | ... | ... | ... | ... |

### Presupuesto sensible al genero

[Parrafo 4: Lineas presupuestarias genero-sensibles. Porcentaje del presupuesto
dedicado a acciones de genero. Costos de capacitacion. Min 150 palabras.]

| Linea presupuestaria | Monto (EUR) | Porcentaje del total | Justificacion genero |
|---------------------|-------------|---------------------|---------------------|
| [Linea 1] | [Monto] | [%] | [Justificacion] |
| [Linea 2] | [Monto] | [%] | [Justificacion] |
| **Total genero** | **[Suma]** | **[% del total]** | |

### Mecanismos de seguimiento y evaluacion con perspectiva de genero

[Parrafo 5: Como se monitoreara el cumplimiento de metas de genero. Frecuencia
de reporte. Responsables. Mecanismo de ajuste. Min 150 palabras.]
```

## 5. Ejemplo

### Input (datos canonicos)

- **og_texto**: "Incrementada la capacidad productiva y de comercializacion de 1,200 pequenos productores agropecuarios del altiplano boliviano"
- **re_oe1**: "Productores con capacidades tecnicas mejoradas en agricultura resiliente al clima"
- **re_oe2**: "Sistema de riego comunitario rehabilitado y operativo"
- **re_oe3**: "Red de promotores agricolas locales funcionando como sistema de extension"
- **poblacion_directa**: "1,200 familias productoras (60% mujeres jefas de hogar) de 8 municipios del Departamento de Oruro"
- **pct_mujeres**: "60%"

### Output (fragmento de tabla de indicadores)

| Resultado | Indicador genero-sensible | Meta mujeres | Meta hombres | Brecha a cerrar | Medio de verificacion |
|-----------|--------------------------|-------------|-------------|----------------|----------------------|
| Productores con capacidades tecnicas mejoradas en agricultura resiliente al clima | % de productores/as que aplican al menos 3 tecnicas de agricultura resiliente, desagregado por sexo | 65% de las 720 mujeres productoras | 60% de los 480 hombres productores | Mujeres historicamente excluidas de capacitacion tecnica agricola | Encuesta de adopcion tecnologica con muestreo aleatorio estratificado por sexo (linea base + medicion final) |
| Sistema de riego comunitario rehabilitado y operativo | % de mujeres en comites de gestion del agua con rol de decision | 50% de los cargos directivos | 50% de los cargos directivos | Mujeres sub-representadas en gobernanza del agua (actualmente 15%) | Actas de constitucion de comites, registro de asistencia a asambleas |
| Red de promotores agricolas locales funcionando como sistema de extension | % de promotoras mujeres en la red de extension agricola | 60% del total de promotores (minimo 36 mujeres) | 40% del total de promotores | Exclusion historica de mujeres en roles de extension agricola | Registro de promotores, informes de supervision trimestral |

## 6. Reglas de Negocio

- El enfoque de genero es OBLIGATORIO en formulaciones EU (Gender Action Plan III).
- **Regla C23**: Al menos 1 indicador desagregado por genero por cada resultado del logframe.
- Los resultados se copian TEXTUALMENTE de datos canonicos (C18).
- Los indicadores genero-sensibles deben ser coherentes con los indicadores del logframe.
- Las metas de mujeres deben ser coherentes con `canonical.pct_mujeres` (C21).
- El presupuesto de genero debe ser coherente con `canonical.presupuesto_total_eur` (C19).
- PROHIBIDO: parrafos genericos sobre "importancia del genero" sin datos ni acciones concretas.
- PROHIBIDO: indicadores que solo digan "desagregado por sexo" sin meta especifica.
- Cada brecha de genero debe tener al menos un dato cuantitativo de respaldo.
- Las estrategias de transversalizacion deben ser ACCIONES CONCRETAS, no declaraciones de intencion.
- El analisis debe considerar interseccionalidad cuando sea relevante (genero + etnia, genero + edad).

## 7. Estandar de Calidad

- Extension minima: 1300 palabras (narrativa + tablas)
- Parrafos narrativos minimo 150 palabras con estructura: afirmacion - evidencia - analisis - conexion
- Datos cuantitativos desagregados por sexo en cada parrafo
- Tono: consultor senior PCM/EuropeAid con experticia en genero y desarrollo
- PROHIBIDO: frases genericas, indicadores sin metas especificas, parrafos menores a 3 oraciones
- PROHIBIDO: meta-comentarios del LLM (R8)
- La tabla de indicadores genero-sensibles es OBLIGATORIA
- Minimo 1 indicador genero-sensible por cada resultado del logframe (C23)
- Referencias a fuentes de datos de genero (ONU Mujeres, CEPAL, INE desagregado)

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- NUNCA tablas de texto con "|" como separador en el documento final
