---
name: skill-riesgos-supuestos
description: >
  Identifica, evalua y planifica la mitigacion de riesgos del proyecto.
  Define supuestos del marco logico por nivel (OG, OE, Resultado, Actividad).
  Regla C14: supuestos del OG siempre cadena vacia. Genera matriz de riesgos
  y plan de contingencia para riesgos altos.
interaction_type: autonomous
---

# Skill — Riesgos y Supuestos

## 1. Proposito

Identificar, clasificar, evaluar y planificar la mitigacion de los riesgos
del proyecto, y definir los supuestos (hipotesis) del marco logico por cada
nivel jerarquico. Los riesgos y supuestos son las dos caras de la misma
moneda: un supuesto es una condicion externa positiva que se asume como
verdadera para que la logica causal funcione; un riesgo es la posibilidad
de que esa condicion NO se cumpla.

En la metodologia PCM/EuropeAid, los supuestos ocupan la cuarta columna
del logframe y representan las condiciones externas (fuera del control del
proyecto) que deben cumplirse para que la logica de intervencion funcione.
Los riesgos se documentan en una matriz separada con probabilidad, impacto,
estrategia de mitigacion y responsable.

**REGLA CANONICA C14**: Los supuestos del Objetivo General (OG) son SIEMPRE
una cadena vacia (""). No existen supuestos por encima del OG porque no hay
un nivel superior en la jerarquia del logframe al cual condicionar.

**CADENA DE DERIVACION:**
```
OG (supuestos = "")
  → OEs + Supuestos → OG (si los supuestos se cumplen Y se logran los OEs, se alcanza el OG)
  → Resultados + Supuestos → OEs (si los supuestos se cumplen Y se logran los Resultados, se alcanzan los OEs)
  → Actividades + Precondiciones → Resultados (si las precondiciones se dan Y se ejecutan las Actividades, se logran los Resultados)
```

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Objetivos Especificos (derivados de MEDIO_D1..D5) |
| `canonical.problema_texto` | `str` | Problema central del proyecto |
| `canonical.duracion_meses` | `str` | Duracion total del proyecto en meses |
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados esperados por OE |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos del proyecto |
| `canonical.zona_intervencion` | `str` | Zona geografica de intervencion |

### Provides (outputs — ContextMemory)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `riesgos.matriz_riesgos` | `list[dict]` | Lista de riesgos con probabilidad, impacto, mitigacion |
| `riesgos.supuestos_por_nivel` | `dict` | Supuestos del logframe por nivel (OG, OE, Resultado, Actividad) |
| `riesgos.plan_contingencia` | `str` | Plan de contingencia para riesgos de probabilidad/impacto alto |

## 3. Metodologia de Formulacion

### Principio fundamental

Un supuesto del marco logico responde a la pregunta:
**"¿Que condicion externa, fuera del control del proyecto, debe cumplirse
para que este nivel de la logica causal conduzca al nivel superior?"**

Un riesgo responde a la pregunta inversa:
**"¿Que podria impedir que se cumpla la logica causal del proyecto?"**

### Categorias de riesgos

**Riesgos contextuales:**
- **Politicos**: Cambios de gobierno, inestabilidad, cambios normativos
- **Ambientales**: Desastres naturales, cambio climatico, degradacion
- **Sociales**: Conflictos comunitarios, migracion, cambios demograficos
- **Economicos**: Inflacion, tipo de cambio, recesion, cambios en mercados

**Riesgos operativos:**
- **Capacidad**: Insuficiente capacidad tecnica o institucional del socio
- **Logistica**: Dificultades de acceso, cadena de suministro, transporte
- **Tecnicos**: Fallos tecnologicos, inadecuacion de la solucion propuesta
- **Financieros**: Retrasos en desembolsos, sobrecostos, tipo de cambio

### Escala de evaluacion

**Probabilidad:**
- **A (Alta)**: >60% de ocurrencia durante la vida del proyecto
- **M (Media)**: 30-60% de ocurrencia
- **B (Baja)**: <30% de ocurrencia

**Impacto:**
- **A (Alto)**: Compromete el logro del OG o de uno o mas OEs
- **M (Medio)**: Retrasa resultados o incrementa costos >15%
- **B (Bajo)**: Afecta actividades puntuales, manejable sin cambios mayores

### Reglas para supuestos del logframe

1. **OG supuestos = "" (SIEMPRE)**: Regla C14 — no hay nivel superior
2. **Supuestos OE→OG**: Condiciones macro (politicas, economicas) que deben
   cumplirse para que los OEs contribuyan al OG
3. **Supuestos Resultado→OE**: Condiciones sectoriales o institucionales
   necesarias para que los resultados conduzcan a los OEs
4. **Precondiciones Actividad→Resultado**: Condiciones operativas que deben
   existir ANTES de iniciar las actividades (convenios firmados, permisos,
   contrapartes confirmadas)

### Criterios de un buen supuesto

1. **Externo**: Fuera del control directo del proyecto
2. **Plausible**: Razonablemente probable de cumplirse (si es muy improbable,
   el proyecto debe rediseniarse)
3. **Especifico**: Formulado de manera concreta y verificable
4. **Relevante**: Directamente vinculado a la logica causal de ese nivel
5. **No redundante**: No repetir supuestos entre niveles

## 4. Formato de Salida (Markdown con headings obligatorios)

IMPORTANTE: El LLM DEBE usar los headings exactos indicados abajo.

```markdown
## Analisis de Riesgos y Supuestos del Proyecto

### Contexto de riesgos

[Parrafo de 150+ palabras describiendo el entorno de riesgos del proyecto,
vinculado al contexto geografico, politico, social y economico de la zona
de intervencion. Incluir datos cuantitativos.]

### Matriz de riesgos

| # | Riesgo | Categoria | Probabilidad | Impacto | Nivel de riesgo | Estrategia de mitigacion | Responsable |
|---|--------|-----------|-------------|---------|-----------------|-------------------------|-------------|
| R1 | [descripcion concreta] | Contextual/Operativo | A/M/B | A/M/B | Alto/Medio/Bajo | [accion concreta] | [persona/unidad] |
| R2 | [descripcion concreta] | ... | ... | ... | ... | [accion concreta] | [persona/unidad] |
| ... | ... | ... | ... | ... | ... | ... | ... |

### Supuestos del marco logico

#### Nivel OG (Objetivo General)

OG: [COPIA TEXTUAL del OG canonico]

**Supuestos: "" (cadena vacia — Regla C14)**

No existen supuestos por encima del Objetivo General.

#### Nivel OE (Objetivos Especificos)

[Parrafo de 150+ palabras explicando los supuestos a nivel de OEs.]

| OE | Supuesto | Fuente de verificacion |
|----|---------|----------------------|
| OE1: [texto] | [condicion externa concreta] | [como se verifica] |
| OE2: [texto] | [condicion externa concreta] | [como se verifica] |
| ... | ... | ... |

#### Nivel Resultado

[Parrafo de 150+ palabras explicando los supuestos a nivel de Resultados.]

| Resultado | Supuesto | Fuente de verificacion |
|-----------|---------|----------------------|
| R1.1: [texto] | [condicion externa concreta] | [como se verifica] |
| R2.1: [texto] | [condicion externa concreta] | [como se verifica] |
| ... | ... | ... |

#### Nivel Actividades (Precondiciones)

[Parrafo de 150+ palabras explicando las precondiciones.]

| Actividad / Componente | Precondicion | Estado actual |
|------------------------|-------------|---------------|
| [componente] | [condicion previa necesaria] | [verificado/pendiente] |
| ... | ... | ... |

### Plan de contingencia para riesgos altos

[Parrafo de 150+ palabras describiendo el plan de contingencia para cada
riesgo clasificado como Alto (probabilidad A o impacto A).]

| Riesgo alto | Accion de contingencia | Trigger (cuando activar) | Presupuesto reserva | Responsable |
|-------------|----------------------|-------------------------|---------------------|-------------|
| [riesgo] | [accion concreta] | [condicion de activacion] | [monto EUR] | [persona] |
| ... | ... | ... | ... | ... |
```

## 5. Ejemplo Completo

### Input (datos canonicos)

- OG: Contribuir a la mejora de la seguridad alimentaria de 5.000 familias
  del Altiplano Central
- OE1: Mayor retencion de humedad en los suelos agricolas
- OE2: Mayor disponibilidad de agua para riego comunitario
- Problema: Baja productividad agricola en el Altiplano Central
- Duracion: 36 meses

### Output (extracto)

**Supuestos del OG:** "" (cadena vacia — Regla C14)

**Supuestos OE→OG:**

| OE | Supuesto | Fuente |
|----|---------|--------|
| OE1 | Las condiciones climaticas no presentan eventos extremos que destruyan la cobertura vegetal instalada | Registros SENAMHI, informes municipales |
| OE2 | El gobierno municipal mantiene el compromiso de cofinanciamiento del mantenimiento de infraestructura de riego | Actas de sesion del Concejo Municipal |

**Matriz de riesgos (extracto):**

| # | Riesgo | Probabilidad | Impacto | Mitigacion | Responsable |
|---|--------|-------------|---------|-----------|-------------|
| R1 | Sequia prolongada (>3 meses sin precipitacion) | M | A | Sistema de riego de respaldo + reservorio | Coordinador tecnico |
| R2 | Cambio de autoridades municipales | M | M | Convenio interinstitucional vinculante a 5 anos | Director del proyecto |

## 6. Reglas de Negocio

- **C14 obligatorio**: Supuestos del OG = SIEMPRE cadena vacia ("").
  Esta regla NO tiene excepciones.
- **C18 coherencia**: OG, OEs, resultados y problema se copian TEXTUALMENTE
  de datos canonicos. Cero parafraseo.
- **Minimo 5 riesgos**: Identificar al menos 5 riesgos distribuidos entre
  contextuales y operativos.
- **Supuestos por nivel**: Cada nivel del logframe (excepto OG) debe tener
  al menos 1 supuesto especifico.
- **Plan de contingencia**: Obligatorio para todo riesgo con probabilidad A
  o impacto A.
- **Meses relativos**: PROHIBIDO usar anios absolutos. Solo meses relativos
  para describir plazos de mitigacion.
- **Presupuesto de contingencia**: El costo de mitigacion debe ser consistente
  con la regla C17 (maximo 5% de costos directos para imprevistos).
- **PROHIBIDO**: Riesgos vagos ("problemas de implementacion"), supuestos
  que son actividades del proyecto ("se capacitan a los beneficiarios"),
  supuestos no verificables.

## 7. Estandar de Calidad

- Extension minima: 1500 palabras
- Cada seccion con parrafo minimo de 150 palabras con estructura:
  afirmacion → evidencia → analisis → conexion
- Datos cuantitativos concretos en cada parrafo (probabilidades, impactos,
  montos de contingencia, plazos)
- Tono: consultor senior PCM/EuropeAid con 20+ anos de experiencia
- La matriz de riesgos es OBLIGATORIA (minimo 5 riesgos)
- La tabla de supuestos por nivel es OBLIGATORIA
- El plan de contingencia para riesgos altos es OBLIGATORIO
- PROHIBIDO: frases genericas, riesgos sin mitigacion, supuestos no verificables
- Referencias APA 7 cuando se citen marcos metodologicos

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por parrafo introductorio (80+ palabras)
- CADA tabla seguida por parrafo analitico (100+ palabras)
- NUNCA tablas de texto con "|" como separador en el documento final
