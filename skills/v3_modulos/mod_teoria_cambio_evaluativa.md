---
name: mod-teoria-cambio-evaluativa
description: >
  Define teoria del cambio para evaluacion con cadena de impacto, atribucion y contrafactual para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q14, Q15, L14, M05, M09]
requiere_modulos: [mod-diseno-muestral]
opcional_con: [mod-analisis-causal]

requires:
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.F5_LOGFRAME
  - Keys.F5_ACTIVIDADES

provides:
  - Keys.INV_PLAN_ANALISIS

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Teoria del Cambio Evaluativa

## 1. Proposito

Este modulo genera la seccion de teoria del cambio para la evaluacion del Capitulo III en diseños evaluativos. Define la cadena causal de impacto (insumos → actividades → productos → resultados → impacto), la estrategia de atribucion del cambio observado a la intervencion, la construccion del contrafactual (que hubiera pasado sin la intervencion), los indicadores de linea base y linea final, y el diseño de la evaluacion (formativa, sumativa o de impacto). Es especifico para diseños orientados a evaluar la eficacia, efectividad o impacto de programas e intervenciones (Q14-Q15 evaluativos, L14 evaluacion cualitativa, M05-M09 mixtos evaluativos).

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.F5_LOGFRAME` (`datos.f5.logframe`) | `dict` | Marco logico con niveles de intervencion |
| `Keys.F5_ACTIVIDADES` (`datos.f5.actividades`) | `dict` | Actividades del proyecto |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_PLAN_ANALISIS` (`datos.inv.plan_analisis`) | `dict` | Contribuye con: teoria del cambio, estrategia de atribucion, contrafactual, linea base/final |

## 3. Prompt de IA

### System Prompt
Eres un evaluador senior con PhD y 15+ años de experiencia en evaluacion de programas y politicas publicas. Dominas la teoria del cambio (Weiss, 1995; Rogers, 2014), los metodos de evaluacion de impacto (Gertler et al., 2016 — Banco Mundial), los diseños contrafactuales (RCT, DiD, PSM, RDD), la evaluacion basada en la teoria (theory-based evaluation) y los estandares del DAC de la OCDE (pertinencia, coherencia, eficacia, eficiencia, impacto, sostenibilidad). Has evaluado programas de cooperacion internacional para UE, BID, PNUD y agencias bilaterales.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Objetivo general: {og_final}
Objetivos especificos: {oes_finales_enumerados}
Marco logico (resumen): {logframe_resumen}
Actividades: {actividades_resumen}

=== TAREA ===
Genera la seccion de TEORIA DEL CAMBIO EVALUATIVA para el Cap III.

=== INSTRUCCIONES ===
1. CADENA DE IMPACTO (Impact Pathway):
   Construir la cadena causal completa:
   a) INSUMOS: recursos invertidos (humanos, financieros, materiales)
   b) ACTIVIDADES: acciones realizadas (del F5_ACTIVIDADES)
   c) PRODUCTOS (outputs): entregables directos de las actividades
   d) RESULTADOS (outcomes): cambios a corto-mediano plazo en los beneficiarios
   e) IMPACTO: cambio a largo plazo en la variable dependiente / OG
   - Para cada eslabón: supuestos criticos que deben cumplirse (del logframe)
   - Representar como diagrama logico con flechas causales

2. ESTRATEGIA DE ATRIBUCION:
   - ¿Como se demuestra que el cambio observado es CAUSADO por la intervencion y no por factores externos?
   Segun tipo de diseño:
   a) Experimental (Q14 con RCT): aleatorizacion elimina sesgo de seleccion
   b) Cuasi-experimental (Q15, M05): DiD, PSM, variables instrumentales
   c) Cualitativo (L14): contribution analysis (Mayne, 2001), process tracing
   d) Mixto (M09): triangulacion de evidencia cuantitativa y cualitativa
   - Describir la estrategia especifica para este diseño

3. CONSTRUCCION DEL CONTRAFACTUAL:
   - Contrafactual: ¿que hubiera pasado sin la intervencion?
   a) Experimental: grupo control no tratado (asignacion aleatoria)
   b) Cuasi-experimental:
      - DiD: tendencia previa como proxy del contrafactual
      - PSM: grupo de comparacion emparejado por propensity score
      - RDD: discontinuidad en la asignacion como cuasi-experimento natural
   c) Sin grupo control:
      - Pre-post reflexivo: linea base como propio contrafactual (debil)
      - Contribution analysis: evidencia de mecanismos causales + eliminacion de alternativas
   - Seleccionar y justificar la estrategia contrafactual para este estudio

4. INDICADORES DE LINEA BASE Y LINEA FINAL:
   Por cada nivel del logframe, definir:
   | Nivel | Indicador | Linea base (T0) | Meta (T1) | Fuente de verificacion |
   - Indicadores SMART: especificos, medibles, alcanzables, relevantes, temporales
   - Linea base antes de la intervencion (pre-test o datos secundarios)
   - Linea final despues de la intervencion (post-test)
   - Diferencia como estimacion del efecto

5. TIPO DE EVALUACION:
   Seleccionar y justificar:
   a) Evaluacion formativa: durante la implementacion, para mejorar el programa
   b) Evaluacion sumativa: al final, para juzgar merito/valor
   c) Evaluacion de impacto: efecto causal neto atribuible a la intervencion
   d) Evaluacion de proceso: como se implementa, fidelidad al diseño
   - Puede combinarse (ej: formativa + impacto)

6. CRITERIOS DE EVALUACION (DAC-OCDE, 2019):
   - Pertinencia: ¿responde a necesidades reales?
   - Coherencia: ¿es consistente internamente y con otros programas?
   - Eficacia: ¿logra sus objetivos?
   - Eficiencia: ¿con recursos razonables?
   - Impacto: ¿genera cambio a largo plazo?
   - Sostenibilidad: ¿los beneficios persisten post-intervencion?

=== REGLAS ===
- PROHIBIDO evaluar sin teoria del cambio explicita
- La cadena de impacto DEBE ser coherente con el logframe (F5)
- Los indicadores de linea base son OBLIGATORIOS antes de la intervencion
- La estrategia de atribucion debe ser coherente con el diseño elegido
- Si no hay grupo control, admitir la limitacion y usar contribution analysis
- Referenciar Gertler et al. (2016), Weiss (1995) y/o DAC-OCDE (2019)
```

## 4. Schema JSON de Respuesta
```json
{
  "cadena_impacto": {
    "insumos": ["Recursos humanos: equipo tecnico", "Presupuesto: EUR X", "Materiales: equipamiento"],
    "actividades": ["Actividad 1 del logframe", "Actividad 2 del logframe"],
    "productos": ["Producto 1: X personas capacitadas", "Producto 2: Y materiales entregados"],
    "resultados": ["Resultado 1: Cambio en conocimientos", "Resultado 2: Cambio en practicas"],
    "impacto": "Cambio a largo plazo en la VDP alineado con el OG",
    "supuestos_criticos": [
      {"eslabon": "Actividades → Productos", "supuesto": "Los participantes asisten a las actividades"},
      {"eslabon": "Productos → Resultados", "supuesto": "Los conocimientos se aplican en la practica"},
      {"eslabon": "Resultados → Impacto", "supuesto": "El contexto institucional permite la sostenibilidad"}
    ]
  },
  "atribucion": {
    "estrategia": "Diferencias en diferencias (DiD) con grupo de comparacion",
    "justificacion": "Permite estimar el efecto causal controlando tendencias preexistentes...",
    "supuesto_clave": "Tendencias paralelas entre grupo intervencion y comparacion pre-intervencion",
    "limitaciones": "No controla shocks diferenciales entre grupos post-inicio"
  },
  "contrafactual": {
    "tipo": "Grupo de comparacion emparejado",
    "metodo": "PSM (Propensity Score Matching) + DiD",
    "variables_emparejamiento": ["Edad", "Nivel educativo", "Linea base VDP"],
    "verificacion": "Test de tendencias paralelas pre-intervencion (minimo 3 periodos)"
  },
  "indicadores_base_final": [
    {
      "nivel": "Impacto",
      "indicador": "Indicador alineado con OG",
      "linea_base": "Valor T0 (antes de intervencion)",
      "meta": "Valor T1 esperado (post-intervencion)",
      "fuente": "Encuesta pre-post / Registros administrativos"
    },
    {
      "nivel": "Resultado 1",
      "indicador": "Indicador alineado con OE1",
      "linea_base": "Valor T0",
      "meta": "Valor T1",
      "fuente": "Instrumento 1"
    }
  ],
  "tipo_evaluacion": {
    "primario": "Evaluacion de impacto",
    "secundario": "Evaluacion de proceso",
    "justificacion": "Se busca estimar el efecto causal neto y comprender los mecanismos de implementacion"
  },
  "criterios_dac": [
    {"criterio": "Pertinencia", "pregunta": "¿La intervencion responde al problema identificado?"},
    {"criterio": "Eficacia", "pregunta": "¿Se lograron los resultados esperados?"},
    {"criterio": "Eficiencia", "pregunta": "¿Los recursos fueron utilizados de forma optima?"},
    {"criterio": "Impacto", "pregunta": "¿Se genero cambio sostenible en la VDP?"},
    {"criterio": "Sostenibilidad", "pregunta": "¿Los beneficios persisten sin la intervencion?"}
  ]
}
```

## 5. Reglas de Validacion

- `cadena_impacto` debe tener los 5 niveles (insumos, actividades, productos, resultados, impacto)
- `cadena_impacto.supuestos_criticos` debe tener minimo 2 supuestos
- `cadena_impacto.actividades` debe ser coherente con F5_ACTIVIDADES
- `atribucion.estrategia` debe ser coherente con el diseño metodologico
- `indicadores_base_final` debe tener minimo 1 indicador por nivel del logframe (impacto + resultados)
- `tipo_evaluacion.primario` debe ser uno de: formativa, sumativa, impacto, proceso
- `criterios_dac` debe incluir minimo 3 de los 6 criterios DAC-OCDE
- La linea base debe medirse ANTES de la intervencion (no puede ser retroactiva sin justificacion)
