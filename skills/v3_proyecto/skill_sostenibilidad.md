---
name: skill-sostenibilidad
description: >
  Define la estrategia de sostenibilidad y salida del proyecto segun estandar
  EuropeAid. Incluye estrategia de salida, financiamiento post-proyecto,
  transferencia de capacidades, institucionalizacion y plan de transicion
  por fase. Aplica regla canonica C24.
interaction_type: autonomous
---

# Skill — Sostenibilidad y Estrategia de Salida

## 1. Proposito

Formular la estrategia de sostenibilidad del proyecto, demostrando como los
resultados y beneficios se mantendran activos una vez concluido el periodo de
financiamiento externo. Este skill responde a la pregunta central que todo
evaluador EuropeAid se plantea: **"¿Que pasara cuando se retire el
financiamiento del donante?"**

La sostenibilidad es un criterio obligatorio de evaluacion en la metodologia
PCM/EuropeAid y constituye uno de los cinco criterios del CAD/OCDE para la
evaluacion de intervenciones de cooperacion internacional. Un proyecto sin
estrategia de sostenibilidad creible sera rechazado en la evaluacion tecnica
independientemente de la calidad de su diseno logico.

**REGLA CANONICA C24**: La sostenibilidad debe incluir obligatoriamente los
cuatro pilares: (1) estrategia de salida, (2) financiamiento post-proyecto,
(3) transferencia de capacidades, y (4) institucionalizacion.

**CADENA DE DERIVACION:**
```
OG + OEs + Resultados + Duracion
  → Estrategia de salida (que pasa al terminar)
  → Financiamiento post-proyecto (como se mantiene)
  → Transferencia de capacidades (a quien y como)
  → Institucionalizacion (quien asume responsabilidad)
  → Plan de transicion por fase (cronograma de salida)
```

**REGLA C18 (coherencia textual)**: Los OG, OEs y resultados se copian
TEXTUALMENTE de datos canonicos. Cero parafraseo.

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Objetivos Especificos (derivados de MEDIO_D1..D5) |
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados esperados por OE |
| `canonical.duracion_meses` | `str` | Duracion total del proyecto en meses |
| `canonical.organizacion_nombre` | `str` | Nombre de la organizacion ejecutora |
| `canonical.presupuesto_total_eur` | `str` | Presupuesto total en EUR (referencia) |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos del proyecto |

### Provides (outputs — ContextMemory)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `sostenibilidad.estrategia_salida` | `str` | Descripcion de la estrategia de salida |
| `sostenibilidad.financiamiento_post` | `str` | Plan de financiamiento post-proyecto |
| `sostenibilidad.transferencia_capacidades` | `str` | Plan de transferencia de capacidades |
| `sostenibilidad.institucionalizacion` | `str` | Ruta de institucionalizacion |
| `sostenibilidad.plan_transicion` | `str` | Cronograma de transicion por fase |

## 3. Metodologia de Formulacion

### Principio fundamental

La sostenibilidad NO es una declaracion de buenas intenciones. Es un plan
operativo concreto que describe QUIEN hace QUE, CON QUE RECURSOS y DESDE
CUANDO para mantener cada resultado del proyecto despues de la salida del
financiamiento externo.

### Los cuatro pilares de sostenibilidad (C24)

**Pilar 1 — Estrategia de salida:**
Define las acciones concretas que el proyecto ejecutara en sus meses finales
para garantizar que los beneficios persistan. Incluye reduccion gradual de
asistencia tecnica, transferencia de responsabilidades operativas y cierre
ordenado de actividades directas.

**Pilar 2 — Financiamiento post-proyecto:**
Identifica fuentes alternativas de financiamiento para las actividades que
requieren recursos recurrentes. Opciones incluyen: aportes de gobiernos
locales, cuotas de beneficiarios, ingresos por servicios, fondos de
cooperacion complementarios, presupuestos institucionales regulares.

**Pilar 3 — Transferencia de capacidades:**
Describe el proceso mediante el cual los conocimientos, habilidades y
herramientas del proyecto se transfieren a actores locales (comunidades,
gobiernos locales, OSC, sector privado). Incluye formacion de formadores,
manuales operativos, acompanamiento progresivo.

**Pilar 4 — Institucionalizacion:**
Identifica las instituciones locales que asumiran la responsabilidad de
continuar, escalar o replicar las acciones del proyecto. Incluye acuerdos
formales, insercion en politicas publicas, normativa local, planes de
desarrollo territorial.

### Criterios de una buena estrategia de sostenibilidad

1. **Concreta**: Acciones especificas con responsables y plazos
2. **Realista**: Basada en capacidades reales de los actores locales
3. **Progresiva**: Transicion gradual, no abrupta
4. **Diferenciada**: Cada resultado tiene su propia ruta de sostenibilidad
5. **Verificable**: Indicadores de transferencia medibles

### Errores comunes a evitar

- Declaraciones vagas: "El municipio continuara las actividades"
- Sin responsables concretos
- Sin fuentes de financiamiento identificadas
- Sin cronograma de transicion
- Suponer que la sostenibilidad es automatica
- Ignorar costos recurrentes de mantenimiento

## 4. Formato de Salida (Markdown con headings obligatorios)

IMPORTANTE: El LLM DEBE usar los headings exactos indicados abajo.

```markdown
## Estrategia de Sostenibilidad del Proyecto

### Analisis de sostenibilidad por resultado

[Parrafo introductorio de 150+ palabras explicando el enfoque general de
sostenibilidad del proyecto, vinculado al OG y al contexto institucional
local. Incluir datos cuantitativos sobre capacidad institucional.]

### Estrategia de salida

[Parrafo de 150+ palabras describiendo que hara el proyecto en sus meses
finales para garantizar la continuidad. Incluir hitos temporales concretos
usando meses relativos (mes X al mes Y).]

### Financiamiento post-proyecto

[Parrafo de 150+ palabras identificando fuentes de financiamiento alternativas
por cada linea de actividad. Incluir montos estimados o porcentajes.]

### Transferencia de capacidades

[Parrafo de 150+ palabras describiendo el proceso de transferencia. Incluir
numero de personas formadas, manuales producidos, sesiones de acompanamiento.]

### Institucionalizacion

[Parrafo de 150+ palabras identificando instituciones que asumen
responsabilidad. Incluir acuerdos especificos, marcos normativos, planes
de desarrollo donde se inserta el proyecto.]

### Plan de transicion por fase

[Descripcion del cronograma de transicion usando meses relativos.]

| Fase | Periodo (meses) | Accion de transicion | Responsable |
|------|-----------------|---------------------|-------------|
| Ejecucion plena | Mes 1 al mes X | Actividades directas del proyecto | Equipo del proyecto |
| Transicion | Mes X al mes Y | Reduccion gradual, co-gestion | Proyecto + socios locales |
| Salida | Mes Y al mes Z | Socios locales operan autonomamente | Instituciones locales |

### Tabla de sostenibilidad por componente

| Componente / Resultado | Estrategia de sostenibilidad | Responsable post-proyecto | Fuente de financiamiento | Indicador de transferencia |
|------------------------|------------------------------|--------------------------|--------------------------|---------------------------|
| R1.1: [resultado] | [estrategia concreta] | [institucion] | [fuente] | [indicador medible] |
| R1.2: [resultado] | [estrategia concreta] | [institucion] | [fuente] | [indicador medible] |
| R2.1: [resultado] | [estrategia concreta] | [institucion] | [fuente] | [indicador medible] |
| ... | ... | ... | ... | ... |

### Riesgos para la sostenibilidad y mitigacion

| Riesgo | Probabilidad | Medida de mitigacion |
|--------|-------------|---------------------|
| [riesgo 1] | A/M/B | [mitigacion] |
| [riesgo 2] | A/M/B | [mitigacion] |
```

## 5. Ejemplo Completo

### Input (datos canonicos)

- OG: Contribuir a la mejora de las condiciones de vida de 5.000 familias
  agricolas del Altiplano Central
- OE1: Mayor retencion de humedad en los suelos agricolas
- OE2: Mayor disponibilidad de agua para riego comunitario
- R1.1: Parcelas con cobertura vegetal protectora establecida
- R2.1: Sistema de riego comunitario rehabilitado y operativo
- Duracion: 36 meses
- Organizacion: Fundacion AgroBolivia

### Output (extracto)

**Estrategia de salida:**
A partir del mes 24, el proyecto inicia la fase de transicion reduciendo
la asistencia tecnica directa de 5 a 2 dias por semana. En el mes 30, los
promotores locales asumen el 100% de las visitas de campo. En el mes 33,
se realiza la evaluacion final de transferencia y la firma de actas de
entrega a los comites comunitarios.

**Tabla de sostenibilidad por componente:**

| Componente | Estrategia | Responsable | Fuente | Indicador |
|------------|-----------|-------------|--------|-----------|
| R1.1: Parcelas con cobertura vegetal | Promotores locales capacitados replican tecnicas | Comite Agricola Municipal | Presupuesto POA municipal (Bs 50.000/ano) | 80% de parcelas mantienen cobertura al mes 48 |
| R2.1: Sistema de riego operativo | Comite de agua cobra tarifas y gestiona mantenimiento | Comite de Agua Potable y Riego | Tarifas de usuarios (EUR 2/mes/familia) | Sistema operativo al 90% de capacidad al mes 48 |

## 6. Reglas de Negocio

- **C24 obligatorio**: Los cuatro pilares (salida, financiamiento, transferencia,
  institucionalizacion) son OBLIGATORIOS. Omitir cualquiera es motivo de rechazo.
- **C18 coherencia**: OG, OEs y resultados se copian TEXTUALMENTE de datos canonicos.
- **C20 coherencia temporal**: La duracion del proyecto es fija, del dato canonico.
  No inventar duraciones alternativas.
- **Meses relativos**: PROHIBIDO usar anios absolutos (2024, 2025...). Solo meses
  relativos: "mes 1", "mes 24", "mes 36".
- **Cada resultado = una fila**: La tabla de sostenibilidad DEBE tener una fila
  por cada resultado esperado (RE_OE1..RE_OE5).
- **Financiamiento cuantificado**: Las fuentes de financiamiento post-proyecto deben
  incluir montos estimados o porcentajes, no solo nombres de instituciones.
- **PROHIBIDO**: Declaraciones genericas sin responsables, sin plazos o sin fuentes
  de financiamiento concretas.

## 7. Estandar de Calidad

- Extension minima: 1500 palabras
- Cada pilar de sostenibilidad con parrafo minimo de 150 palabras con estructura:
  afirmacion → evidencia → analisis → conexion
- Datos cuantitativos concretos en cada parrafo (montos, porcentajes, plazos,
  numero de beneficiarios)
- Tono: consultor senior PCM/EuropeAid con 20+ anos de experiencia
- La tabla de sostenibilidad por componente es OBLIGATORIA
- La tabla de plan de transicion por fase es OBLIGATORIA
- PROHIBIDO: frases genericas, texto sin datos, parrafos menores a 3 oraciones
- Referencias APA 7 cuando se citen marcos metodologicos o estudios

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por parrafo introductorio (80+ palabras)
- CADA tabla seguida por parrafo analitico (100+ palabras)
- NUNCA tablas de texto con "|" como separador en el documento final
