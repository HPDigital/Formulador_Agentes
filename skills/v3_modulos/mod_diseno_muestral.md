---
name: mod-diseno-muestral
description: >
  Calcula tamaño de muestra y define estrategia de muestreo para Cap III Metodologia.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q01, Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: [mod-hipotesis-variables]
opcional_con: [mod-control-sin-aleatorizacion]

requires:
  - Keys.PROBLEMA
  - Keys.QUIEN_QUE
  - Keys.UNIDAD_ANALISIS
  - Keys.INV_HIPOTESIS_GENERAL

provides:
  - Keys.INV_MUESTRA

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Diseño Muestral

## 1. Proposito

Este modulo genera la seccion de diseño muestral del Capitulo III, cubriendo la definicion de la poblacion objetivo, el calculo del tamaño de muestra mediante analisis de potencia estadistica (para cuantitativos) o criterios de saturacion teorica (para la fase cualitativa de mixtos), la seleccion de la estrategia de muestreo y la especificacion de criterios de inclusion y exclusion. Es un componente critico porque determina la validez externa del estudio y la generalizabilidad de los hallazgos.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central de investigacion |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo y fenomeno estudiado |
| `Keys.UNIDAD_ANALISIS` (`datos.f0.unidad_analisis`) | `str` | Unidad de analisis del estudio |
| `Keys.INV_HIPOTESIS_GENERAL` (`datos.inv.hipotesis_general`) | `dict` | Hipotesis general con variables asociadas |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral completo: poblacion, tamaño, muestreo, criterios |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en muestreo estadistico y diseños de investigacion. Dominas el calculo de tamaños de muestra por analisis de potencia (G*Power), muestreo probabilistico (aleatorio simple, estratificado, por conglomerados) y no probabilistico (conveniencia, bola de nieve, intencional). Generas secciones de Cap III Metodologia con formulas, justificaciones y parametros explicitos.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Poblacion objetivo: {quien_que}
Unidad de analisis: {unidad_analisis}
Hipotesis general: {hipotesis_general_h1}
Variables involucradas: {variables_resumen}

=== TAREA ===
Genera la seccion completa de DISEÑO MUESTRAL para el Cap III Metodologia.

=== INSTRUCCIONES ===
1. POBLACION:
   - Definir poblacion finita o infinita con justificacion
   - Describir el marco muestral (registro, lista, censo disponible)
   - Estimar N (tamaño de la poblacion) con fuente de datos

2. TAMAÑO DE MUESTRA (cuantitativo):
   - Aplicar formula de tamaño de muestra apropiada:
     * Para poblacion finita: n = (Z² × p × q × N) / (e² × (N-1) + Z² × p × q)
     * Para poblacion infinita: n = (Z² × p × q) / e²
     * Para comparacion de medias: analisis de potencia con d de Cohen
   - Parametros explicitos: nivel de confianza (95%), error muestral (5%), p=0.5, potencia (0.80)
   - Mostrar el calculo paso a paso
   - Añadir 10-15% de sobremuestra por mortalidad experimental

3. ESTRATEGIA DE MUESTREO:
   - Tipo: probabilistico (aleatorio simple, estratificado, conglomerados, sistematico) o no probabilistico (intencional, conveniencia, bola de nieve)
   - Justificacion de la eleccion basada en el diseño y acceso a poblacion
   - Procedimiento paso a paso de seleccion de participantes

4. CRITERIOS DE INCLUSION/EXCLUSION:
   - Minimo 4 criterios de inclusion (pertenecer a poblacion, temporalidad, disposicion, etc.)
   - Minimo 3 criterios de exclusion (datos incompletos, condicion atipica, rechazo, etc.)
   - Criterios deben ser operacionalizables y verificables

=== REGLAS ===
- PROHIBIDO usar tamaños de muestra arbitrarios sin formula
- Los parametros estadisticos deben ser explicitos y justificados
- Si la poblacion es pequeña (<100), considerar censo en vez de muestra
- Los criterios de inclusion/exclusion deben ser coherentes con la unidad de analisis
- Incluir nota sobre consideraciones eticas en la seleccion de participantes
```

## 4. Schema JSON de Respuesta
```json
{
  "poblacion": {
    "descripcion": "Descripcion detallada de la poblacion objetivo",
    "tipo": "finita|infinita",
    "N_estimado": 500,
    "fuente_N": "Fuente del dato poblacional",
    "marco_muestral": "Registro/lista utilizada como marco"
  },
  "tamaño_muestra": {
    "formula_utilizada": "Formula completa con nombre",
    "parametros": {
      "nivel_confianza": 0.95,
      "Z": 1.96,
      "error_muestral": 0.05,
      "p": 0.5,
      "q": 0.5,
      "potencia": 0.80
    },
    "calculo_paso_a_paso": "n = (1.96² × 0.5 × 0.5 × 500) / ...",
    "n_calculado": 217,
    "sobremuestra_pct": 15,
    "n_final": 250,
    "justificacion": "Texto justificando los parametros elegidos"
  },
  "estrategia_muestreo": {
    "tipo": "probabilistico|no_probabilistico",
    "subtipo": "aleatorio_simple|estratificado|conglomerados|intencional|conveniencia",
    "justificacion": "Razon de eleccion del tipo de muestreo",
    "procedimiento": ["Paso 1...", "Paso 2...", "Paso 3..."]
  },
  "criterios_inclusion": ["criterio 1", "criterio 2", "criterio 3", "criterio 4"],
  "criterios_exclusion": ["criterio 1", "criterio 2", "criterio 3"],
  "consideraciones_eticas_muestreo": "Nota sobre voluntariedad y consentimiento"
}
```

## 5. Reglas de Validacion

- `poblacion.N_estimado` debe ser un entero positivo mayor a 0
- `tamaño_muestra.n_final` debe ser menor o igual a `poblacion.N_estimado`
- `tamaño_muestra.n_final` debe ser mayor a 30 para muestras cuantitativas
- `criterios_inclusion` debe tener minimo 4 items
- `criterios_exclusion` debe tener minimo 3 items
- `estrategia_muestreo.tipo` debe ser "probabilistico" o "no_probabilistico"
- Si poblacion es finita, la formula debe usar la correccion por poblacion finita
- `tamaño_muestra.parametros.nivel_confianza` debe ser 0.90, 0.95 o 0.99
- Sobremuestra no debe exceder 20% del n_calculado
