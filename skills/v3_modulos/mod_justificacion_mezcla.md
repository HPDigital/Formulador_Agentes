---
name: mod-justificacion-mezcla
description: >
  Justifica el uso de metodos mixtos con definicion de prioridad, timing y proposito de la mezcla para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: []
opcional_con: [mod-integracion-mixta]

requires:
  - Keys.PROBLEMA
  - Keys.OES_FINALES
  - Keys.INV_HIPOTESIS_GENERAL

provides:
  - Keys.INV_INTEGRACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Justificacion de Metodos Mixtos

## 1. Proposito

Este modulo genera la seccion de justificacion del diseño mixto del Capitulo III. Responde a la pregunta fundamental: por que un solo enfoque (cuantitativo o cualitativo) es insuficiente para abordar el problema y los objetivos de esta investigacion. Cubre la posicion paradigmatica (pragmatismo), la definicion de prioridad (QUAN→QUAL, QUAL→QUAN o igual), el timing (secuencial o concurrente), el proposito de la mezcla (complementariedad, desarrollo, expansion, triangulacion, iniciacion) segun Greene, Caracelli y Graham (1989) y la notacion de Creswell y Plano Clark (2018).

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.INV_HIPOTESIS_GENERAL` (`datos.inv.hipotesis_general`) | `dict` | Hipotesis general (componente cuantitativo) |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_INTEGRACION` (`datos.inv.integracion`) | `dict` | Justificacion de la mezcla: paradigma, prioridad, timing, proposito (parcial — se completa con mod-integracion-mixta) |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion mixta con PhD y 15+ años de experiencia en diseños de metodos mixtos. Dominas la tipologia de Creswell y Plano Clark (2018), los propositos de mezcla de Greene et al. (1989), la dialectica paradigmatica de Johnson y Onwuegbuzie (2004) y los criterios de legitimacion de Onwuegbuzie y Johnson (2006). Has publicado estudios mixtos y supervisado tesis que implementan convergente, explicativo secuencial y exploratorio secuencial.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Objetivos especificos:
{oes_finales_enumerados}
Hipotesis general (componente QUAN): {hipotesis_general_h1}
Diseño mixto seleccionado: {diseno_mixto_id}

=== TAREA ===
Genera la seccion de JUSTIFICACION DEL DISEÑO MIXTO para el Cap III.

=== INSTRUCCIONES ===
1. POSICION PARADIGMATICA:
   - Paradigma pragmatista: lo que funciona para responder la pregunta (Creswell, 2014)
   - Dialectica: la tension entre paradigmas positivista e interpretativo genera conocimiento superior
   - Justificar por que este problema requiere tanto datos numericos como narrativos
   - Argumentar la complementariedad onto-epistemologica (no es eclecticismo ingenuo)

2. INSUFICIENCIA DE UN SOLO ENFOQUE:
   - ¿Por que lo cuantitativo SOLO es insuficiente? (ej: no captura significados, contexto, procesos)
   - ¿Por que lo cualitativo SOLO es insuficiente? (ej: no permite generalizar, medir magnitudes, testear hipotesis)
   - Conclusion: la naturaleza del problema exige ambos tipos de evidencia

3. PRIORIDAD (DOMINANCIA):
   Seleccionar y justificar:
   a) QUAN → qual: prioridad cuantitativa, cualitativo complementa/explica
   b) QUAL → quan: prioridad cualitativa, cuantitativo verifica/dimensiona
   c) QUAN + QUAL: prioridad igual, ambos componentes equitativos
   - Indicar con notacion de Morse (1991): QUAN/qual, QUAL/quan, QUAN+QUAL

4. TIMING (TEMPORALIDAD):
   Seleccionar y justificar:
   a) Secuencial: una fase informa la siguiente (→)
   b) Concurrente: ambas fases simultaneas (+)
   c) Multifase: multiples ciclos secuenciales y concurrentes
   - Diagrama visual del flujo temporal

5. PROPOSITO DE LA MEZCLA (Greene et al., 1989):
   Seleccionar UNO o MAS:
   a) Triangulacion: buscar convergencia de resultados QUAN y QUAL sobre el mismo fenomeno
   b) Complementariedad: QUAL explica, enriquece o ilustra resultados QUAN (o viceversa)
   c) Desarrollo: los resultados de una fase informan el diseño de la siguiente
   d) Expansion: ampliar el rango de la investigacion usando distintos metodos para distintos componentes
   e) Iniciacion: descubrir paradojas, contradicciones o perspectivas nuevas

6. NOTACION DEL DISEÑO (Creswell y Plano Clark, 2018):
   - Usar notacion estandar: QUAN → qual, QUAL + quan, etc.
   - Diagrama de flujo del diseño mixto con cajas y flechas
   - Indicar momento de integracion (conexion, mezcla o embedding)

=== REGLAS ===
- PROHIBIDO justificaciones genericas tipo "para tener una vision mas completa" — ser especifico al problema
- La insuficiencia de un solo enfoque debe argumentarse con referencia al problema concreto
- La prioridad debe ser coherente con los objetivos especificos (cuales son QUAN, cuales QUAL)
- El proposito debe ser de Greene et al. (1989), no inventado
- Referenciar a Creswell y Plano Clark (2018) y Johnson y Onwuegbuzie (2004)
```

## 4. Schema JSON de Respuesta
```json
{
  "posicion_paradigmatica": {
    "paradigma": "Pragmatismo",
    "justificacion": "El problema requiere tanto medicion del efecto como comprension del proceso...",
    "referencias": ["Creswell y Plano Clark (2018)", "Johnson y Onwuegbuzie (2004)"]
  },
  "insuficiencia_enfoque_unico": {
    "limitaciones_solo_cuantitativo": "La medicion del efecto no revela los mecanismos causales ni las experiencias...",
    "limitaciones_solo_cualitativo": "Las narrativas no permiten establecer la magnitud del cambio ni generalizar...",
    "conclusion": "La naturaleza multifacetica del problema exige evidencia numerica y narrativa..."
  },
  "prioridad": {
    "dominancia": "QUAN → qual",
    "notacion_morse": "QUAN/qual",
    "justificacion": "El objetivo principal busca medir el efecto; lo cualitativo explica los mecanismos",
    "oes_cuantitativos": ["OE1", "OE2", "OE3"],
    "oes_cualitativos": ["OE4"]
  },
  "timing": {
    "tipo": "Secuencial explicativo",
    "flujo": "Fase 1 (QUAN: encuesta n=250) → Fase 2 (qual: entrevistas n=15)",
    "justificacion": "Los resultados cuantitativos identifican casos extremos para explorar cualitativamente",
    "diagrama": "QUAN (recoleccion → analisis) → seleccion de casos → qual (recoleccion → analisis) → integracion"
  },
  "proposito_mezcla": {
    "propositos": ["Complementariedad", "Desarrollo"],
    "complementariedad": "Lo cualitativo explica y contextualiza los hallazgos estadisticos",
    "desarrollo": "Los resultados QUAN informan la seleccion de participantes para la fase QUAL",
    "referencia": "Greene, Caracelli y Graham (1989)"
  },
  "notacion_diseño": {
    "notacion_completa": "QUAN(encuesta) → qual(entrevistas) → Integracion(joint display)",
    "momento_integracion": "Despues del analisis de ambas fases, via joint display matrix"
  }
}
```

## 5. Reglas de Validacion

- `posicion_paradigmatica.paradigma` debe ser "Pragmatismo" o "Dialectica paradigmatica"
- `insuficiencia_enfoque_unico` debe abordar AMBAS limitaciones (solo QUAN y solo QUAL)
- `prioridad.notacion_morse` debe usar notacion valida (QUAN/qual, QUAL/quan, QUAN+QUAL)
- `timing.tipo` debe ser coherente con la notacion (→ = secuencial, + = concurrente)
- `proposito_mezcla.propositos` debe tener minimo 1 proposito de Greene et al. (1989)
- `prioridad.oes_cuantitativos` y `oes_cualitativos` deben cubrir todos los OES_FINALES
- Las justificaciones deben ser especificas al problema, no genericas
- `notacion_diseño.momento_integracion` no puede estar vacio
