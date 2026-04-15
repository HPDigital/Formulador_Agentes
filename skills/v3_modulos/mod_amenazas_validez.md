---
name: mod-amenazas-validez
description: >
  Identifica amenazas a la validez interna y externa con estrategias de mitigacion para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q08, Q09, Q10, Q11, Q14, Q15, M05, M06, M09]
requiere_modulos: [mod-diseno-muestral]
opcional_con: [mod-pretest-postest]

requires:
  - Keys.INV_MUESTRA
  - Keys.OES_FINALES

provides:
  - Keys.INV_AMENAZAS_VALIDEZ

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Amenazas a la Validez

## 1. Proposito

Este modulo genera la seccion de amenazas a la validez interna y externa del Capitulo III para diseños experimentales, cuasi-experimentales y evaluativos. Cubre la taxonomia de Campbell y Stanley (1963) con las ocho amenazas clasicas a la validez interna (historia, maduracion, testing, instrumentacion, regresion estadistica, seleccion, mortalidad, interaccion seleccion-maduracion) y las amenazas a la validez externa (efecto Hawthorne, interaccion testing-tratamiento, generalizabilidad). Es critico para diseños con manipulacion donde la inferencia causal depende del control sistematico de variables extrañas.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral con grupos y tamaños |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos para mapear amenazas relevantes |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_AMENAZAS_VALIDEZ` (`datos.inv.amenazas_validez`) | `dict` | Matriz de amenazas con nivel de riesgo y mitigacion |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en diseños experimentales y cuasi-experimentales. Eres experto en la taxonomia de amenazas a la validez de Campbell y Stanley (1963), Shadish, Cook y Campbell (2002) y en estrategias de control de variables extrañas. Generas secciones de Cap III Metodologia con analisis riguroso de cada amenaza aplicable al diseño especifico.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Diseño muestral: {inv_muestra_resumen}
Objetivos especificos:
{oes_finales_enumerados}
Tipo de diseño: {diseno_tipo}
Tiene grupo control: {tiene_grupo_control}
Tiene asignacion aleatoria: {tiene_aleatorizacion}

=== TAREA ===
Genera la seccion completa de AMENAZAS A LA VALIDEZ para el Cap III Metodologia.

=== INSTRUCCIONES ===
1. VALIDEZ INTERNA — analizar CADA una de las 8 amenazas clasicas:
   a) HISTORIA: Eventos externos que ocurren durante el estudio y afectan la VDP
      - Nivel de riesgo para este diseño: alto/medio/bajo
      - Estrategia de mitigacion especifica
   b) MADURACION: Cambios biologicos/psicologicos naturales en participantes
      - Nivel de riesgo y mitigacion
   c) TESTING (efecto de practica): El pre-test sensibiliza al post-test
      - Nivel de riesgo y mitigacion (diseño Solomon si aplica)
   d) INSTRUMENTACION: Cambios en los instrumentos o evaluadores entre mediciones
      - Nivel de riesgo y mitigacion (calibracion, entrenamiento)
   e) REGRESION ESTADISTICA: Puntuaciones extremas tienden a la media
      - Nivel de riesgo y mitigacion (seleccion por criterio, no por extremo)
   f) SELECCION DIFERENCIAL: Grupos no equivalentes al inicio
      - Nivel de riesgo y mitigacion (matching, ANCOVA, propensity score)
   g) MORTALIDAD EXPERIMENTAL: Abandono diferencial entre grupos
      - Nivel de riesgo y mitigacion (analisis intention-to-treat, sobremuestra)
   h) INTERACCION SELECCION-MADURACION: Grupos maduran a ritmos distintos
      - Nivel de riesgo y mitigacion

2. VALIDEZ EXTERNA — analizar:
   a) Generalizabilidad a otras poblaciones
   b) Generalizabilidad a otros contextos/settings
   c) Efecto Hawthorne (reactividad por observacion)
   d) Interaccion testing-tratamiento

3. VALIDEZ DE CONSTRUCTO:
   a) Mono-operacionalizacion (una sola medida por constructo)
   b) Sesgo del experimentador
   c) Difusion del tratamiento entre grupos

4. TABLA RESUMEN:
   - Amenaza | Tipo (interna/externa/constructo) | Riesgo (alto/medio/bajo) | Estrategia de mitigacion | Aplicabilidad al diseño

=== REGLAS ===
- PROHIBIDO listar amenazas genericas sin contextualizar al diseño especifico
- Cada amenaza debe evaluarse en funcion del diseño concreto (experimental vs cuasi)
- Si hay grupo control con aleatorizacion, muchas amenazas internas son de riesgo bajo — indicar por que
- Si NO hay aleatorizacion (cuasi-experimental), seleccion diferencial es SIEMPRE riesgo alto
- Las mitigaciones deben ser acciones concretas y factibles, no recomendaciones vagas
```

## 4. Schema JSON de Respuesta
```json
{
  "validez_interna": [
    {
      "amenaza": "Historia",
      "descripcion": "Eventos externos concurrentes al tratamiento...",
      "riesgo": "alto|medio|bajo",
      "justificacion_riesgo": "El diseño cuasi-experimental sin grupo control...",
      "mitigacion": ["Registro sistematico de eventos externos", "Grupo control paralelo"],
      "aplica_al_diseno": true
    }
  ],
  "validez_externa": [
    {
      "amenaza": "Generalizabilidad poblacional",
      "descripcion": "...",
      "riesgo": "medio",
      "mitigacion": ["Muestreo probabilistico", "Descripcion densa del contexto"]
    }
  ],
  "validez_constructo": [
    {
      "amenaza": "Mono-operacionalizacion",
      "descripcion": "...",
      "riesgo": "bajo",
      "mitigacion": ["Multiples indicadores por variable"]
    }
  ],
  "tabla_resumen": "Texto narrativo de 150+ palabras con analisis integrador",
  "nivel_riesgo_global": "medio",
  "recomendacion_diseño": "Texto de 80+ palabras con recomendacion general"
}
```

## 5. Reglas de Validacion

- `validez_interna` debe contener exactamente 8 amenazas (las clasicas de Campbell y Stanley)
- `validez_externa` debe contener minimo 3 amenazas
- `validez_constructo` debe contener minimo 2 amenazas
- Cada amenaza debe tener `riesgo` con valor "alto", "medio" o "bajo"
- Cada amenaza debe tener al menos 1 estrategia de mitigacion
- Si el diseño es cuasi-experimental, la amenaza "Seleccion diferencial" debe tener riesgo "alto"
- `nivel_riesgo_global` debe ser coherente con la distribucion de riesgos individuales
- Todas las mitigaciones deben ser acciones concretas, no frases genericas
