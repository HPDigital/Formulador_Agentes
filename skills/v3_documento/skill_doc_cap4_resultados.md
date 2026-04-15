---
name: skill-doc-cap4-resultados
description: >
  Genera Capitulo IV — Resultados Esperados, Plan de Acciones y Cronograma. Incluye
  resultados esperados por OE con tablas de indicadores, plan de acciones vinculado
  a cada resultado, tabla consolidada de actividades con recursos y responsables,
  y diagrama de Gantt por OE. Lee datos del logframe (F5), indicadores (F4),
  marco logico (F7), presupuesto (F8) y Gantt (F8).
type: skill_documento
version: 1.0.0

capitulo: "4"
word_target: 10000
tablas_requeridas:
  - "Resultados esperados por OE (1 tabla por OE con indicador, meta baseline, meta endline, fuente verificacion)"
  - "Tabla consolidada OE-RE-Indicadores-Fuentes de verificacion"
  - "Plan de acciones por resultado (OE x RE x Accion x Recursos x Responsable x Plazo)"
  - "Cronograma general de actividades (Diagrama de Gantt por OE, meses x actividades)"
rag_budget: 5000

requires:
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.F4_INDICADORES
  - Keys.F5_LOGFRAME
  - Keys.F5_ACTIVIDADES
  - Keys.F7_MARCO_LOGICO
  - Keys.F8_PRESUPUESTO
  - Keys.F8_GANTT
  - Keys.DURACION_MESES
  - Keys.CAUSAS_DIRECTAS
  - Keys.CAUSAS_ESTRUCTURALES

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "project_management"
---

# Skill Doc Cap 4 — Resultados Esperados, Plan de Acciones y Cronograma

## 1. Proposito

Generar el capitulo que presenta los resultados esperados del proyecto organizados por Objetivo Especifico, el plan de acciones detallado para alcanzar cada resultado, y el cronograma de implementacion. Este capitulo traduce la logica de intervencion (arbol de objetivos → logframe) en un plan operativo concreto con indicadores medibles, actividades, recursos y plazos.

Estructura interna obligatoria:

- Seccion A: Resultados Esperados por OE (Caps 3 de la tesis)
  - 3.1 Resultados esperados del OE1
  - 3.2 Resultados esperados del OE2
  - 3.3 Resultados esperados del OE3
  - 3.4 Resultados esperados del OE4 (si aplica)
  - 3.5 Tabla-resumen consolidada OE-RE-Indicadores-Fuentes
- Seccion B: Plan de Acciones (Cap 4 de la tesis)
  - 4.1 Estructura de acciones vinculadas a cada resultado
  - 4.2-4.4 Acciones por OE y resultado esperado
  - 4.5 Tabla-resumen consolidada de acciones
  - 4.6 Cronograma general (Gantt)

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos finales |
| `Keys.F4_INDICADORES` (`datos.f4.indicadores`) | `list[dict]` | Indicadores por variable/OE |
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Marco logico completo con OG, OEs, REs, indicadores |
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `list[dict]` | Actividades por resultado esperado |
| `Keys.F7_MARCO_LOGICO` (`datos.f7.marco_logico`) | `dict` | Marco logico oficial A.2 |
| `Keys.F8_PRESUPUESTO` (`datos.f8.presupuesto`) | `dict` | Presupuesto detallado |
| `Keys.F8_GANTT` (`datos.f8.gantt`) | `dict` | Cronograma Gantt |
| `Keys.DURACION_MESES` (`proyecto.duracion_meses`) | `int` | Duracion total del proyecto |
| `Keys.CAUSAS_DIRECTAS` (`datos.f1.causas_directas`) | `list[str]` | Causas directas (para trazabilidad) |
| `Keys.CAUSAS_ESTRUCTURALES` (`datos.f1.causas_estructurales`) | `list[str]` | Causas estructurales |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Capitulos 3-4 completos | document buffer | Resultados + acciones + Gantt, 10,000+ palabras |

## 3. Prompt Especializado

```
CAPITULOS: 3 (RESULTADOS ESPERADOS) + 4 (PLAN DE ACCIONES)
EXTENSION MINIMA: 10,000+ palabras combinadas
CLAVES DATABUS:
  Keys.OG_FINAL — "{OG_FINAL}"
  Keys.OES_FINALES — {OES_FINALES}
  Keys.F4_INDICADORES — {F4_INDICADORES}
  Keys.F5_LOGFRAME — {F5_LOGFRAME}
  Keys.F5_ACTIVIDADES — {F5_ACTIVIDADES}
  Keys.F7_MARCO_LOGICO — {F7_MARCO_LOGICO}
  Keys.F8_PRESUPUESTO — {F8_PRESUPUESTO}
  Keys.F8_GANTT — {F8_GANTT}
  Keys.DURACION_MESES — {DURACION_MESES}
  Keys.CAUSAS_DIRECTAS — {CAUSAS_DIRECTAS}
  Keys.CAUSAS_ESTRUCTURALES — {CAUSAS_ESTRUCTURALES}

CONTEXTO RAG: {rag_context} (budget: 5,000 chars)
RAG QUERY: "resultados esperados indicadores SMART logframe plan acciones
  cronograma Gantt gestion por resultados marco logico"

=== SECCION A: RESULTADOS ESPERADOS POR OE (5,000+ palabras) ===

Para CADA OE en Keys.OES_FINALES, generar una seccion completa:

3.{i} Resultados esperados del OE{i} (800+ palabras por OE):
- Enunciado del OE: "{OES_FINALES[i]}"
- Trazabilidad causal: de que causa del arbol de problemas se deriva este OE
  (usar Keys.CAUSAS_DIRECTAS y Keys.CAUSAS_ESTRUCTURALES)
- Resultado(s) esperado(s): extraer de Keys.F5_LOGFRAME los REs vinculados a este OE
- Para CADA resultado esperado:
  * Descripcion narrativa del cambio observable (200+ palabras)
  * Indicador SMART: extraer de Keys.F4_INDICADORES y Keys.F7_MARCO_LOGICO
  * Linea base (baseline): valor actual con fuente y ano
  * Meta (endline): valor objetivo al final del proyecto
  * Formula de calculo del indicador
  * Fuente de verificacion: documento/registro que certifica el logro
  * Medio de verificacion: como se obtiene la evidencia
  * Supuestos: condiciones externas necesarias

TABLA OBLIGATORIA por OE:
| RE | Indicador | Formula | Baseline | Meta | Fuente Verif. | Supuestos |
|----|-----------|---------|----------|------|---------------|-----------|
| RE1.1 | {indicador} | {formula} | {baseline} | {meta} | {fuente} | {supuesto} |
| RE1.2 | ... | ... | ... | ... | ... | ... |

3.5 Tabla-resumen consolidada:
TABLA OBLIGATORIA — CONSOLIDADA:
| OE | RE | Indicador IOV | Baseline | Meta | Fuente Verificacion |
|----|----|----|----------|------|-----|
| OE1 | RE1.1 | {iov} | {bl} | {meta} | {fv} |
| OE1 | RE1.2 | ... | ... | ... | ... |
| OE2 | RE2.1 | ... | ... | ... | ... |
| ... | (TODOS los REs de TODOS los OEs) |

REGLA CRITICA: Los indicadores de esta tabla DEBEN ser identicos a los de
Keys.F4_INDICADORES y Keys.F7_MARCO_LOGICO. NO inventar indicadores nuevos.
Regla de coherencia transversal (Regla 6).

=== SECCION B: PLAN DE ACCIONES (5,000+ palabras) ===

4.1 Estructura de acciones vinculadas a cada resultado (300+ palabras):
- Explicar la logica de vinculacion RE → Acciones
- Como las acciones producen los entregables que verifican los indicadores
- Principio de necesidad y suficiencia

4.2-4.4 Acciones por OE (1,200+ palabras por OE):
Para CADA OE, para CADA RE, listar las acciones de Keys.F5_ACTIVIDADES:
- Descripcion de la accion (que, como, donde)
- Recursos necesarios (humanos, materiales, financieros) — de Keys.F8_PRESUPUESTO
- Responsable de ejecucion
- Plazo (mes inicio, mes fin) — de Keys.F8_GANTT
- Entregable verificable
- Costo estimado — de Keys.F8_PRESUPUESTO

4.5 Tabla-resumen consolidada de acciones:
TABLA OBLIGATORIA:
| OE | RE | Accion | Recursos | Responsable | Mes inicio | Mes fin | Costo (EUR) |
|----|----|----|----------|-------------|------------|---------|-------------|
| OE1 | RE1.1 | A1.1.1 | {recursos} | {resp} | M1 | M3 | {costo} |
| ... | (TODAS las acciones de TODOS los REs) |

4.6 Cronograma general de actividades (Diagrama de Gantt):
TABLA OBLIGATORIA — GANTT:
| Actividad | M1 | M2 | M3 | M4 | ... | M{DURACION_MESES} |
|-----------|----|----|----|----|-----|----|
| OE1 | | | | | | |
| A1.1.1 | XX | XX | | | | |
| A1.1.2 | | XX | XX | | | |
| OE2 | | | | | | |
| A2.1.1 | | | XX | XX | XX | |
| ... | (TODAS las actividades con marcas temporales) |

Ensamblar DIRECTAMENTE desde Keys.F8_GANTT — no inventar plazos nuevos.

PROHIBIDO:
- Inventar indicadores que no esten en Keys.F4_INDICADORES o Keys.F7_MARCO_LOGICO
- Crear actividades que no esten en Keys.F5_ACTIVIDADES
- Asignar costos diferentes a los de Keys.F8_PRESUPUESTO
- Modificar plazos respecto a Keys.F8_GANTT
- Frases de relleno sin contenido operativo

PROFUNDIDAD:
Cada resultado esperado con narrativa de cambio social, no solo indicadores.
Cada accion con detalle operativo suficiente para implementacion real.
Trazabilidad completa: causa → OE → RE → accion → indicador → verificacion.
```

## 4. Reglas de Calidad

1. Indicadores IDENTICOS a los de F4/F7 — coherencia transversal obligatoria (Regla 6)
2. Actividades IDENTICAS a las de F5 — no inventar ni omitir
3. Costos IDENTICOS a los de F8 — trazabilidad presupuestal
4. Plazos del Gantt IDENTICOS a los de F8 — coherencia temporal
5. Cada OE debe tener al menos 1 RE con indicador, baseline y meta
6. La tabla consolidada debe cubrir TODOS los OEs sin excepcion
7. Trazabilidad causa → OE visible en la narrativa

## 5. Validacion

- [ ] 10,000+ palabras totales
- [ ] 1 tabla de indicadores por OE + 1 consolidada + 1 de acciones + 1 Gantt (minimo 4+N tablas)
- [ ] Todos los OEs cubiertos con resultados y acciones
- [ ] Indicadores = F4_INDICADORES = F7_MARCO_LOGICO (sin discrepancias)
- [ ] Actividades = F5_ACTIVIDADES (sin omisiones)
- [ ] Costos = F8_PRESUPUESTO (sin diferencias)
- [ ] Gantt cubre los {DURACION_MESES} meses completos
