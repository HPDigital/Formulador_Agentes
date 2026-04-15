---
name: mod-control-sin-aleatorizacion
description: >
  Define estrategia de control y matching para diseños cuasi-experimentales sin aleatorizacion en Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q09, Q14, M05, M09]
requiere_modulos: [mod-diseno-muestral]
opcional_con: [mod-amenazas-validez]

requires:
  - Keys.INV_MUESTRA
  - Keys.INV_HIPOTESIS_GENERAL

provides:
  - Keys.INV_GRUPO_CONTROL

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Control Sin Aleatorizacion

## 1. Proposito

Este modulo genera la seccion de estrategia de control para diseños cuasi-experimentales del Capitulo III. En ausencia de asignacion aleatoria, la equivalencia inicial entre grupos experimental y control no esta garantizada, lo que obliga a implementar tecnicas compensatorias: propensity score matching (PSM), emparejamiento por covariables, verificacion de equivalencia pre-test y control estadistico de confusores mediante ANCOVA. Este modulo es indispensable para los diseños Q09, Q14 y sus equivalentes mixtos, donde la credibilidad de la inferencia causal depende directamente de la calidad del control.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral con tamaño y estrategia |
| `Keys.INV_HIPOTESIS_GENERAL` (`datos.inv.hipotesis_general`) | `dict` | Hipotesis general con variables involucradas |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_GRUPO_CONTROL` (`datos.inv.grupo_control`) | `dict` | Estrategia de conformacion del grupo control, matching y verificacion de equivalencia |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en diseños cuasi-experimentales. Eres experto en propensity score matching, emparejamiento por covariables, diseños de regresion discontinua y tecnicas de control estadistico para estudios sin aleatorizacion. Generas secciones de Cap III Metodologia que demuestran rigor en la construccion de contrafactuales creibles.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Muestra: {inv_muestra_resumen}
Hipotesis general: {hipotesis_general_h1}
Variables: VDP = {vdp}, VIs = {vis_resumen}
Tamaño muestra total: {n_total}

=== TAREA ===
Genera la seccion de ESTRATEGIA DE CONTROL SIN ALEATORIZACION para el Cap III.

=== INSTRUCCIONES ===
1. JUSTIFICACION DE NO ALEATORIZACION:
   - Explicar por que no es factible/etico aleatorizar en este estudio
   - Describir las implicaciones metodologicas de la ausencia de aleatorizacion
   - Referenciar a Shadish, Cook y Campbell (2002) sobre diseños cuasi-experimentales

2. CONFORMACION DEL GRUPO CONTROL:
   - Definir como se seleccionara el grupo control (matching natural, lista de espera, grupo de comparacion)
   - Especificar el ratio experimental:control (1:1, 1:2, etc.)
   - Describir los criterios de elegibilidad para el grupo control

3. ESTRATEGIA DE MATCHING:
   - Opcion A — Propensity Score Matching (PSM):
     * Variables para el modelo de propensity (logit/probit)
     * Metodo de matching: nearest neighbor, caliper, kernel
     * Ancho del caliper si aplica (tipicamente 0.2 DE del logit del PS)
     * Verificacion de balance post-matching (pruebas t, estandarized mean difference <0.1)
   - Opcion B — Emparejamiento por covariables:
     * Variables de emparejamiento: edad, sexo, nivel socioeconomico, linea base VDP
     * Tolerancia por variable
     * Procedimiento paso a paso

4. VERIFICACION DE EQUIVALENCIA PRE-TEST:
   - Pruebas estadisticas para verificar equivalencia inicial (t de Student, chi-cuadrado, U de Mann-Whitney)
   - Variables a comparar entre grupos
   - Criterio de equivalencia aceptable (p > 0.05 o d < 0.2)
   - Plan de contingencia si los grupos no son equivalentes

5. CONTROL ESTADISTICO DE CONFUSORES:
   - Covariables a incluir en ANCOVA/regresion
   - Verificacion de supuestos (homogeneidad de pendientes de regresion)
   - Analisis de sensibilidad a confusores no observados (Rosenbaum bounds)

=== REGLAS ===
- PROHIBIDO asumir equivalencia sin verificacion empirica
- El matching debe ser sobre variables prognosticas de la VDP, no variables arbitrarias
- Si se usa PSM, debe verificarse el soporte comun (common support)
- El plan de contingencia ante no-equivalencia es OBLIGATORIO
- Referenciar Rosenbaum (2002) para analisis de sensibilidad
```

## 4. Schema JSON de Respuesta
```json
{
  "justificacion_no_aleatorizacion": "Texto de 100+ palabras",
  "conformacion_grupo_control": {
    "tipo": "matching_natural|lista_espera|comparacion_no_tratada",
    "ratio": "1:1",
    "n_experimental": 125,
    "n_control": 125,
    "criterios_elegibilidad": ["criterio1", "criterio2", "criterio3"]
  },
  "estrategia_matching": {
    "metodo": "PSM|emparejamiento_covariables|exacto",
    "variables_matching": ["edad", "sexo", "linea_base_vdp", "nivel_socioeconomico"],
    "procedimiento": ["Paso 1: Estimar propensity score via regresion logistica", "Paso 2: ..."],
    "caliper": "0.2 DE del logit del PS",
    "verificacion_balance": {
      "pruebas": ["t de Student", "SMD < 0.1"],
      "criterio_aceptable": "Standardized mean difference < 0.10 en todas las covariables"
    }
  },
  "verificacion_equivalencia_pretest": {
    "variables_comparar": ["linea_base_vdp", "edad", "sexo", "escolaridad"],
    "pruebas_estadisticas": ["t de Student para continuas", "chi-cuadrado para categoricas"],
    "criterio_equivalencia": "p > 0.05 o d de Cohen < 0.2",
    "plan_contingencia": "Si no equivalentes: incluir como covariable en ANCOVA"
  },
  "control_estadistico": {
    "covariables_ancova": ["linea_base_vdp", "edad", "nivel_socioeconomico"],
    "supuestos_verificar": ["Homogeneidad de pendientes de regresion", "Normalidad de residuos"],
    "analisis_sensibilidad": "Rosenbaum bounds para evaluar robustez ante confusores no observados"
  }
}
```

## 5. Reglas de Validacion

- `conformacion_grupo_control.n_experimental` + `n_control` debe ser coherente con INV_MUESTRA.n_final
- `estrategia_matching.variables_matching` debe incluir al menos la linea base de la VDP
- `verificacion_equivalencia_pretest.variables_comparar` debe tener minimo 3 variables
- `verificacion_equivalencia_pretest.plan_contingencia` no puede estar vacio
- `control_estadistico.covariables_ancova` debe ser subconjunto de las variables de matching
- El metodo de matching debe ser coherente con el tamaño muestral (PSM requiere n > 50 por grupo)
- Si se usa PSM, `estrategia_matching.caliper` es obligatorio
