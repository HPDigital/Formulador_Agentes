---
name: skill-monitoreo-evaluacion
description: >
  Disena el plan de Monitoreo y Evaluacion (M&E) del proyecto. Define
  indicadores por nivel del marco logico, fuentes de verificacion, frecuencia
  de medicion, responsables y sistema de gestion de informacion. Incluye
  linea base (T0), medio termino (T1) y evaluacion final (T2). Presupuesto
  de M&E tipicamente 3-5% del presupuesto total.
interaction_type: autonomous
---

# Skill — Monitoreo y Evaluacion (M&E)

## 1. Proposito

Disenar el plan de Monitoreo y Evaluacion (M&E) del proyecto, estableciendo
un sistema integral para medir el progreso, verificar el logro de resultados
y documentar lecciones aprendidas. El plan de M&E responde a la pregunta
central: **"¿Como sabremos si el proyecto esta logrando lo que se propuso?"**

En la metodologia PCM/EuropeAid, el M&E no es un anexo opcional — es un
componente estructural del diseno del proyecto que debe estar integrado
desde la formulacion. Un plan de M&E debil es una senal de alerta para
los evaluadores y puede ser motivo de rechazo de la propuesta.

El presupuesto de M&E representa tipicamente entre el 3% y el 5% del
presupuesto total del proyecto. Este porcentaje debe estar reflejado en
el presupuesto general y cubrir: personal de M&E, instrumentos de
recoleccion, linea base, evaluacion de medio termino, evaluacion final,
sistematizacion de experiencias.

**CADENA DE DERIVACION:**
```
Marco logico (OG, OEs, Resultados, Actividades)
  → Indicadores por nivel (OVV con QQTT)
    → Fuentes de verificacion por indicador
      → Frecuencia de medicion (T0, T1, T2)
        → Responsables de recoleccion
          → Sistema de gestion de informacion
            → Presupuesto de M&E
```

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Objetivos Especificos |
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados esperados por OE |
| `canonical.presupuesto_total_eur` | `str` | Presupuesto total en EUR |
| `canonical.duracion_meses` | `str` | Duracion total del proyecto en meses |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos |
| `canonical.organizacion_nombre` | `str` | Organizacion ejecutora |

### Provides (outputs — ContextMemory)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `mye.plan_completo` | `str` | Plan de M&E completo |
| `mye.indicadores_por_nivel` | `dict` | Indicadores por nivel del logframe |
| `mye.presupuesto_mye` | `str` | Presupuesto desglosado de M&E |
| `mye.cronograma_evaluacion` | `str` | Cronograma de evaluaciones (T0, T1, T2) |

## 3. Metodologia de Formulacion

### Principio fundamental

El M&E mide el progreso a lo largo de la cadena de resultados del proyecto:
**Actividades ejecutadas → Productos entregados → Resultados logrados →
Contribucion al impacto**. Cada nivel tiene indicadores, fuentes y
frecuencias diferenciadas.

### Tipos de indicadores por nivel del logframe

**Indicadores de impacto (nivel OG):**
- Miden cambios de largo plazo en la poblacion objetivo
- Frecuencia: T0 (linea base) y T2 (evaluacion final)
- Ejemplo: "Porcentaje de familias con ingreso superior al umbral de
  pobreza en la zona de intervencion"

**Indicadores de resultado (nivel OE):**
- Miden cambios atribuibles al proyecto a mediano plazo
- Frecuencia: T0, T1 (medio termino), T2
- Ejemplo: "Rendimiento promedio de cultivos (kg/ha) en parcelas de
  beneficiarios"

**Indicadores de producto (nivel Resultado):**
- Miden entregables tangibles del proyecto
- Frecuencia: trimestral o semestral
- Ejemplo: "Numero de hectareas con cobertura vegetal instalada"

**Indicadores de proceso (nivel Actividad):**
- Miden la ejecucion de actividades
- Frecuencia: mensual
- Ejemplo: "Numero de talleres de capacitacion realizados"

### Formato de indicadores OVV (QQTT)

Todo indicador debe seguir el formato OVV:
- **Q**uality: Que variable se mide
- **Q**uantity: Cuanto (meta numerica)
- **T**arget: Para quien (grupo objetivo)
- **T**ime: Para cuando (plazo en meses relativos)

Ejemplo: "El 80% (Quantity) de productores capacitados (Target) aplican
al menos 3 tecnicas de conservacion de suelos (Quality) al mes 24 del
proyecto (Time)."

### Momentos de evaluacion

| Momento | Periodo | Proposito | Quien |
|---------|---------|-----------|-------|
| T0 — Linea base | Mes 1-3 | Establecer valores iniciales de indicadores | Consultor externo + equipo M&E |
| T1 — Medio termino | Mes central (duracion/2) | Evaluar progreso y ajustar | Consultor externo |
| T2 — Evaluacion final | Ultimos 3 meses | Evaluar logro de resultados e impacto | Evaluador externo independiente |

### Sistema de gestion de informacion

El plan debe especificar:
1. **Instrumentos de recoleccion**: Encuestas, fichas de campo, GPS,
   fotografias georeferenciadas, registros administrativos
2. **Base de datos**: Software o sistema donde se almacenan los datos
3. **Flujo de datos**: Quien recolecta → quien procesa → quien analiza
   → quien toma decisiones
4. **Reportes**: Frecuencia, formato, destinatarios

### Regla C23 — Genero en indicadores

Al menos 1 indicador por resultado del logframe debe estar desagregado
por genero. Esto es obligatorio para convocatorias UE que incluyan genero
como eje transversal.

### Presupuesto de M&E

El presupuesto de M&E debe cubrir:
- Personal dedicado (coordinador/a de M&E, asistentes de campo)
- Instrumentos y herramientas (encuestas, software, equipos)
- Linea base (consultoria externa, logistica de campo)
- Evaluacion de medio termino (consultoria externa)
- Evaluacion final (evaluador/a independiente)
- Sistematizacion de experiencias y lecciones aprendidas

Rango tipico: 3-5% del presupuesto total del proyecto.

## 4. Formato de Salida (Markdown con headings obligatorios)

IMPORTANTE: El LLM DEBE usar los headings exactos indicados abajo.

```markdown
## Plan de Monitoreo y Evaluacion

### Marco general de M&E

[Parrafo de 150+ palabras describiendo el enfoque general de M&E del
proyecto, vinculado al marco logico y a los estandares PCM/EuropeAid.
Incluir el porcentaje del presupuesto asignado a M&E.]

### Indicadores por nivel del marco logico

#### Nivel de impacto (OG)

OG: [COPIA TEXTUAL del OG canonico]

| ID | Indicador (formato OVV) | Linea base (T0) | Meta T1 | Meta T2 | Fuente de verificacion | Frecuencia |
|----|------------------------|-----------------|---------|---------|----------------------|------------|
| I.1 | [indicador QQTT] | [valor inicial] | [meta] | [meta] | [fuente externa] | T0, T2 |

#### Nivel de resultado (OEs)

[Parrafo de 150+ palabras explicando los indicadores a nivel de OEs.]

| OE | ID | Indicador (formato OVV) | Linea base (T0) | Meta T1 | Meta T2 | Fuente | Frecuencia |
|----|----|------------------------|-----------------|---------|---------|--------|------------|
| OE1 | R.1.1 | [indicador QQTT] | [valor] | [meta] | [meta] | [fuente] | Semestral |
| OE2 | R.2.1 | [indicador QQTT] | [valor] | [meta] | [meta] | [fuente] | Semestral |

#### Nivel de producto (Resultados)

[Parrafo de 150+ palabras explicando los indicadores a nivel de productos.]

| Resultado | ID | Indicador | Meta | Fuente | Frecuencia | Responsable |
|-----------|----|-----------|------|--------|------------|-------------|
| R1.1 | P.1.1.1 | [indicador cuantitativo] | [meta] | [fuente] | Trimestral | [responsable] |
| R2.1 | P.2.1.1 | [indicador cuantitativo] | [meta] | [fuente] | Trimestral | [responsable] |

#### Nivel de actividad (proceso)

| Actividad | Indicador de proceso | Meta | Fuente | Frecuencia |
|-----------|---------------------|------|--------|------------|
| [actividad] | [indicador de ejecucion] | [meta] | [registro] | Mensual |

### Cronograma de evaluaciones

[Parrafo de 150+ palabras describiendo los tres momentos de evaluacion.]

| Evaluacion | Periodo | Alcance | Metodologia | Responsable | Costo estimado (EUR) |
|------------|---------|---------|-------------|-------------|---------------------|
| T0 — Linea base | Mes 1-3 | Todos los indicadores de impacto y resultado | Encuesta cuantitativa + cualitativa | Consultor/a externo/a | [monto] |
| T1 — Medio termino | Mes [duracion/2] | Progreso de resultados y productos | Revision documental + visitas campo | Consultor/a externo/a | [monto] |
| T2 — Evaluacion final | Mes [duracion-2] a mes [duracion] | Logro de resultados e impacto | Evaluacion mixta independiente | Evaluador/a independiente | [monto] |

### Sistema de gestion de informacion

[Parrafo de 150+ palabras describiendo el flujo de datos: recoleccion,
procesamiento, analisis, reporte, toma de decisiones.]

| Componente | Instrumento | Responsable | Frecuencia |
|------------|------------|-------------|------------|
| Recoleccion de datos | [encuestas, fichas, GPS] | Asistentes de campo | [frecuencia] |
| Procesamiento | [software, base de datos] | Coordinador/a M&E | Mensual |
| Analisis | [metodo] | Coordinador/a M&E | Trimestral |
| Reporte | Informe trimestral + informe anual | Director/a del proyecto | Trimestral/Anual |

### Presupuesto de M&E

[Parrafo de 150+ palabras justificando el presupuesto de M&E como
porcentaje del presupuesto total (3-5%).]

| Rubro | Descripcion | Costo unitario (EUR) | Cantidad | Total (EUR) |
|-------|-------------|---------------------|----------|-------------|
| Personal M&E | Coordinador/a M&E (parcial o completo) | [monto/mes] | [meses] | [total] |
| Linea base | Consultoria externa T0 | [monto] | 1 | [total] |
| Evaluacion medio termino | Consultoria externa T1 | [monto] | 1 | [total] |
| Evaluacion final | Evaluador/a independiente T2 | [monto] | 1 | [total] |
| Instrumentos | Encuestas, software, equipos | [monto] | [cantidad] | [total] |
| Sistematizacion | Documentacion de lecciones | [monto] | 1 | [total] |
| **TOTAL M&E** | | | | **[total EUR]** |

### Indicadores desagregados por genero (C23)

[Parrafo de 150+ palabras explicando como se integra la perspectiva de
genero en el sistema de M&E.]

| Resultado | Indicador desagregado por genero | Meta mujeres | Meta hombres |
|-----------|--------------------------------|-------------|-------------|
| R1.1 | [indicador con desagregacion] | [meta] | [meta] |
| R2.1 | [indicador con desagregacion] | [meta] | [meta] |
```

## 5. Ejemplo Completo

### Input (datos canonicos)

- OG: Contribuir a la mejora de la seguridad alimentaria de 5.000 familias
  del Altiplano Central
- OE1: Mayor retencion de humedad en los suelos agricolas
- OE2: Mayor disponibilidad de agua para riego comunitario
- R1.1: Parcelas con cobertura vegetal protectora establecida
- R2.1: Sistema de riego comunitario rehabilitado y operativo
- Presupuesto total: EUR 850.000
- Duracion: 36 meses

### Output (extracto)

**Presupuesto de M&E:**

| Rubro | Total (EUR) |
|-------|-------------|
| Coordinador/a M&E (50%, 36 meses) | 27.000 |
| Linea base (consultoria externa) | 8.000 |
| Evaluacion medio termino | 6.000 |
| Evaluacion final independiente | 8.000 |
| Instrumentos y software | 2.500 |
| Sistematizacion | 3.500 |
| **TOTAL M&E** | **55.000 (6.5% del presupuesto)** |

**Indicador nivel OE1:**
"El 75% (Quantity) de las parcelas de beneficiarios (Target) presentan un
incremento del 30% en retencion de humedad edafica medida con tensiometro
(Quality) al mes 30 del proyecto (Time)."

**Cronograma:**

| Evaluacion | Periodo | Costo |
|------------|---------|-------|
| T0 Linea base | Mes 1-3 | EUR 8.000 |
| T1 Medio termino | Mes 18 | EUR 6.000 |
| T2 Evaluacion final | Mes 34-36 | EUR 8.000 |

## 6. Reglas de Negocio

- **C18 coherencia textual**: OG, OEs y resultados se copian TEXTUALMENTE
  de datos canonicos. Cero parafraseo.
- **C5 indicadores**: Formato OVV con QQTT. Cada indicador debe tener
  linea base (T0) y meta.
- **C16 formato ID**: Los indicadores de ejecucion siguen el formato
  IND_EJ_VIXX_AYY cuando aplique.
- **C23 genero obligatorio**: Al menos 1 indicador desagregado por genero
  por cada resultado del logframe.
- **C20 coherencia temporal**: La duracion es fija del dato canonico. Los
  momentos de evaluacion se calculan en meses relativos.
- **Presupuesto M&E 3-5%**: El monto total de M&E debe estar entre el 3%
  y el 5% del presupuesto total del proyecto.
- **Meses relativos**: PROHIBIDO usar anios absolutos. Solo meses relativos.
- **Evaluador externo**: La evaluacion final (T2) DEBE ser realizada por
  un evaluador/a independiente (requisito EuropeAid).
- **PROHIBIDO**: Indicadores vagos sin meta numerica, fuentes de verificacion
  no accesibles, presupuesto de M&E sin desglose, omitir la desagregacion
  por genero.

## 7. Estandar de Calidad

- Extension minima: 1500 palabras
- Cada seccion con parrafo minimo de 150 palabras con estructura:
  afirmacion → evidencia → analisis → conexion
- Datos cuantitativos concretos en cada parrafo (metas, porcentajes, montos,
  plazos en meses)
- Tono: consultor senior PCM/EuropeAid con 20+ anos de experiencia
- La tabla de indicadores por nivel es OBLIGATORIA
- El cronograma de evaluaciones es OBLIGATORIO
- El presupuesto de M&E desglosado es OBLIGATORIO
- La tabla de indicadores desagregados por genero es OBLIGATORIA
- PROHIBIDO: frases genericas, indicadores sin metas, parrafos menores a
  3 oraciones, presupuesto de M&E sin justificacion
- Referencias APA 7 cuando se citen marcos metodologicos o estudios

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por parrafo introductorio (80+ palabras)
- CADA tabla seguida por parrafo analitico (100+ palabras)
- NUNCA tablas de texto con "|" como separador en el documento final
