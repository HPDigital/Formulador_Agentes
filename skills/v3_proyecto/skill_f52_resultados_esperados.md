---
name: skill-f52-resultados-esperados
description: >
  Formula resultados esperados por cada OE. Cada OE produce 1-3 resultados
  concretos, observables y medibles. Los resultados son CAMBIOS en la poblacion
  objetivo, no actividades ejecutadas. Genera datos canonicos RE_OE1..RE_OE5.
interaction_type: autonomous
---

# Skill F5.2 — Resultados Esperados

## 1. Proposito

Formular los resultados esperados del proyecto, derivados directamente de los
Objetivos Especificos (OEs). Cada OE produce entre 1 y 3 resultados concretos
que describen CAMBIOS OBSERVABLES en la poblacion objetivo o en las condiciones
del contexto de intervencion.

**REGLA CRITICA: Un resultado NO es una actividad.**

| Resultado (CORRECTO) | Actividad (INCORRECTO) |
|----------------------|----------------------|
| Productores con capacidades tecnicas mejoradas | Capacitacion realizada a productores |
| Sistema de riego comunitario operativo | Construccion de sistema de riego |
| Red de asistencia tecnica funcionando | Contratacion de tecnicos |
| Comite de agua con capacidad de gestion | Talleres de fortalecimiento organizacional |

Un resultado describe un **estado alcanzado** (cambio en personas, instituciones
o condiciones). Una actividad describe una **accion ejecutada** (lo que se hizo
para lograr el resultado).

**CADENA DE DERIVACION:**
```
OE (de MEDIO_D del arbol de objetivos)
  → Resultado 1 (cambio observable)
      → Accion 1.1.1 (con indicador de avance)
      → Accion 1.1.2 (con indicador de avance)
  → Resultado 2 (cambio observable)
      → Accion 1.2.1 (con indicador de avance)
      → Accion 1.2.2 (con indicador de avance)
```

**REGLA CRITICA: Cada accion DEBE tener un indicador de avance.**
Una accion sin forma de medir su progreso no es una accion — es un deseo.
El indicador de avance responde: "¿Como sabemos que esta accion avanza correctamente?"

**FUNCION CANONICA**: Al ser validada, el sistema extrae automaticamente:

| ID Canonico | Clave en ContextMemory | Definicion |
|-------------|----------------------|------------|
| `RE_OE1` | `canonical.re_oe1` | Resultado(s) del OE1 (separados por " \| " si multiples) |
| `RE_OE2` | `canonical.re_oe2` | Resultado(s) del OE2 |
| `RE_OE3`..`RE_OE5` | `canonical.re_oe3`..`canonical.re_oe5` | Resultado(s) de cada OE |

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.og_texto` | `str` | Objetivo General (derivado de OBJ_CENTRAL) |
| `canonical.oes_textos` | `list[str]` | Objetivos Especificos (derivados de MEDIO_D1..D5) |
| `canonical.medio_d1`..`canonical.medio_d5` | `str` | Medios directos del arbol de objetivos (fuente de los OEs) |
| `canonical.problema_texto` | `str` | Problema central |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos |
| `canonical.duracion_meses` | `str` | Duracion del proyecto |

### Provides (outputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.re_oe1`..`canonical.re_oe5` | `str` | Resultados por OE — extraccion automatica |

## 3. Metodologia de Formulacion

### Principio fundamental

Un resultado esperado responde a la pregunta:
**"¿Que habra cambiado en la poblacion objetivo o en las condiciones del contexto
cuando el OE se haya logrado?"**

NO responde a "¿Que se hizo?" (eso es una actividad).

### Criterios de un buen resultado

1. **Observable**: Se puede verificar visualmente o con instrumentos simples
2. **Medible**: Tiene indicadores cuantitativos o cualitativos asociados
3. **Alcanzable**: Es realista dado el presupuesto y la duracion del proyecto
4. **Atribuible**: Se puede vincular causalmente a las actividades del proyecto
5. **Temporal**: Tiene un horizonte de logro dentro de la duracion del proyecto

### Regla de cardinalidad

- **Minimo 1 resultado por OE** — todo OE debe producir al menos un cambio observable
- **Maximo 3 resultados por OE** — si hay mas de 3, el OE es probablemente demasiado amplio y deberia subdividirse
- **Total del proyecto**: entre 5 y 15 resultados (para 3-5 OEs)

### Relacion con el arbol de objetivos

Los resultados NO se inventan — se derivan de la logica del arbol de objetivos:

```
MEDIO_D1 (arbol de objetivos)
  → OE1 (formulacion de objetivos)
    → Resultado 1.1: [cambio directo en beneficiarios]
    → Resultado 1.2: [cambio en capacidades/condiciones]

MEDIO_D2
  → OE2
    → Resultado 2.1: [cambio observable]
    → Resultado 2.2: [cambio institucional]
```

### Principio de convergencia logica: Acciones → Resultado

**REGLA FUNDAMENTAL**: Si TODAS las acciones de un resultado se completaron al 100%
exitosamente, entonces el resultado esperado DEBE estar logrado al 100%.

Si esto NO se cumple, hay un error de diseno: las acciones no son suficientes o
no son las correctas para producir el resultado.

**Test de convergencia (obligatorio para cada resultado):**

Preguntarse: "Si A1 + A2 + A3 se completaron exitosamente, ¿el resultado R esta
garantizado?" Si la respuesta es NO, entonces:
1. Faltan acciones (el conjunto es incompleto), o
2. Hay factores externos no controlados (deben ir como SUPUESTOS en el logframe), o
3. El resultado esta mal formulado (es mas amplio que lo que las acciones pueden producir)

**Tres condiciones de convergencia:**

| Condicion | Significado | Que hacer si falla |
|-----------|-------------|-------------------|
| **Suficiencia** | Las acciones cubren TODO lo necesario para producir el resultado | Agregar acciones faltantes |
| **Necesidad** | Cada accion contribuye directamente al resultado (no hay acciones irrelevantes) | Eliminar acciones que no contribuyen |
| **Proporcionalidad** | El esfuerzo de las acciones es proporcional al resultado esperado | Rebalancear acciones o ajustar meta del resultado |

**Ejemplo de convergencia CORRECTA:**

```
Resultado R1.1: Productores aplicando tecnicas de conservacion de humedad
  A1.1.1: Capacitar a 350 productores en mulching y zanjas (cubre el CONOCIMIENTO)
  A1.1.2: Proveer insumos para 350 parcelas (cubre los RECURSOS)
  A1.1.3: Asistir en campo durante primera temporada (cubre la PRACTICA)
  → Si los 3 se cumplen → el productor SABE, TIENE y PRACTICA → Resultado LOGRADO
```

**Ejemplo de convergencia INCORRECTA:**

```
Resultado R2.1: Sistema de riego comunitario operativo
  A2.1.1: Construir infraestructura de captacion
  → FALTA: No hay accion para instalar distribucion parcelaria
  → FALTA: No hay accion para capacitar al comite de operacion
  → Si solo A2.1.1 se cumple, el resultado NO esta logrado (infraestructura sin operacion)
```

**Formato de validacion de convergencia (obligatorio):**

Bajo cada resultado, despues de listar las acciones, incluir:

```markdown
**Validacion de convergencia R1.1:**
- ¿Las acciones cubren conocimiento + recursos + practica? SI/NO
- ¿Hay factores externos no controlados? [listar como supuestos]
- ¿Si A1.1.1 + A1.1.2 + A1.1.3 se cumplen al 100%, R1.1 se logra? SI
```

### Acciones por resultado con indicadores de avance

Cada resultado DEBE incluir las acciones concretas que lo produciran. Y cada accion
DEBE tener un indicador de avance que permita medir su progreso durante la ejecucion.

**Estructura obligatoria por accion:**

| Campo | Descripcion | Ejemplo |
|-------|-------------|---------|
| **Accion** | Que se va a hacer (verbo en infinitivo) | Implementar sistema de riego por goteo |
| **Indicador de avance** | Como se mide el progreso | % de parcelas con sistema instalado |
| **Meta** | Valor cuantitativo esperado | 80% de parcelas al mes 18 |
| **Medio de verificacion** | Donde se comprueba | Registro fotografico + actas de entrega |
| **Responsable** | Quien ejecuta | Ingeniero agronomo del proyecto |

**Reglas para indicadores de avance:**

1. **Cuantitativo siempre que sea posible**: numeros, porcentajes, cantidades
   - BIEN: "75% de productores completaron 3 de 4 modulos"
   - MAL: "productores satisfechos con la capacitacion"
2. **Medible durante la ejecucion** (no solo al final): debe permitir seguimiento trimestral
3. **Directamente vinculado a la accion**: no mide otra cosa
4. **Con meta y plazo**: "X unidades para el mes Y"
5. **Verificable**: existe un documento, registro o instrumento que lo comprueba

**Tipos de indicadores de avance:**

| Tipo | Uso | Ejemplo |
|------|-----|---------|
| De producto (output) | Mide entregables concretos | Nro. sistemas de riego instalados |
| De proceso | Mide pasos completados | % de modulos de capacitacion impartidos |
| De cobertura | Mide alcance en beneficiarios | Nro. familias atendidas / total familias |
| De calidad | Mide estandar del entregable | % de sistemas funcionando sin fallas a 3 meses |

### Verbos permitidos para resultados

Los resultados se redactan como estados alcanzados:
- **Mejorado/a**, **Incrementado/a**, **Fortalecido/a**, **Establecido/a**
- **Reducido/a**, **Operativo/a**, **Funcionando**, **Disponible**
- **Capacitado/a** (como estado, no como actividad)

### Verbos PROHIBIDOS (son de actividades, no de resultados)

- Construir, implementar, ejecutar, realizar, organizar, contratar
- Comprar, instalar, elaborar, disenar, formular, gestionar

## 4. Formato de Salida (Markdown con headings obligatorios)

IMPORTANTE: El LLM DEBE usar los headings exactos. El extractor canonico
(`_extract_resultados_por_oe` en memory/services.py) busca patrones como
"Resultados OE1", "OE1:", o items bajo headings de OE.

```markdown
## Resultados Esperados del Proyecto

### Resultados OE1

OE1: [COPIA TEXTUAL del OE1 canonico]

**R1.1: [Resultado concreto, observable, medible — estado alcanzado]**

Acciones para lograr R1.1:

| Accion | Indicador de avance | Meta | Medio de verificacion | Responsable |
|--------|---------------------|------|----------------------|-------------|
| A1.1.1: [accion concreta] | [como se mide el progreso] | [valor + plazo] | [documento/registro] | [quien] |
| A1.1.2: [accion concreta] | [como se mide el progreso] | [valor + plazo] | [documento/registro] | [quien] |

**R1.2: [Resultado concreto, observable, medible — estado alcanzado]**

Acciones para lograr R1.2:

| Accion | Indicador de avance | Meta | Medio de verificacion | Responsable |
|--------|---------------------|------|----------------------|-------------|
| A1.2.1: [accion concreta] | [como se mide el progreso] | [valor + plazo] | [documento/registro] | [quien] |

### Resultados OE2

OE2: [COPIA TEXTUAL del OE2 canonico]

**R2.1: [Resultado concreto, observable, medible]**

Acciones para lograr R2.1:

| Accion | Indicador de avance | Meta | Medio de verificacion | Responsable |
|--------|---------------------|------|----------------------|-------------|
| A2.1.1: [accion concreta] | [como se mide el progreso] | [valor + plazo] | [documento/registro] | [quien] |

### Resultados OE3

OE3: [COPIA TEXTUAL del OE3 canonico]

**R3.1: [Resultado concreto, observable, medible]**

Acciones para lograr R3.1:

| Accion | Indicador de avance | Meta | Medio de verificacion | Responsable |
|--------|---------------------|------|----------------------|-------------|
| A3.1.1: [accion concreta] | [como se mide el progreso] | [valor + plazo] | [documento/registro] | [quien] |

### Tabla resumen de resultados

| OE | Resultado | Descripcion | Indicador de logro del resultado | Medio de verificacion |
|---|---|---|---|---|
| OE1 | R1.1 | [descripcion] | [indicador SMART] | [fuente] |
| OE1 | R1.2 | [descripcion] | [indicador SMART] | [fuente] |
| OE2 | R2.1 | [descripcion] | [indicador SMART] | [fuente] |
| ... | ... | ... | ... | ... |

### Tabla consolidada de acciones con indicadores de avance

| Resultado | Accion | Indicador de avance | Meta | Plazo | Medio verificacion |
|-----------|--------|---------------------|------|-------|--------------------|
| R1.1 | A1.1.1 | [indicador cuantitativo] | [valor] | Mes [X] | [fuente] |
| R1.1 | A1.1.2 | [indicador cuantitativo] | [valor] | Mes [X] | [fuente] |
| R1.2 | A1.2.1 | [indicador cuantitativo] | [valor] | Mes [X] | [fuente] |
| R2.1 | A2.1.1 | [indicador cuantitativo] | [valor] | Mes [X] | [fuente] |
| ... | ... | ... | ... | ... | ... |

### Validacion de resultados

**Checks:**
- Cada OE tiene entre 1 y 3 resultados
- Ningun resultado es una actividad disfrazada
- Todos los resultados son observables y medibles
- Todos los OEs tienen al menos un resultado
- Total de resultados entre 5 y 15
- **Cada accion tiene un indicador de avance cuantitativo**
- **Cada indicador de avance tiene meta y plazo**
- **Cada accion tiene medio de verificacion concreto**
- **Ninguna accion queda sin forma de medir su progreso**
- **CONVERGENCIA: Para cada resultado, si TODAS sus acciones se cumplen al 100%, el resultado esta garantizado**
- **SUFICIENCIA: No faltan acciones para producir el resultado**
- **NECESIDAD: No hay acciones irrelevantes que no contribuyan al resultado**
```

## 5. Ejemplo Completo

### Input (OEs canonicos)

- OE1: Mayor retencion de humedad en los suelos
- OE2: Mayor disponibilidad de agua para riego
- OE3: Mejorado conocimiento tecnico sobre practicas agricolas adaptadas al clima

### Output (Resultados con acciones e indicadores de avance)

**R1.1: Parcelas agricolas familiares con cobertura vegetal protectora establecida**

| Accion | Indicador de avance | Meta | Medio verificacion | Responsable |
|--------|---------------------|------|--------------------|-------------|
| A1.1.1: Distribuir plantines de cobertura a familias | Nro. familias que recibieron plantines | 350 familias al Mes 6 | Actas de entrega firmadas | Tecnico agronomo |
| A1.1.2: Asistir en siembra de cobertura en parcelas | % de parcelas con cobertura establecida | 80% al Mes 12 | Registro fotografico + GPS | Promotor local |

**R1.2: Productores aplicando tecnicas de conservacion de humedad edafica**

| Accion | Indicador de avance | Meta | Medio verificacion | Responsable |
|--------|---------------------|------|--------------------|-------------|
| A1.2.1: Realizar talleres de mulching y zanjas de infiltracion | Nro. talleres completados / total programados | 12/12 talleres al Mes 9 | Listas de asistencia | Capacitador |
| A1.2.2: Establecer parcelas demostrativas | Nro. parcelas demostrativas operativas | 5 parcelas al Mes 8 | Informe tecnico trimestral | Ing. agronomo |

**R2.1: Sistema de riego comunitario rehabilitado y operativo**

| Accion | Indicador de avance | Meta | Medio verificacion | Responsable |
|--------|---------------------|------|--------------------|-------------|
| A2.1.1: Rehabilitar infraestructura de captacion y conduccion | % de avance fisico de obra | 100% al Mes 15 | Informe de supervision | Ing. civil |
| A2.1.2: Instalar sistema de distribucion parcelaria | Nro. parcelas conectadas / total previstas | 200/250 al Mes 18 | Actas de recepcion | Comite de riego |

**R3.1: Productores con capacidades tecnicas mejoradas en agricultura resiliente**

| Accion | Indicador de avance | Meta | Medio verificacion | Responsable |
|--------|---------------------|------|--------------------|-------------|
| A3.1.1: Implementar programa de formacion modular (4 modulos) | % de productores que completaron 3+ modulos | 75% al Mes 12 | Certificados + evaluaciones | Coordinador capacitacion |
| A3.1.2: Realizar intercambios de experiencias con productores exitosos | Nro. intercambios realizados | 3 intercambios al Mes 15 | Informes + fotografias | Tecnico social |

## 6. Medicion de Logro del Resultado

Cada resultado esperado DEBE incluir un mecanismo explicito para determinar
si se logro o no. Esto es distinto del indicador de avance de las acciones
(que mide el progreso de lo que se HACE). El indicador de logro del resultado
mide si el CAMBIO ESPERADO efectivamente ocurrio.

### Estructura obligatoria por resultado

| Campo | Descripcion | Ejemplo |
|-------|-------------|---------|
| **Indicador de logro** | Que medimos para saber si el resultado se alcanzo | % de parcelas con rendimiento >2 ton/ha |
| **Linea base (T0)** | Valor antes del proyecto ("Se levantara linea base") | Se levantara linea base (T0) |
| **Meta (T2)** | Valor esperado al final del proyecto | 70% de parcelas superan 2 ton/ha |
| **Umbral de exito** | Valor minimo para considerar el resultado LOGRADO | >=60% = logrado; <60% = no logrado |
| **Metodo de medicion** | Como se recolecta el dato | Medicion de campo en muestra de 100 parcelas |
| **Momento de medicion** | Cuando se mide | T0 (mes 1), T1 (mes 12), T2 (mes 24) |
| **Responsable** | Quien mide | Equipo de M&E del proyecto |

### Escala de logro

Para cada resultado, al momento de la evaluacion final (T2), se clasifica:

| Nivel | Criterio | Accion |
|-------|----------|--------|
| **Logrado** | Meta alcanzada o superada (>=100% de la meta) | Documentar como exito |
| **Parcialmente logrado** | Entre umbral de exito y meta (60-99%) | Analizar barreras, documentar lecciones |
| **No logrado** | Por debajo del umbral de exito (<60%) | Analizar causas, replantear estrategia |

### Formato de salida para medicion de logro

Bajo cada resultado en el formato de salida, DEBE incluirse:

```markdown
**Medicion de logro de R1.1:**
- Indicador: [que se mide]
- Linea base: Se levantara linea base (T0)
- Meta T2: [valor cuantitativo]
- Umbral de exito: [valor minimo para considerar logrado]
- Metodo: [como se mide]
- Momentos: T0 (Mes 1), T1 (Mes 12), T2 (Mes 24)
```

### Regla critica

- NUNCA se inventa la linea base — siempre "Se levantara linea base (T0)"
- El umbral de exito DEBE ser explicito (no vago: "si mejora algo")
- La meta DEBE ser cuantitativa (no "mejorar la situacion")
- El metodo de medicion DEBE ser concreto y realista dado el presupuesto de M&E

## 7. Reglas de Negocio

- Los OEs se copian TEXTUALMENTE de datos canonicos (regla C18).
- Los resultados deben ser coherentes con el presupuesto y la duracion del proyecto.
- Cada resultado debe poder verificarse con al menos un indicador SMART.
- **Cada resultado DEBE incluir las acciones concretas que lo producen.**
- **Cada accion DEBE tener un indicador de avance cuantitativo con meta y plazo.**
- **Una accion sin indicador de avance NO es aceptable** — es el equivalente de un cheque sin fondos.
- Los indicadores de avance deben ser medibles durante la ejecucion (seguimiento trimestral), no solo al final.
- Los resultados alimentan directamente la formulacion de actividades (skill F5.3):
  cada actividad se justifica como MEDIO para lograr un resultado especifico.
- Los resultados alimentan el logframe: fila de Resultados (nivel intermedio entre OEs y Actividades).
- La tabla consolidada de acciones con indicadores de avance es OBLIGATORIA.
- PROHIBIDO: resultados genericos ("comunidad fortalecida"), vagos ("mejora del bienestar")
  o que repitan textualmente el OE sin agregar especificidad.
- PROHIBIDO: acciones sin forma de medir su progreso ("realizar talleres" sin decir cuantos, para cuando, medido como).
- **CONVERGENCIA OBLIGATORIA**: Para cada resultado, el conjunto de acciones debe ser SUFICIENTE
  (si todas se cumplen al 100%, el resultado se logra), NECESARIO (no hay acciones irrelevantes)
  y PROPORCIONAL (el esfuerzo corresponde al resultado). Si la convergencia no se cumple,
  agregar acciones faltantes o mover factores externos a supuestos del logframe.
- La validacion de convergencia es OBLIGATORIA bajo cada resultado en el formato de salida.

## 7. Estandar de Calidad

- Extension minima: 1000 palabras
- Cada resultado con parrafo introductorio (80+ palabras) y parrafo analitico (100+ palabras)
- Tono: consultor senior PCM/EuropeAid
- La tabla resumen es OBLIGATORIA
- PROHIBIDO: frases genericas, resultados sin indicadores, actividades disfrazadas

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- NUNCA tablas de texto con "|" como separador en el documento final
