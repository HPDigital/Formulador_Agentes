---
name: mod-integracion-mixta
description: >
  Define puntos de integracion, joint display matrix y protocolo de meta-inferencia para metodos mixtos en Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: [mod-justificacion-mezcla, mod-diseno-muestral]
opcional_con: []

requires:
  - Keys.INV_HIPOTESIS_GENERAL
  - Keys.INV_MUESTRA
  - Keys.INV_INTEGRACION

provides:
  - Keys.INV_INTEGRACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Integracion Mixta

## 1. Proposito

Este modulo genera la seccion de protocolo de integracion de metodos mixtos del Capitulo III. La integracion es el elemento que distingue un verdadero diseño mixto de un estudio multi-metodo no integrado. Cubre los puntos de integracion en el diseño (conexion, mezcla, embedding), la construccion de la joint display matrix para visualizar la convergencia/divergencia de hallazgos QUAN y QUAL, el protocolo de meta-inferencia para sintetizar ambas lineas de evidencia y los criterios de legitimacion que garantizan la calidad del componente mixto. Completa la informacion parcial de INV_INTEGRACION iniciada por mod-justificacion-mezcla.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_HIPOTESIS_GENERAL` (`datos.inv.hipotesis_general`) | `dict` | Hipotesis general |
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral |
| `Keys.INV_INTEGRACION` (`datos.inv.integracion`) | `dict` | Justificacion de mezcla (parcial, de mod-justificacion-mezcla) |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_INTEGRACION` (`datos.inv.integracion`) | `dict` | Integracion completa: puntos de integracion, joint display, meta-inferencia, legitimacion |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion mixta con PhD y 15+ años de experiencia en protocolos de integracion. Dominas los joint displays de Creswell y Plano Clark (2018), las meta-inferencias de Teddlie y Tashakkori (2009), los criterios de legitimacion de Onwuegbuzie y Johnson (2006) y las tecnicas de transformacion de datos (cualitizar/cuantitizar). Has publicado estudios con integracion rigurosa y revisado manuscritos mixtos para journals como Journal of Mixed Methods Research.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Hipotesis general (QUAN): {hipotesis_general_h1}
Muestra QUAN: {muestra_quan}
Muestra QUAL: {muestra_qual}
Justificacion de mezcla: {justificacion_resumen}
Prioridad: {prioridad}
Timing: {timing}
Proposito: {proposito_mezcla}

=== TAREA ===
Genera la seccion de PROTOCOLO DE INTEGRACION para el Cap III.

=== INSTRUCCIONES ===
1. PUNTOS DE INTEGRACION EN EL DISEÑO:
   Definir DONDE ocurre la integracion (Fetters, Curry y Creswell, 2013):
   a) Conexion (connecting): resultados de una fase seleccionan participantes de la siguiente
      - Ej: resultados QUAN → seleccion de casos extremos para entrevistas QUAL
   b) Mezcla (merging): ambos conjuntos de datos se unen para analisis conjunto
      - Ej: joint display donde resultados QUAN y QUAL se comparan tema por tema
   c) Embedding: un tipo de datos se inserta dentro de un marco del otro
      - Ej: datos QUAL embebidos en un diseño experimental para explorar mecanismos
   - Seleccionar y describir los puntos especificos para este estudio

2. JOINT DISPLAY MATRIX:
   Diseñar la matriz de visualizacion conjunta:
   - Filas: dimensiones/temas de analisis (alineados con objetivos especificos)
   - Columnas: Resultado QUAN | Resultado QUAL | Convergencia/Divergencia | Meta-inferencia
   - Para cada fila: como se comparan los hallazgos de ambas fases
   - Codificacion de convergencia: convergente (C), complementario (+), divergente (D), silencio (S)
   - Ejemplo con al menos 3 filas tematicas

3. PROTOCOLO DE META-INFERENCIA (Teddlie y Tashakkori, 2009):
   - Inferencias cuantitativas: conclusiones del analisis estadistico
   - Inferencias cualitativas: conclusiones del analisis tematico
   - Meta-inferencia: sintesis que trasciende ambas lineas de evidencia
   - Procedimiento paso a paso para generar la meta-inferencia
   - Resolucion de divergencias: cuando QUAN y QUAL arrojan resultados contradictorios

4. TRANSFORMACION DE DATOS (si aplica):
   a) Cualitizar (quantitizing): convertir datos cualitativos a numeros
      - Ej: codigos tematicos → frecuencias → analisis de contenido cuantitativo
   b) Cuantitizar (qualitizing): convertir datos cuantitativos a narrativas
      - Ej: perfiles estadisticos → narraciones de caso tipico
   - Justificar si se usa transformacion y en que direccion

5. CRITERIOS DE LEGITIMACION (Onwuegbuzie y Johnson, 2006):
   - Legitimacion de muestreo (sample integration): la muestra QUAL se relaciona con la QUAN
   - Legitimacion de debilidades (weakness minimization): cada metodo compensa debilidades del otro
   - Legitimacion de conversion (si hay transformacion de datos)
   - Legitimacion paradigmatica: coherencia entre postura filosofica y decisiones metodologicas
   - Legitimacion de commensurabilidad: los constructos son comparables entre fases
   - Legitimacion multiple validities: cada fase cumple sus propios criterios de calidad

6. DIAGRAMA DE INTEGRACION:
   - Representacion visual del flujo completo con puntos de integracion marcados
   - Notacion: cajas para fases, flechas para secuencia, circulos para puntos de integracion
   - Indicar productos de cada fase que se integran

=== REGLAS ===
- PROHIBIDO un diseño mixto sin puntos de integracion explicitos
- La joint display es OBLIGATORIA — es el artefacto central de la integracion
- La meta-inferencia debe ir mas alla de resumir QUAN+QUAL — debe sintetizar
- Minimo 3 criterios de legitimacion deben abordarse
- Si hay divergencia, debe haber un protocolo de resolucion (no ignorarla)
- Referenciar a Fetters et al. (2013) y Onwuegbuzie y Johnson (2006)
```

## 4. Schema JSON de Respuesta
```json
{
  "puntos_integracion": [
    {
      "tipo": "Conexion",
      "fase_origen": "QUAN (encuesta)",
      "fase_destino": "QUAL (entrevistas)",
      "mecanismo": "Seleccion de casos extremos basada en puntajes atipicos de la VDP",
      "producto": "Lista de 15 participantes para entrevistas"
    },
    {
      "tipo": "Mezcla",
      "fase_origen": "Analisis QUAN + Analisis QUAL",
      "fase_destino": "Joint display integrado",
      "mecanismo": "Comparacion tema por tema de hallazgos cuantitativos y cualitativos",
      "producto": "Matriz de convergencia/divergencia"
    }
  ],
  "joint_display": {
    "estructura": {
      "filas": "Dimensiones alineadas con OEs",
      "columnas": ["Resultado QUAN", "Resultado QUAL", "Convergencia", "Meta-inferencia"]
    },
    "codificacion": {
      "C": "Convergente — ambas fuentes confirman",
      "COMP": "Complementario — QUAL enriquece QUAN",
      "D": "Divergente — resultados contradictorios",
      "S": "Silencio — solo una fuente tiene datos"
    },
    "ejemplo_filas": [
      {
        "dimension": "OE1: efecto de VI1 sobre VDP",
        "resultado_quan": "r = 0.45, p < 0.001",
        "resultado_qual": "Los participantes describen mejora percibida...",
        "convergencia": "C",
        "meta_inferencia": "La relacion estadistica se confirma con experiencias subjetivas..."
      },
      {
        "dimension": "OE2: efecto de VI2 sobre VDP",
        "resultado_quan": "r = 0.12, p = 0.08 (NS)",
        "resultado_qual": "Las narrativas sugieren efecto mediado por...",
        "convergencia": "D",
        "meta_inferencia": "La divergencia sugiere un efecto mediado no capturado por la medicion directa..."
      }
    ]
  },
  "meta_inferencia": {
    "procedimiento": [
      "1. Listar inferencias cuantitativas por OE",
      "2. Listar inferencias cualitativas por tema",
      "3. Alinear inferencias en el joint display",
      "4. Evaluar convergencia/divergencia por dimension",
      "5. Generar meta-inferencia sintetica que trascienda ambas",
      "6. Resolver divergencias mediante revision de datos o tercer metodo"
    ],
    "resolucion_divergencias": "Reexaminar datos originales, buscar explicacion sustantiva, reportar como hallazgo",
    "referencia": "Teddlie y Tashakkori (2009)"
  },
  "legitimacion": [
    {"criterio": "Legitimacion de muestreo", "estrategia": "Muestra QUAL extraida de la muestra QUAN"},
    {"criterio": "Minimizacion de debilidades", "estrategia": "QUAN mide magnitud; QUAL captura proceso y contexto"},
    {"criterio": "Legitimacion paradigmatica", "estrategia": "Pragmatismo como marco integrador coherente"},
    {"criterio": "Multiple validities", "estrategia": "Cada fase cumple sus criterios internos de calidad"}
  ],
  "diagrama_integracion": "QUAN(encuesta n=250) → [CONEXION: seleccion de casos] → qual(entrevistas n=15) → [MEZCLA: joint display] → Meta-inferencia → Conclusiones integradas"
}
```

## 5. Reglas de Validacion

- `puntos_integracion` debe tener minimo 1 punto de integracion explicito
- `joint_display.ejemplo_filas` debe tener minimo 2 filas con las 5 columnas completas
- `meta_inferencia.procedimiento` debe tener minimo 5 pasos
- `meta_inferencia.resolucion_divergencias` no puede estar vacio
- `legitimacion` debe incluir minimo 3 criterios de los 6 de Onwuegbuzie y Johnson (2006)
- `diagrama_integracion` debe representar el flujo completo con puntos de integracion
- Cada punto de integracion debe tener tipo, mecanismo y producto
- La joint display debe incluir tanto casos convergentes como al menos 1 potencialmente divergente
