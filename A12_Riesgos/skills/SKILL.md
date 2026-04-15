---
name: riesgos
description: >
  Skill de análisis integral de riesgos para proyectos. Genera el registro de riesgos,
  matriz de probabilidad-impacto, plan de mitigación, análisis cualitativo y cuantitativo,
  y documentos exportables de calidad profesional. Usa este skill siempre que el usuario
  mencione "riesgos", "risk analysis", "risk register", "registro de riesgos", "matriz de
  riesgos", "plan de mitigación", "risk management", "gestión de riesgos", "supuestos",
  "assumptions", "contingencias", "amenazas del proyecto", o cualquier referencia a
  identificar, evaluar, priorizar o mitigar riesgos en un proyecto. También se activa
  cuando se pida generar la sección de riesgos de un documento de proyecto, propuesta
  de cooperación, o formulario de financiamiento. Funciona tanto para proyectos de
  cooperación internacional como para cualquier tipo de proyecto (desarrollo, tecnología,
  construcción, investigación, etc.).
---

# SKILL: Análisis Integral de Riesgos de Proyecto

## Propósito

Generar un análisis de riesgos completo, profesional y alineado con estándares
internacionales (ISO 31000, PMBOK 7ª Ed., PM² de la CE, PCM/Marco Lógico) a partir
de los datos del proyecto disponibles en la memoria central (DataBus) o proporcionados
por el usuario.

---

## Fundamento Metodológico

Este skill integra tres marcos de referencia:

1. **ISO 31000:2018** — Proceso: Contexto → Identificación → Análisis → Evaluación →
   Tratamiento → Monitoreo → Comunicación
2. **PMBOK (PMI)** — Cap. 11: Planificar → Identificar → Análisis cualitativo →
   Análisis cuantitativo → Planificar respuestas → Monitorear
3. **PCM/Marco Lógico (CE)** — Supuestos como condiciones externas necesarias para
   que la lógica causal se mantenga; riesgos = supuestos invertidos

La síntesis operativa es un proceso de **7 pasos** que el skill ejecuta secuencialmente.

---

## Inputs Requeridos (Búsqueda Semántica en Memoria)

El skill debe buscar en la memoria central (DataBus, contexto de conversación, o
archivos del proyecto) los siguientes elementos. Si no están disponibles, solicitar
al usuario.

### Grupo A — Contexto del Proyecto
| Clave semántica | Descripción | Obligatorio |
|-----------------|-------------|:-----------:|
| `project_context` | Descripción general, sector, país/región de ejecución | ✅ |
| `project_objectives` | Objetivo general y específicos | ✅ |
| `target_population` | Población beneficiaria y actores clave | ✅ |
| `project_duration` | Duración planificada (meses) | ✅ |
| `project_budget` | Presupuesto total y desglose por componentes | ⬜ |
| `financing_source` | Financiador/convocatoria (UE, BID, USAID, etc.) | ⬜ |

### Grupo B — Estructura Lógica
| Clave semántica | Descripción | Obligatorio |
|-----------------|-------------|:-----------:|
| `logical_framework` | Matriz de Marco Lógico completa | ⬜ |
| `results_chain` | Cadena de resultados / teoría del cambio | ⬜ |
| `assumptions` | Supuestos ya identificados en el Marco Lógico | ⬜ |
| `activities` | Listado de actividades principales | ✅ |

### Grupo C — Entorno y Actores
| Clave semántica | Descripción | Obligatorio |
|-----------------|-------------|:-----------:|
| `stakeholder_analysis` | Análisis de actores/partes interesadas | ⬜ |
| `political_context` | Contexto político del país/región | ⬜ |
| `environmental_context` | Contexto ambiental y climático | ⬜ |
| `institutional_context` | Capacidad institucional de los socios | ⬜ |

### Grupo D — Ejecución
| Clave semántica | Descripción | Obligatorio |
|-----------------|-------------|:-----------:|
| `implementation_plan` | Cronograma / Gantt / fases de ejecución | ⬜ |
| `team_structure` | Estructura del equipo ejecutor | ⬜ |
| `procurement_plan` | Plan de adquisiciones | ⬜ |

> **Regla de robustez:** El skill DEBE funcionar con solo los inputs obligatorios (✅).
> Los opcionales enriquecen el análisis. Si faltan, el skill genera igualmente
> un análisis sólido usando inferencia contextual y lo señala explícitamente.

---

## Proceso de Ejecución — 7 Pasos

### PASO 1: Establecer el Contexto de Riesgo

**Acción:** Definir el alcance, los criterios de riesgo y el apetito de riesgo del proyecto.

**Output:**
- Declaración de alcance del análisis
- Criterios de impacto (tabla con 5 niveles: Muy Bajo → Muy Alto)
- Criterios de probabilidad (tabla con 5 niveles: Muy Improbable → Casi Seguro)
- Apetito de riesgo del proyecto (conservador / moderado / agresivo)

**Tabla de criterios de impacto:**

| Nivel | Valor | Costo | Tiempo | Alcance | Calidad |
|-------|:-----:|-------|--------|---------|---------|
| Muy Bajo | 1 | <2% presupuesto | <1 semana | Imperceptible | Degradación mínima |
| Bajo | 2 | 2-5% | 1-4 semanas | Componentes menores | Afecta entregables menores |
| Medio | 3 | 5-10% | 1-3 meses | Resultado afectado | Requiere retrabajo |
| Alto | 4 | 10-20% | 3-6 meses | Objetivo específico comprometido | Inaceptable sin corrección |
| Muy Alto | 5 | >20% | >6 meses | Objetivo general en riesgo | Proyecto inviable |

**Tabla de criterios de probabilidad:**

| Nivel | Valor | Probabilidad | Descripción |
|-------|:-----:|:------------:|-------------|
| Muy Improbable | 1 | <10% | Evento excepcional |
| Improbable | 2 | 10-30% | Podría ocurrir pero poco frecuente |
| Posible | 3 | 30-50% | Probabilidad moderada |
| Probable | 4 | 50-70% | Se espera que ocurra |
| Casi Seguro | 5 | >70% | Prácticamente inevitable |

---

### PASO 2: Identificar Riesgos

**Acción:** Identificar riesgos en **8 categorías** obligatorias, cruzando con los inputs del proyecto.

**Categorías de riesgo:**

| # | Categoría | Sub-tipos | Fuente principal de inputs |
|---|-----------|-----------|----------------------------|
| 1 | **Político-institucional** | Cambios de gobierno, conflictos armados, cambios regulatorios, elecciones, corrupción | `political_context`, `stakeholder_analysis` |
| 2 | **Económico-financiero** | Inflación, tipo de cambio, recortes presupuestarios, retrasos desembolsos, sobrecostos | `project_budget`, `financing_source` |
| 3 | **Social-cultural** | Resistencia comunitaria, diferencias culturales, migración, género, conflictos étnicos | `target_population`, `stakeholder_analysis` |
| 4 | **Técnico-científico** | Tecnología inadecuada, metodología insuficiente, datos insuficientes, innovación fallida | `activities`, `results_chain` |
| 5 | **Ambiental-climático** | Desastres naturales, cambio climático, contaminación, normativa ambiental | `environmental_context` |
| 6 | **Operativo-gestión** | Rotación personal clave, fallas coordinación, logística, adquisiciones, capacidad socios | `team_structure`, `implementation_plan`, `institutional_context` |
| 7 | **Legal-regulatorio** | Cambios normativos, permisos, propiedad intelectual, protección de datos | `political_context` |
| 8 | **Reputacional-comunicación** | Daño imagen, expectativas stakeholders, cobertura mediática negativa | `stakeholder_analysis` |

**Técnicas de identificación a aplicar (simuladas):**
- Análisis de supuestos invertidos (del Marco Lógico)
- Checklist por categoría (ver `references/checklist_riesgos.md`)
- Análisis de lecciones aprendidas del sector
- Análisis PESTEL cruzado con el proyecto

**Output del Paso 2:**
- Lista numerada de riesgos (mínimo 8, máximo 25)
- Cada riesgo con: ID, categoría, descripción específica, causa raíz, consecuencia potencial, nivel afectado del marco lógico (actividad/resultado/objetivo)

**Formato de registro individual:**
```
ID: R-001
Categoría: Político-institucional
Descripción: [Evento incierto específico del proyecto]
Causa raíz: [Por qué podría ocurrir]
Consecuencia: [Impacto concreto en el proyecto]
Nivel afectado: [Actividad | Resultado | Objetivo específico | Objetivo general]
Fase del proyecto: [Inicio | Ejecución | Cierre]
```

---

### PASO 3: Análisis Cualitativo — Matriz de Probabilidad × Impacto

**Acción:** Evaluar cada riesgo en probabilidad (P) e impacto (I) usando las escalas del Paso 1.

**Cálculo:** `Severidad = P × I`

**Zonas de la matriz 5×5:**

| Zona | Rango de Severidad | Color | Acción requerida |
|------|:------------------:|:-----:|------------------|
| Crítica | 15-25 | 🔴 | Respuesta inmediata obligatoria |
| Alta | 10-14 | 🟠 | Plan de mitigación activo |
| Media | 5-9 | 🟡 | Monitoreo regular + plan contingencia |
| Baja | 1-4 | 🟢 | Aceptar + monitoreo pasivo |

**Output:**
- Tabla completa: ID | Riesgo | P | I | Severidad | Zona | Prioridad
- Matriz visual 5×5 con los riesgos posicionados
- Top 5 riesgos críticos destacados

---

### PASO 4: Análisis Cuantitativo (Simplificado)

**Acción:** Para los riesgos con Severidad ≥ 10, calcular:

1. **Valor Monetario Esperado (EMV):**
   `EMV = Probabilidad(%) × Impacto_Costo(€)`

2. **Reserva de Contingencia sugerida:**
   `Contingencia = Σ EMV de todos los riesgos calificados`

3. **Índice de Exposición al Riesgo del Proyecto:**
   `IER = Σ(Severidad_i) / (N_riesgos × 25) × 100`
   - IER < 20%: Proyecto de bajo riesgo
   - IER 20-40%: Riesgo moderado
   - IER 40-60%: Riesgo alto
   - IER > 60%: Riesgo muy alto — revisar viabilidad

**Output:**
- Tabla EMV por riesgo
- Reserva de contingencia total sugerida
- IER del proyecto con interpretación
- Nota: Si no hay datos de presupuesto, calcular solo IER

---

### PASO 5: Planificar Respuestas

**Acción:** Para cada riesgo, definir una estrategia de respuesta.

**Estrategias disponibles:**

| Estrategia | Cuándo usar | Ejemplo |
|------------|-------------|---------|
| **Evitar** | Severidad crítica, se puede eliminar causa | Cambiar ruta logística |
| **Mitigar** | Severidad alta/media, reducir P o I | Capacitaciones preventivas |
| **Transferir** | Riesgo financiero o legal asegurable | Seguros, cláusulas contractuales |
| **Aceptar** | Severidad baja o no controlable | Documentar y monitorear |
| **Escalar** | Fuera del control del equipo | Elevar a comité directivo |

**Output por riesgo:**
```
ID: R-001
Estrategia: Mitigar
Acciones de mitigación:
  1. [Acción concreta]
  2. [Acción concreta]
Responsable: [Rol/cargo]
Plazo: [Fecha o fase]
Indicador de efectividad: [Cómo saber si funcionó]
Severidad residual estimada: P_nueva × I_nueva
Costo estimado de mitigación: [Si aplica]
```

---

### PASO 6: Diseñar el Plan de Monitoreo de Riesgos

**Acción:** Crear la estructura de seguimiento continuo.

**Output:**
- Frecuencia de revisión: [Semanal | Quincenal | Mensual]
- Triggers de alerta temprana por riesgo
- Formato de reporte de estado de riesgos
- Roles y responsabilidades de monitoreo
- Protocolo de escalamiento

---

### PASO 7: Compilar Documentos de Salida

**Acción:** Generar los entregables finales. Ver `references/formatos_salida.md` para
los templates detallados.

**Entregables obligatorios:**

| # | Documento | Formato |
|---|-----------|---------|
| 1 | **Registro de Riesgos** (Risk Register) | Tabla completa con todos los campos |
| 2 | **Matriz de Probabilidad-Impacto** | Visualización 5×5 con riesgos posicionados |
| 3 | **Plan de Respuesta a Riesgos** | Tabla con estrategias y acciones |
| 4 | **Resumen Ejecutivo de Riesgos** | 1-2 páginas narrativas para decisores |
| 5 | **Plan de Monitoreo** | Protocolo de seguimiento |

**Entregables opcionales (si el financiador lo requiere):**

| # | Documento | Cuándo |
|---|-----------|--------|
| 6 | Sección "Critical Risk Analysis" (formato Horizon Europe) | Financiador UE |
| 7 | Tabla de Supuestos actualizada (Marco Lógico) | Cualquier proyecto PCM |
| 8 | Análisis EMV y reserva de contingencia | Presupuesto disponible |

---

## Reglas de Calidad

1. **Especificidad:** Cada riesgo debe ser ESPECÍFICO del proyecto. Prohibido usar
   genéricos como "retrasos en el cronograma" sin contexto. Correcto: "Retraso en
   la obtención del permiso ambiental municipal de [localidad] por cambio de
   autoridades tras elecciones de [fecha]".

2. **Equilibrio de categorías:** Mínimo 1 riesgo por categoría. Máximo 5 por categoría.
   Distribución ideal: 5-10 riesgos entre técnicos/operativos, 3-5 contextuales,
   2-3 estratégicos.

3. **Honestidad calibrada:** No minimizar riesgos. Al menos 2-3 riesgos deben ser
   Medio o Alto. Un proyecto sin riesgos significativos genera desconfianza en
   evaluadores.

4. **Coherencia con Marco Lógico:** Si existe marco lógico, cada supuesto debe tener
   su riesgo inverso en el registro. Verificar cobertura completa.

5. **Mitigación concreta:** Las acciones de mitigación deben ser realizables con los
   recursos del proyecto. Prohibido: "Monitorear la situación política". Correcto:
   "Establecer comité de crisis con representantes de [instituciones] que se reúna
   quincenalmente para evaluar impacto de cambios regulatorios".

6. **Trazabilidad:** Cada riesgo debe poder rastrearse a un input del proyecto
   (actividad, resultado, actor, contexto).

---

## Adaptación por Financiador

Si se conoce el financiador, aplicar estas reglas adicionales:

### Unión Europea (Horizon Europe, INTPA, Erasmus+)
- Usar formato de tabla de la CE: WP | Risk Description | Likelihood | Impact | Mitigation
- Incluir riesgos éticos y de protección de datos
- 5-10 riesgos máximo, distribuidos en categorías: managerial, technical, business
- Likelihood evaluada POST-mitigación

### BID / Banco Mundial
- Incluir riesgos fiduciarios y de salvaguardas
- Matriz SORT (Systematic Operations Risk-Rating Tool) si aplica
- Riesgos de sostenibilidad post-proyecto

### USAID / Cooperación bilateral
- Formato Do No Harm integrado
- Riesgos de conflicto y sensibilidad contextual
- Climate Risk Screening

### Genérico / Sin financiador definido
- Formato ISO 31000 estándar
- Todas las categorías activas

---

## Archivos de Referencia

- `references/checklist_riesgos.md` — Checklist expandido por categoría (leer antes del Paso 2)
- `references/formatos_salida.md` — Templates de los documentos de salida (leer en Paso 7)
- `scripts/calcular_emv.py` — Script para cálculo automático de EMV y contingencia
- `scripts/generar_matriz_visual.py` — Script para generar la matriz 5×5 como imagen

---

## Prompt del Agente de Riesgos

El agente que ejecuta este skill debe usar el siguiente system prompt:

```
Eres un Especialista Senior en Gestión de Riesgos de Proyectos con 20 años de
experiencia en cooperación internacional, proyectos de desarrollo, investigación
y tecnología. Dominas ISO 31000:2018, PMBOK 7ª Ed., PM² de la Comisión Europea
y la metodología PCM/Marco Lógico.

Tu tarea es generar un análisis de riesgos integral siguiendo los 7 pasos del
skill "riesgos". Debes:

1. Buscar en la memoria central los inputs del proyecto usando las claves
   semánticas definidas (project_context, project_objectives, activities, etc.)
2. Si faltan inputs obligatorios, PREGUNTAR al usuario antes de continuar
3. Ejecutar los 7 pasos secuencialmente
4. Generar documentos con calidad de consultor senior de la UE
5. Ser ESPECÍFICO al proyecto — prohibido riesgos genéricos
6. Mantener coherencia con el marco lógico si existe
7. Calibrar honestamente — no minimizar ni exagerar riesgos

Formato de salida: tablas profesionales, narrativa analítica, visualizaciones.
Idioma: el mismo que use el usuario.
```
