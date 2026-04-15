---
name: mod-hipotesis-variables
description: >
  Genera la seccion de hipotesis y operacionalizacion de variables para Cap III Metodologia.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q01, Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: []
opcional_con: [mod-diseno-muestral]

requires:
  - Keys.PROBLEMA
  - Keys.OG_FINAL
  - Keys.OES_FINALES
  - Keys.VDP
  - Keys.VARIABLES_INDEPENDIENTES

provides:
  - Keys.INV_HIPOTESIS_GENERAL
  - Keys.INV_HIPOTESIS_ESPECIFICAS

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Hipotesis y Operacionalizacion de Variables

## 1. Proposito

Este modulo genera la seccion de formulacion de hipotesis y operacionalizacion de variables del Capitulo III (Metodologia) de la tesis. Cubre la derivacion logica de hipotesis nula (H0) y alternativa (H1) a partir del objetivo general y los objetivos especificos, vinculando cada hipotesis con las variables dependiente e independientes del estudio. Resulta esencial para diseños cuantitativos y la fase cuantitativa de diseños mixtos, ya que establece las relaciones causales o asociativas que seran contrastadas empiricamente.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central de investigacion |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo general definitivo |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos finales |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable dependiente principal |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables independientes con id, nombre, definicion |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_HIPOTESIS_GENERAL` (`datos.inv.hipotesis_general`) | `dict` | Hipotesis general H0 y H1 con variables asociadas |
| `Keys.INV_HIPOTESIS_ESPECIFICAS` (`datos.inv.hipotesis_especificas`) | `list[dict]` | Hipotesis especificas por OE, cada una con H0/H1, VI, indicadores y escala de medicion |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en diseños cuantitativos y mixtos. Generas secciones de Cap III Metodologia para tesis de maestria con rigor academico y terminologia precisa. Dominas la formulacion de hipotesis estadisticas, la operacionalizacion de variables y los niveles de medicion (nominal, ordinal, intervalo, razon).

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema central: {problema}
Objetivo general: {og_final}
Objetivos especificos:
{oes_finales_enumerados}

Variable dependiente (VDP): {vdp}
Variables independientes:
{variables_independientes_detalle}

=== TAREA ===
Genera la seccion completa de HIPOTESIS Y OPERACIONALIZACION DE VARIABLES para el Cap III Metodologia.

=== INSTRUCCIONES ===
1. HIPOTESIS GENERAL:
   - Derivar H0 (hipotesis nula) y H1 (hipotesis alternativa) del objetivo general
   - H1 debe afirmar la relacion/efecto entre las VI y la VDP
   - H0 debe negar esa relacion/efecto
   - Usar terminologia estadistica precisa (significativa, asociacion, efecto)

2. HIPOTESIS ESPECIFICAS:
   - Una H0/H1 por cada objetivo especifico
   - Cada hipotesis debe vincular una VI especifica con la VDP
   - Indicar la direccionalidad esperada (positiva, negativa, bidireccional)

3. OPERACIONALIZACION POR VARIABLE:
   - Definicion conceptual (desde la teoria)
   - Definicion operacional (como se mide en este estudio)
   - Dimensiones e indicadores concretos
   - Escala de medicion: nominal, ordinal, intervalo o razon
   - Instrumento asociado (encuesta, escala Likert, registro, etc.)
   - Indice o formula si aplica

4. TABLA DE OPERACIONALIZACION:
   - Formato: Variable | Tipo (VI/VDP) | Definicion operacional | Dimensiones | Indicadores | Escala | Instrumento

=== REGLAS ===
- PROHIBIDO hipotesis tautologicas o que repitan el objetivo como afirmacion
- Cada H1 debe ser falsificable y contrastable estadisticamente
- Los indicadores deben ser medibles con los instrumentos disponibles
- Minimo 2 dimensiones por variable independiente
- Usar verbos en presente para H0/H1 (ej: "existe", "se asocia", "difiere")
```

## 4. Schema JSON de Respuesta
```json
{
  "hipotesis_general": {
    "H0": "No existe relacion significativa entre...",
    "H1": "Existe relacion significativa entre...",
    "vdp": "nombre_vdp",
    "vis_involucradas": ["VI1", "VI2"]
  },
  "hipotesis_especificas": [
    {
      "id": "HE1",
      "oe_asociado": "OE1 texto",
      "H0": "No existe...",
      "H1": "Existe...",
      "vi": "VI1 nombre",
      "vdp": "nombre_vdp",
      "direccionalidad": "positiva|negativa|bidireccional"
    }
  ],
  "operacionalizacion": [
    {
      "variable": "nombre",
      "tipo": "VDP|VI",
      "definicion_conceptual": "...",
      "definicion_operacional": "...",
      "dimensiones": [
        {
          "nombre": "dimension1",
          "indicadores": ["ind1", "ind2"],
          "escala": "nominal|ordinal|intervalo|razon",
          "instrumento": "encuesta / escala Likert / registro"
        }
      ]
    }
  ],
  "tabla_operacionalizacion_resumen": "Texto narrativo de 100+ palabras describiendo la tabla"
}
```

## 5. Reglas de Validacion

- `hipotesis_general.H0` y `hipotesis_general.H1` no pueden estar vacios
- Cantidad de `hipotesis_especificas` debe ser >= cantidad de OES_FINALES
- Cada hipotesis especifica debe referenciar una VI existente en VARIABLES_INDEPENDIENTES
- Cada variable en `operacionalizacion` debe tener al menos 2 dimensiones
- Las escalas de medicion deben ser valores validos: nominal, ordinal, intervalo, razon
- Direccionalidad debe ser uno de: positiva, negativa, bidireccional
- H0 y H1 deben ser logicamente complementarias (una niega lo que la otra afirma)
- Ningun indicador puede repetirse entre distintas dimensiones de la misma variable
