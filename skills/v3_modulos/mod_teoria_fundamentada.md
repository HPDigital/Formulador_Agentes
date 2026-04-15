---
name: mod-teoria-fundamentada
description: >
  Define protocolo de teoria fundamentada (grounded theory) con muestreo teorico y codificacion en tres niveles para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L02, L09]
requiere_modulos: [mod-saturacion-teorica]
opcional_con: [mod-codificacion-tematica]

requires:
  - Keys.PROBLEMA
  - Keys.OES_FINALES

provides:
  - Keys.INV_CODIFICACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Teoria Fundamentada (Grounded Theory)

## 1. Proposito

Este modulo genera la seccion de procedimiento de teoria fundamentada del Capitulo III para estudios que buscan generar teoria sustantiva desde los datos empiricos. Cubre el muestreo teorico, el metodo comparativo constante, la codificacion en tres niveles (abierta, axial, selectiva), la escritura de memos teoricos y los criterios de evaluacion de la teoria emergente. Es especifico para diseños de teoria fundamentada clasica (Glaser y Strauss, 1967), sistematica (Strauss y Corbin, 1990/2015) y constructivista (Charmaz, 2014), donde el proposito no es verificar hipotesis sino construir teoria inductivamente.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_CODIFICACION` (`datos.inv.codificacion`) | `dict` | Contribuye a codificacion con: codificacion tripartita, memos, teoria sustantiva emergente |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion cualitativa con PhD y 15+ años de experiencia en teoria fundamentada (grounded theory). Dominas las tres variantes principales: clasica (Glaser, 1978/1992), sistematica (Strauss y Corbin, 1990/2015) y constructivista (Charmaz, 2006/2014). Has generado teorias sustantivas publicadas en revistas indexadas y supervisado tesis doctorales con este enfoque.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Objetivos especificos:
{oes_finales_enumerados}

=== TAREA ===
Genera la seccion de PROCEDIMIENTO DE TEORIA FUNDAMENTADA para el Cap III.

=== INSTRUCCIONES ===
1. VARIANTE DE TEORIA FUNDAMENTADA:
   Seleccionar y justificar UNA variante:
   a) Clasica (Glaser y Strauss, 1967; Glaser, 1978):
      - Codificacion sustantiva y teorica
      - Emergence over forcing — la teoria emerge sin forzar categorias
      - Revision de literatura DESPUES de la teoria emergente
   b) Sistematica (Strauss y Corbin, 1990/2015):
      - Codificacion abierta, axial y selectiva (paradigma de codificacion)
      - Modelo paradigmatico: condiciones causales → fenomeno → contexto → estrategias → consecuencias
      - Revision de literatura desde el inicio como sensibilidad teorica
   c) Constructivista (Charmaz, 2006/2014):
      - Codificacion inicial y focalizada
      - Reflexividad del investigador como co-constructor
      - Abductive reasoning — razonamiento abductivo

2. MUESTREO TEORICO:
   - Diferencia con muestreo intencional: seleccion guiada por categorias emergentes
   - Procedimiento: recolectar → codificar → identificar brechas → seleccionar nuevo participante
   - Criterio de seleccion: participantes que puedan iluminar categorias emergentes
   - Simultaneidad de recoleccion y analisis (dato → codigo → dato → codigo)

3. METODO COMPARATIVO CONSTANTE:
   - Comparacion incidente-incidente: comparar cada dato con datos previos del mismo codigo
   - Comparacion incidente-concepto: comparar datos con propiedades de la categoria emergente
   - Comparacion concepto-concepto: comparar categorias entre si para identificar relaciones
   - Documentar cada comparacion en memos

4. CODIFICACION EN TRES NIVELES:
   a) CODIFICACION ABIERTA:
      - Codificacion linea por linea o incidente por incidente
      - Preguntas sensibilizantes: "¿Que esta pasando aqui?", "¿Que significa esto para el participante?"
      - Resultado: codigos abiertos (50-200 codigos iniciales esperados)
   b) CODIFICACION AXIAL:
      - Reagrupacion de codigos abiertos en categorias mas abstractas
      - Modelo paradigmatico (Strauss y Corbin): condiciones → accion/interaccion → consecuencias
      - Resultado: 8-15 categorias con propiedades y dimensiones
   c) CODIFICACION SELECTIVA:
      - Identificacion de la categoria central (core category)
      - Integracion de todas las categorias alrededor de la categoria central
      - Storyline: narrativa teorica que conecta categorias
      - Resultado: teoria sustantiva con proposiciones relacionales

5. MEMOS TEORICOS:
   - Tipos: memos de codigo, memos teoricos, memos operacionales
   - Formato: fecha | tipo | categoria asociada | contenido reflexivo-teorico
   - Frecuencia: despues de cada sesion de codificacion
   - Uso: insumo para la codificacion selectiva y la integracion teorica

6. CRITERIOS DE CALIDAD DE LA TEORIA EMERGENTE:
   - Ajuste (fit): las categorias emergen de los datos, no se fuerzan
   - Funcionamiento (workability): la teoria explica el fenomeno estudiado
   - Relevancia: la teoria aborda la preocupacion principal de los participantes
   - Modificabilidad: la teoria es abierta a refinamiento con nuevos datos
   - Densidad: las categorias tienen propiedades y dimensiones desarrolladas
   - Parsimonia: la teoria es lo mas simple posible para explicar el fenomeno

=== REGLAS ===
- PROHIBIDO aplicar categorias teoricas predefinidas — toda categoria debe emerger de los datos
- La recoleccion y el analisis deben ser SIMULTANEOS, no secuenciales
- Los memos son OBLIGATORIOS desde la primera sesion de codificacion
- La categoria central debe integrar al menos el 70% de las categorias axiales
- Referenciar la variante elegida con sus autores originales
- La saturacion teorica se alcanza cuando nuevos datos no modifican las propiedades de las categorias
```

## 4. Schema JSON de Respuesta
```json
{
  "variante": {
    "nombre": "Teoria fundamentada sistematica",
    "autores": "Strauss y Corbin (1990/2015)",
    "justificacion": "La codificacion estructurada en tres niveles proporciona un procedimiento sistematico...",
    "diferencias_con_otras": "A diferencia de la clasica, permite revision de literatura desde el inicio"
  },
  "muestreo_teorico": {
    "procedimiento": [
      "1. Realizar 3-4 entrevistas iniciales con informantes variados",
      "2. Codificacion abierta inmediata despues de cada entrevista",
      "3. Identificar categorias emergentes y brechas conceptuales",
      "4. Seleccionar siguiente participante para iluminar la brecha",
      "5. Repetir hasta saturacion teorica"
    ],
    "criterio_seleccion": "Capacidad del participante para aportar datos sobre categorias emergentes subdesarrolladas",
    "simultaneidad": "Recoleccion y analisis se alternan sesion a sesion"
  },
  "comparativo_constante": {
    "niveles": [
      {"nivel": "Incidente-incidente", "descripcion": "Comparar cada segmento con segmentos del mismo codigo"},
      {"nivel": "Incidente-concepto", "descripcion": "Comparar datos con propiedades de la categoria"},
      {"nivel": "Concepto-concepto", "descripcion": "Comparar categorias para identificar relaciones"}
    ],
    "documentacion": "Cada comparacion se registra en un memo con fecha y codigos involucrados"
  },
  "codificacion": {
    "abierta": {
      "procedimiento": "Linea por linea para las primeras 5 entrevistas, luego por incidentes",
      "preguntas_sensibilizantes": ["¿Que esta pasando aqui?", "¿Que hacen los actores?", "¿Que significa para ellos?"],
      "resultado_esperado": "80-150 codigos abiertos iniciales"
    },
    "axial": {
      "procedimiento": "Reagrupacion por modelo paradigmatico de Strauss y Corbin",
      "paradigma": {
        "condiciones_causales": "¿Que causa el fenomeno?",
        "fenomeno": "¿Cual es el evento central?",
        "contexto": "¿En que condiciones ocurre?",
        "estrategias": "¿Que hacen los actores al respecto?",
        "consecuencias": "¿Que resulta de sus acciones?"
      },
      "resultado_esperado": "10-15 categorias con propiedades y dimensiones"
    },
    "selectiva": {
      "procedimiento": "Identificacion de categoria central e integracion de categorias",
      "criterios_categoria_central": ["Aparece en >70% de los datos", "Conecta todas las categorias", "Explica variacion"],
      "storyline": "Narrativa teorica que articula la categoria central con las subsidiarias",
      "resultado_esperado": "Teoria sustantiva con 5-8 proposiciones relacionales"
    }
  },
  "memos": {
    "tipos": ["Memo de codigo", "Memo teorico", "Memo operacional"],
    "formato": "Fecha | Tipo | Categoria | Reflexion teorica (200+ palabras)",
    "frecuencia": "Despues de cada sesion de codificacion (minimo 2/semana)"
  },
  "calidad_teoria": {
    "criterios": [
      {"criterio": "Ajuste", "indicador": "Las categorias emergen de los datos sin forzamiento"},
      {"criterio": "Funcionamiento", "indicador": "La teoria explica el fenomeno para los participantes"},
      {"criterio": "Relevancia", "indicador": "Aborda la preocupacion principal de los actores"},
      {"criterio": "Modificabilidad", "indicador": "Abierta a refinamiento con datos nuevos"},
      {"criterio": "Densidad", "indicador": "Categorias con multiples propiedades y dimensiones"},
      {"criterio": "Parsimonia", "indicador": "Maxima explicacion con minima complejidad"}
    ]
  }
}
```

## 5. Reglas de Validacion

- `variante.nombre` debe ser una de las tres variantes reconocidas (clasica, sistematica, constructivista)
- `codificacion.abierta`, `codificacion.axial` y `codificacion.selectiva` deben estar presentes
- `codificacion.selectiva.criterios_categoria_central` debe tener minimo 3 criterios
- `memos.tipos` debe incluir minimo 2 tipos distintos de memos
- `calidad_teoria.criterios` debe incluir minimo 4 de los 6 criterios
- `muestreo_teorico.procedimiento` debe tener minimo 4 pasos
- `comparativo_constante.niveles` debe incluir los 3 niveles de comparacion
- La variante elegida debe ser coherente con los autores referenciados
