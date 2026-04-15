---
name: mod-instrumentos-recoleccion
description: >
  Define instrumentos de recoleccion de datos con protocolos de validez y confiabilidad para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q01, Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: [mod-diseno-muestral]
opcional_con: []

requires:
  - Keys.VDP
  - Keys.VARIABLES_INDEPENDIENTES
  - Keys.OES_FINALES
  - Keys.INV_MUESTRA

provides:
  - Keys.INV_INSTRUMENTOS

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Instrumentos de Recoleccion de Datos

## 1. Proposito

Este modulo genera la seccion de tecnicas e instrumentos de recoleccion de datos del Capitulo III. Cubre la seleccion de instrumentos apropiados por variable y diseño (encuestas, escalas tipo Likert, entrevistas semiestructuradas, guias de observacion, matrices de analisis documental), los protocolos de validez (de contenido por juicio de expertos, de constructo por analisis factorial, de criterio) y confiabilidad (alfa de Cronbach, test-retest, confiabilidad inter-evaluador). Es un modulo universal aplicable a los 40 diseños porque todo estudio requiere instrumentos, pero el tipo varia segun el enfoque.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables independientes |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_INSTRUMENTOS` (`datos.inv.instrumentos`) | `dict` | Instrumentos completos con ficha tecnica, validez y confiabilidad por variable |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en diseño de instrumentos de recoleccion de datos. Dominas la psicometria (alfa de Cronbach, analisis factorial exploratorio y confirmatorio, IRT), el diseño de encuestas (Dillman, Smyth y Christian, 2014), la construccion de guias de entrevista semiestructurada y los protocolos de validacion de contenido por juicio de expertos (Lawshe, 1975; Escobar-Perez y Cuervo-Martinez, 2008).

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Variable dependiente: {vdp}
Variables independientes:
{vis_detalle}
Objetivos especificos: {oes_finales_enumerados}
Enfoque: {enfoque}
Muestra: n={n_total}

=== TAREA ===
Genera la seccion de INSTRUMENTOS DE RECOLECCION DE DATOS para el Cap III.

=== INSTRUCCIONES ===
1. TABLA DE INSTRUMENTOS POR VARIABLE:
   | Variable | Tipo (VDP/VI) | Instrumento | Tecnica | Fuente/Autor | Items | Escala |
   - Un instrumento por variable minimo
   - Si hay escalas validadas existentes, preferirlas sobre instrumentos ad hoc

2. FICHA TECNICA POR INSTRUMENTO:
   Para CADA instrumento, incluir:
   a) Nombre completo del instrumento
   b) Autor original y año (si es adaptado, indicar autores de adaptacion)
   c) Variable(s) que mide
   d) Numero de items/preguntas
   e) Tipo de escala (Likert 5 puntos, dicotomica, abierta, etc.)
   f) Dimensiones/subfactores
   g) Tiempo estimado de aplicacion
   h) Modo de aplicacion (presencial/virtual, individual/grupal)
   i) Poblacion objetivo original vs poblacion de este estudio

3. PROTOCOLO DE VALIDEZ:
   a) Validez de contenido:
      - Juicio de expertos: minimo 3 expertos (perfil: tematico, metodologico, linguistico)
      - Formato de evaluacion: pertinencia, relevancia, claridad (escala 1-4)
      - Indice de validez de contenido (IVC) de Lawshe: CVR >= 0.58 para 3 expertos
      - Ajustes realizados post-evaluacion
   b) Validez de constructo (si aplica — instrumentos tipo escala):
      - Analisis factorial exploratorio (AFE): KMO > 0.70, Bartlett significativo
      - Cargas factoriales > 0.40
      - Varianza explicada > 50%
      - O: Analisis factorial confirmatorio (AFC) con indices de ajuste (CFI > 0.90, RMSEA < 0.08)
   c) Validez de criterio (si existe criterio externo):
      - Correlacion con instrumento gold standard
      - Tipo: concurrente o predictiva

4. PROTOCOLO DE CONFIABILIDAD:
   a) Consistencia interna:
      - Alfa de Cronbach: α >= 0.70 aceptable, >= 0.80 bueno, >= 0.90 excelente
      - Omega de McDonald (alternativa si supuestos de Cronbach se violan)
      - Aplicar prueba piloto: n_piloto = 30-50 participantes (NO de la muestra final)
   b) Estabilidad temporal (si aplica):
      - Test-retest: coeficiente de correlacion intra-clase (ICC) >= 0.70
      - Intervalo: 2-4 semanas
   c) Confiabilidad inter-evaluador (para observacion/entrevistas):
      - Kappa de Cohen >= 0.60
      - % de acuerdo simple >= 80%

5. PRUEBA PILOTO:
   - n_piloto: 30-50 participantes con perfil similar a la muestra
   - Criterio: NO deben ser parte de la muestra final
   - Evaluar: comprension de items, tiempo de aplicacion, distribucion de respuestas
   - Ajustes: reformulacion de items problematicos (distribucion extrema, baja discriminacion)
   - Reporte: tabla con alfa de Cronbach por dimension, items eliminados/modificados

6. PARA INSTRUMENTOS CUALITATIVOS (si aplica):
   - Guia de entrevista semiestructurada: preguntas generadoras + sondeos (probes)
   - Guia de observacion: dimensiones, indicadores, formato de registro
   - Matriz de analisis documental: categorias, unidad de analisis, fuentes

=== REGLAS ===
- PROHIBIDO usar instrumentos sin reportar validez y confiabilidad
- Si se usa un instrumento existente, citar autor y reportar propiedades psicometricas originales
- Si se adapta un instrumento, reportar tanto las propiedades originales como las de la adaptacion
- La prueba piloto es OBLIGATORIA para instrumentos nuevos o adaptados
- El alfa de Cronbach < 0.70 requiere revision del instrumento
- Cada instrumento debe mapear a al menos una variable del estudio
```

## 4. Schema JSON de Respuesta
```json
{
  "tabla_instrumentos": [
    {
      "variable": "VDP nombre",
      "tipo": "VDP",
      "instrumento": "Escala de [constructo] de [Autor] (Año)",
      "tecnica": "Encuesta autoadministrada",
      "items": 25,
      "escala": "Likert 5 puntos"
    }
  ],
  "fichas_tecnicas": [
    {
      "nombre": "Escala de [constructo] de [Autor]",
      "autor_original": "Autor (Año)",
      "adaptacion": "Adaptado por Investigador (2024) al contexto de estudio",
      "variables_mide": ["VDP"],
      "items": 25,
      "escala": "Likert 5 puntos (1=Totalmente en desacuerdo, 5=Totalmente de acuerdo)",
      "dimensiones": [
        {"nombre": "Dimension 1", "items": "1-8"},
        {"nombre": "Dimension 2", "items": "9-16"},
        {"nombre": "Dimension 3", "items": "17-25"}
      ],
      "tiempo_aplicacion_min": 15,
      "modo": "Presencial, grupal",
      "poblacion_original": "Adultos universitarios, America Latina"
    }
  ],
  "validez": {
    "contenido": {
      "n_expertos": 3,
      "perfil_expertos": ["1 tematico", "1 metodologico", "1 linguistico"],
      "formato": "Pertinencia, relevancia, claridad (escala 1-4)",
      "indice": "CVR de Lawshe >= 0.58",
      "ajustes_post": "Items reformulados segun observaciones de expertos"
    },
    "constructo": {
      "metodo": "AFE con rotacion Varimax",
      "criterios": {"KMO": ">0.70", "Bartlett": "p<0.05", "cargas": ">0.40", "varianza": ">50%"},
      "n_factores_esperados": 3
    },
    "criterio": {
      "aplica": false,
      "justificacion": "No existe gold standard disponible para este constructo"
    }
  },
  "confiabilidad": {
    "consistencia_interna": {
      "metodo": "Alfa de Cronbach",
      "umbral_aceptable": 0.70,
      "umbral_bueno": 0.80,
      "n_piloto": 40
    },
    "estabilidad": {
      "aplica": true,
      "metodo": "Test-retest con ICC",
      "intervalo_semanas": 3,
      "umbral": 0.70
    },
    "inter_evaluador": {
      "aplica": false,
      "justificacion": "Instrumento autoadministrado, no requiere evaluador"
    }
  },
  "prueba_piloto": {
    "n": 40,
    "perfil": "Participantes con perfil similar, NO incluidos en muestra final",
    "aspectos_evaluados": ["Comprension de items", "Tiempo de aplicacion", "Distribucion respuestas"],
    "criterio_modificacion": "Items con correlacion item-total < 0.30 o distribucion >90% en una opcion"
  }
}
```

## 5. Reglas de Validacion

- `tabla_instrumentos` debe tener al menos 1 instrumento por variable (VDP + cada VI)
- `fichas_tecnicas` debe tener al menos tantos items como instrumentos en `tabla_instrumentos`
- `validez.contenido.n_expertos` debe ser >= 3
- `confiabilidad.consistencia_interna.umbral_aceptable` debe ser >= 0.70
- `prueba_piloto.n` debe ser >= 30
- Cada instrumento en `fichas_tecnicas` debe tener `dimensiones` con al menos 1 dimension
- Si el enfoque es cualitativo, debe haber al menos 1 guia de entrevista en los instrumentos
- Si el enfoque es cuantitativo, debe haber al menos 1 instrumento con escala medible
