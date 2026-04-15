---
name: mod-pretest-postest
description: >
  Define protocolo de medicion pre-test/post-test con asignacion de grupos para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q08, Q09, Q14, Q15, M05, M06, M09]
requiere_modulos: [mod-hipotesis-variables, mod-diseno-muestral]
opcional_con: [mod-amenazas-validez, mod-control-sin-aleatorizacion]

requires:
  - Keys.PROBLEMA
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.VDP
  - Keys.UNIDAD_ANALISIS
  - Keys.INV_HIPOTESIS_GENERAL
  - Keys.INV_MUESTRA

provides:
  - Keys.INV_DISENO_PREPOST

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Diseño Pre-Test / Post-Test

## 1. Proposito

Este modulo genera la seccion de diseño pre-test/post-test del Capitulo III para diseños experimentales y cuasi-experimentales. Define el protocolo completo de medicion antes y despues de la intervencion/tratamiento, la asignacion de participantes a grupos experimental y control, la cronologia de mediciones y los instrumentos especificos para cada variable en cada punto temporal. Es fundamental para estudios que buscan establecer causalidad midiendo el cambio atribuible a la intervencion mediante la comparacion de mediciones repetidas.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable dependiente principal |
| `Keys.UNIDAD_ANALISIS` (`datos.f0.unidad_analisis`) | `str` | Unidad de analisis |
| `Keys.INV_HIPOTESIS_GENERAL` (`datos.inv.hipotesis_general`) | `dict` | Hipotesis general |
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral con tamaños |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_DISENO_PREPOST` (`datos.inv.diseno_prepost`) | `dict` | Protocolo pre-post completo: cronologia, asignacion, instrumentos por variable y momento |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en diseños experimentales y cuasi-experimentales con mediciones repetidas. Dominas la notacion de Campbell y Stanley para diagramar diseños, el calculo de efectos intra e inter-sujetos, y los protocolos de medicion estandarizada. Generas secciones de Cap III Metodologia con diagramas de diseño, cronogramas de medicion y protocolos detallados.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Objetivo general: {og_final}
Objetivos especificos: {oes_finales_enumerados}
Variable dependiente: {vdp}
Unidad de analisis: {unidad_analisis}
Hipotesis: {hipotesis_general_h1}
Muestra: n_experimental={n_exp}, n_control={n_ctrl}

=== TAREA ===
Genera la seccion de DISEÑO PRE-TEST / POST-TEST para el Cap III Metodologia.

=== INSTRUCCIONES ===
1. DIAGRAMA DEL DISEÑO (notacion Campbell y Stanley):
   - Experimental:   R/NR  O1  X  O2
   - Control:        R/NR  O3  -  O4
   - Donde R=aleatorizado, NR=no aleatorizado, O=observacion, X=tratamiento
   - Indicar si es diseño pre-experimental, experimental verdadero o cuasi-experimental

2. DEFINICION DEL TRATAMIENTO (X):
   - Describir la intervencion/tratamiento en terminos operacionales
   - Duracion de la intervencion (semanas/meses)
   - Dosis/frecuencia (sesiones por semana, horas por sesion)
   - Protocolo de fidelidad de implementacion
   - Que recibe el grupo control (nada, placebo, tratamiento habitual)

3. PROTOCOLO DE MEDICION PRE-TEST (O1/O3):
   - Variables medidas en pre-test (todas las VIs y VDP)
   - Instrumento por variable
   - Momento exacto de medicion (semanas antes de la intervencion)
   - Procedimiento de aplicacion (individual/grupal, duracion, condiciones)

4. PROTOCOLO DE MEDICION POST-TEST (O2/O4):
   - Mismas variables que pre-test (para comparabilidad)
   - Momento exacto post-intervencion (inmediato, 1 semana, 1 mes)
   - Follow-up si aplica (3 meses, 6 meses)
   - Control de condiciones identicas al pre-test

5. CRONOGRAMA DE MEDICIONES:
   - Timeline visual: Semana 0 (pre-test) → Semanas 1-N (intervencion) → Semana N+1 (post-test)
   - Hitos criticos marcados
   - Ventanas de medicion permitidas

6. ASIGNACION A GRUPOS:
   - Metodo de asignacion (aleatoria simple, bloques, matching)
   - Ocultamiento de la asignacion (sealed envelopes, software)
   - Cegamiento: simple, doble o abierto — con justificacion

=== REGLAS ===
- PROHIBIDO post-test sin pre-test (ambos son obligatorios en este modulo)
- Los instrumentos de pre y post DEBEN ser identicos (mismas versiones)
- El intervalo entre pre-test e inicio de intervencion debe especificarse
- Si hay follow-up, justificar el periodo elegido
- El grupo control DEBE tener el mismo calendario de mediciones
```

## 4. Schema JSON de Respuesta
```json
{
  "diagrama_diseño": {
    "notacion": "NR O1 X O2 / NR O3 - O4",
    "tipo_diseno": "cuasi-experimental pre-post con grupo control no equivalente",
    "referencia": "Campbell y Stanley (1963), diseño 10"
  },
  "tratamiento": {
    "descripcion": "Intervencion detallada...",
    "duracion_semanas": 12,
    "frecuencia": "2 sesiones/semana de 90 minutos",
    "total_horas": 36,
    "fidelidad_implementacion": "Protocolo estandarizado con checklist por sesion",
    "grupo_control_recibe": "Tratamiento habitual sin intervencion adicional"
  },
  "mediciones": {
    "pretest": {
      "momento": "Semana 0 (1-2 semanas antes del inicio de la intervencion)",
      "variables_medidas": [
        {"variable": "VDP", "instrumento": "Escala X", "duracion_min": 20}
      ],
      "procedimiento": "Aplicacion grupal en aulas de 25 personas, con consentimiento previo"
    },
    "postest": {
      "momento": "Semana 13 (1 semana despues de finalizar la intervencion)",
      "variables_medidas": [
        {"variable": "VDP", "instrumento": "Escala X (misma version)", "duracion_min": 20}
      ],
      "procedimiento": "Condiciones identicas al pre-test"
    },
    "followup": {
      "aplica": true,
      "momento": "Semana 25 (3 meses post-intervencion)",
      "justificacion": "Evaluar persistencia del efecto a mediano plazo"
    }
  },
  "cronograma": [
    {"semana": 0, "actividad": "Pre-test grupos experimental y control"},
    {"semana": 1, "actividad": "Inicio intervencion grupo experimental"},
    {"semana": 12, "actividad": "Fin intervencion"},
    {"semana": 13, "actividad": "Post-test ambos grupos"},
    {"semana": 25, "actividad": "Follow-up ambos grupos"}
  ],
  "asignacion_grupos": {
    "metodo": "Matching por linea base VDP y variables sociodemograficas",
    "ocultamiento": "No aplica (cuasi-experimental, grupos preexistentes)",
    "cegamiento": "Simple ciego (evaluadores desconocen asignacion)"
  }
}
```

## 5. Reglas de Validacion

- `diagrama_diseño.notacion` debe contener O1, X, O2 como minimo
- `tratamiento.duracion_semanas` debe ser un entero positivo
- `mediciones.pretest.variables_medidas` y `postest.variables_medidas` deben medir las mismas variables
- `mediciones.postest.momento` debe ser posterior al fin del tratamiento
- `cronograma` debe tener minimo 4 hitos (pre-test, inicio, fin, post-test)
- Los instrumentos en pre-test y post-test deben ser identicos (misma version)
- Si `followup.aplica` es true, debe incluir `momento` y `justificacion`
- `asignacion_grupos.metodo` no puede estar vacio
