---
name: skill-doc-cap6-conclusiones
description: >
  Genera Capitulo VI — Conclusiones y Recomendaciones. Incluye conclusiones sistematizadas
  por OE con vinculacion al logframe, recomendaciones para politicas publicas y practica,
  limitaciones del estudio con estrategias de mitigacion, y lineas futuras de investigacion.
  Cierra el ciclo argumentativo del documento conectando hallazgos con el marco teorico.
type: skill_documento
version: 1.0.0

capitulo: "6"
word_target: 5000
tablas_requeridas:
  - "Conclusiones por OE (OE, conclusion, evidencia, indicador logrado)"
  - "Recomendaciones (nivel: politica publica / practica / investigacion, destinatario, accion)"
rag_budget: 10000

requires:
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.F5_LOGFRAME
  - Keys.F7_MARCO_LOGICO
  - Keys.PROBLEMA
  - Keys.SOLUCION_FINAL_TEXTO
  - Keys.CAUSAS_DIRECTAS
  - Keys.CAUSAS_ESTRUCTURALES
  - Keys.CONSECUENCIAS_DIRECTAS
  - Keys.CONSECUENCIAS_SISTEMICAS
  - Keys.F4_INDICADORES
  - Keys.VDP
  - Keys.VARIABLES_INDEPENDIENTES

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: autonomous
rag_sources:
  - "pcm_knowledge"
  - "academic_literature"
  - "policy_recommendations"
---

# Skill Doc Cap 6 — Conclusiones y Recomendaciones

## 1. Proposito

Generar el capitulo final sustantivo del documento que sistematiza las conclusiones del proyecto-tesis, formula recomendaciones en multiples niveles, identifica limitaciones del estudio con transparencia academica, y propone lineas futuras de investigacion. Este capitulo cierra el ciclo argumentativo conectando los hallazgos con el problema original, los objetivos planteados y el marco teorico.

Estructura interna obligatoria:

- 13.1 Conclusiones generales (1,500+ palabras)
  - 13.1.1 Conclusion sobre el objetivo general
  - 13.1.2 Conclusiones por objetivo especifico (TABLA)
  - 13.1.3 Contraste con el arbol de problemas
- 13.2 Recomendaciones (1,500+ palabras)
  - 13.2.1 Recomendaciones para politicas publicas
  - 13.2.2 Recomendaciones para la practica del desarrollo
  - 13.2.3 Recomendaciones para investigacion futura
  - 13.2.4 Tabla de recomendaciones (TABLA)
- 13.3 Limitaciones del estudio (1,000+ palabras)
  - 13.3.1 Limitaciones metodologicas
  - 13.3.2 Limitaciones contextuales
  - 13.3.3 Estrategias de mitigacion aplicadas
- 13.4 Lineas futuras de investigacion (1,000+ palabras)
  - 13.4.1 Extensiones directas del estudio
  - 13.4.2 Nuevas preguntas de investigacion emergentes
  - 13.4.3 Agenda de investigacion propuesta

**Nota sobre numeracion**: En la tesis de 13 capitulos, las conclusiones corresponden al Capitulo 13. Esta skill genera ese contenido.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Marco logico con REs e indicadores |
| `Keys.F7_MARCO_LOGICO` (`datos.f7.marco_logico`) | `dict` | Marco logico oficial |
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Solucion seleccionada |
| `Keys.CAUSAS_DIRECTAS` (`datos.f1.causas_directas`) | `list[str]` | Causas directas |
| `Keys.CAUSAS_ESTRUCTURALES` (`datos.f1.causas_estructurales`) | `list[str]` | Causas estructurales |
| `Keys.CONSECUENCIAS_DIRECTAS` (`datos.f1.consecuencias_directas`) | `list[str]` | Consecuencias directas |
| `Keys.CONSECUENCIAS_SISTEMICAS` (`datos.f1.consecuencias_sistemicas`) | `list[str]` | Consecuencias sistemicas |
| `Keys.F4_INDICADORES` (`datos.f4.indicadores`) | `list[dict]` | Indicadores |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables independientes |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Capitulo Conclusiones | document buffer | 4 secciones, 2 tablas, 5,000+ palabras |

## 3. Prompt Especializado

```
CAPITULO: CONCLUSIONES Y RECOMENDACIONES
EXTENSION MINIMA: 5,000+ palabras
CLAVES DATABUS:
  Keys.OG_FINAL — "{OG_FINAL}"
  Keys.OES_FINALES — {OES_FINALES}
  Keys.F5_LOGFRAME — {F5_LOGFRAME}
  Keys.F7_MARCO_LOGICO — {F7_MARCO_LOGICO}
  Keys.PROBLEMA — "{PROBLEMA}"
  Keys.SOLUCION_FINAL_TEXTO — "{SOLUCION_FINAL_TEXTO}"
  Keys.CAUSAS_DIRECTAS — {CAUSAS_DIRECTAS}
  Keys.CAUSAS_ESTRUCTURALES — {CAUSAS_ESTRUCTURALES}
  Keys.CONSECUENCIAS_DIRECTAS — {CONSECUENCIAS_DIRECTAS}
  Keys.CONSECUENCIAS_SISTEMICAS — {CONSECUENCIAS_SISTEMICAS}
  Keys.F4_INDICADORES — {F4_INDICADORES}
  Keys.VDP — "{VDP}"
  Keys.VARIABLES_INDEPENDIENTES — {VARIABLES_INDEPENDIENTES}

CONTEXTO RAG: {rag_context} (budget: 10,000 chars)
RAG QUERY: "conclusiones investigacion desarrollo social recomendaciones
  politicas publicas limitaciones metodologicas lineas futuras investigacion
  proyectos cooperacion EU evaluacion impacto"

=== 13.1 CONCLUSIONES GENERALES (1,500+ palabras) ===

13.1.1 Conclusion sobre el objetivo general (500+ palabras):
- Retomar "{OG_FINAL}" y evaluar en que medida el proyecto contribuye a lograrlo
- Vincular la conclusion con la solucion seleccionada "{SOLUCION_FINAL_TEXTO}"
- Referenciar los indicadores del logframe que sustentan la conclusion
- Conectar con el marco teorico (teoria del cambio, enfoques usados)
- NO limitarse a repetir el OG — analizar criticamente el alcance del logro

13.1.2 Conclusiones por objetivo especifico (600+ palabras + TABLA):
Para CADA OE en Keys.OES_FINALES:
- Enunciar el OE
- Conclusion especifica sobre su cumplimiento esperado
- Evidencia del logframe que sustenta la conclusion (indicador, meta)
- Conexion con la causa del arbol de problemas que aborda
- Contribucion al OG

TABLA OBLIGATORIA — CONCLUSIONES POR OE:
| OE | Conclusion | Causa abordada | Indicador clave | Nivel de logro esperado |
|----|-----------|---------------|-----------------|------------------------|
| OE1: {OES_FINALES[0]} | {conclusion1} | {CAUSAS_DIRECTAS[0]} | {indicador} | Alto/Medio/Parcial |
| OE2: {OES_FINALES[1]} | {conclusion2} | {CAUSAS_DIRECTAS[1]} | {indicador} | ... |
| ... | (1 fila por OE) |

13.1.3 Contraste con el arbol de problemas (400+ palabras):
- Revisar CADA causa (directa y estructural) y evaluar si el proyecto la aborda
- Identificar causas NO abordadas y explicar por que (fuera de alcance, recursos)
- Evaluar si las consecuencias esperan reducirse con la intervencion
- Analisis de lo que queda pendiente para resolver completamente el problema

=== 13.2 RECOMENDACIONES (1,500+ palabras) ===

13.2.1 Recomendaciones para politicas publicas (500+ palabras):
- Dirigidas a gobiernos locales, nacionales, donantes EU
- Basadas en hallazgos del proyecto, no genericas
- Incluir: que politica, que institucion, que accion concreta, que plazo
- Minimo 3 recomendaciones especificas con destinatario

13.2.2 Recomendaciones para la practica del desarrollo (500+ palabras):
- Dirigidas a ONG, cooperacion internacional, implementadores
- Lecciones aprendidas del diseno e implementacion
- Mejoras metodologicas para proyectos similares
- Escalabilidad y replicabilidad en otros contextos

13.2.3 Recomendaciones para investigacion futura (300+ palabras):
- Preguntas no respondidas que merecen investigacion adicional
- Mejoras al diseno metodologico para futuros estudios
- Temas emergentes identificados durante el proyecto

13.2.4 Tabla de recomendaciones:
TABLA OBLIGATORIA — RECOMENDACIONES:
| # | Nivel | Recomendacion | Destinatario | Plazo | Prioridad |
|---|-------|--------------|-------------|-------|-----------|
| 1 | Politica publica | {rec1} | Gobierno municipal | Corto | Alta |
| 2 | Practica | {rec2} | ONG del sector | Medio | Alta |
| 3 | Investigacion | {rec3} | Academia | Largo | Media |
| ... | (minimo 8 recomendaciones en 3 niveles) |

=== 13.3 LIMITACIONES DEL ESTUDIO (1,000+ palabras) ===

13.3.1 Limitaciones metodologicas (400+ palabras):
- Limitaciones del diseno de investigacion (cuasi-experimental: sin aleatorizacion,
  amenazas a validez interna/externa)
- Limitaciones de los instrumentos de medicion
- Limitaciones del tamano muestral y generalizabilidad
- Sesgo de seleccion o desercion si aplica

13.3.2 Limitaciones contextuales (300+ palabras):
- Factores externos no controlables (PESTEL)
- Limitaciones de recursos (presupuesto, tiempo, personal)
- Acceso a la poblacion beneficiaria
- Disponibilidad de datos de linea base

13.3.3 Estrategias de mitigacion (300+ palabras):
- Para CADA limitacion identificada, que se hizo o se hara para mitigarla
- Transparencia academica: reconocer limites sin invalidar el estudio
- Como las limitaciones afectan la interpretacion de resultados

=== 13.4 LINEAS FUTURAS DE INVESTIGACION (1,000+ palabras) ===

13.4.1 Extensiones directas (400+ palabras):
- Replicar el estudio con diseno experimental puro
- Ampliar a otras zonas geograficas o poblaciones
- Estudio longitudinal de sostenibilidad post-proyecto
- Evaluacion de impacto a largo plazo (3-5 anos)

13.4.2 Nuevas preguntas emergentes (300+ palabras):
- Preguntas que surgieron durante la formulacion/ejecucion
- Fenomenos observados no previstos en el diseno original
- Relaciones entre variables no exploradas

13.4.3 Agenda de investigacion propuesta (300+ palabras):
- Priorizar 5 temas de investigacion futura
- Para cada uno: pregunta, enfoque sugerido, poblacion, justificacion
- Conexion con agendas de investigacion del sector a nivel internacional

PROHIBIDO:
- Conclusiones que no se derivan de los datos del proyecto
- Recomendaciones genericas sin destinatario especifico
- Ocultar limitaciones metodologicas — transparencia es obligatoria
- Repetir textualmente secciones de capitulos anteriores
- Frases de relleno: "Es importante mencionar...", "En conclusion..."
- Introducir nueva informacion no presentada en capitulos previos

PROFUNDIDAD:
Analisis critico, no celebratorio. Reconocer logros Y limitaciones.
Cada conclusion conectada con evidencia del proyecto. Cada recomendacion
accionable y con destinatario concreto. Nivel academico doctoral.
```

## 4. Reglas de Calidad

1. Cada OE debe tener su conclusion con indicador de logro
2. Recomendaciones con destinatario especifico y plazo — no genericas
3. Limitaciones con estrategia de mitigacion — transparencia academica
4. Lineas futuras con preguntas concretas de investigacion
5. Coherencia con el arbol de problemas: verificar que causas se abordan
6. No introducir informacion nueva — solo sintetizar lo ya presentado

## 5. Validacion

- [ ] 5,000+ palabras totales
- [ ] 2 tablas: conclusiones por OE, recomendaciones
- [ ] 1 conclusion por cada OE con indicador y evidencia
- [ ] 8+ recomendaciones en 3 niveles (politica, practica, investigacion)
- [ ] Limitaciones metodologicas Y contextuales identificadas
- [ ] 5+ lineas futuras de investigacion priorizadas
- [ ] Sin informacion nueva no presentada en capitulos anteriores
