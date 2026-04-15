---
name: skill-doc-preliminares
description: >
  Genera las secciones preliminares del documento de tesis: portada, pagina de aprobacion,
  declaracion de autoria, dedicatoria, resumen ejecutivo (LLM), glosario de terminos,
  lista de figuras/tablas, e indice general. Combina plantillas automaticas con generacion
  LLM para el resumen ejecutivo. Requiere metadatos de autoria del usuario.
type: skill_documento
version: 1.0.0

capitulo: "prelim"
word_target: 2000
tablas_requeridas:
  - "Indice general con numeros de pagina"
  - "Lista de tablas (65+)"
  - "Lista de figuras (15+)"
  - "Glosario de terminos y siglas (20+ entradas)"
rag_budget: 3000

requires:
  - Keys.TITULO
  - Keys.OG_FINAL
  - Keys.PROBLEMA
  - Keys.F11_TESIS_METADATA
  - Keys.OES_FINALES
  - Keys.DONDE
  - Keys.QUIEN_QUE
  - Keys.SOLUCION_FINAL_TEXTO

provides:
  - "(chapter text stored in document buffer, not DataBus)"

interaction_type: input_required
rag_sources:
  - "pcm_knowledge"
  - "project_history"
---

# Skill Doc Preliminares

## 1. Proposito

Generar todas las secciones preliminares del documento de tesis academica. Incluye 8 secciones:

1. **Portada** (auto): Titulo, autor, director, institucion, fecha, programa de maestria.
2. **Pagina de aprobacion** (auto): Tribunal evaluador con campos [PENDIENTE] para nombres.
3. **Declaracion de autoria y originalidad** (auto): Texto legal estandar con nombre del autor.
4. **Dedicatoria y agradecimientos** (auto): Placeholder personalizable por el usuario.
5. **Resumen ejecutivo** (LLM): 350 palabras sintetizando problema, metodologia, resultados esperados, conclusiones. Incluye 5 palabras clave y abstract en ingles.
6. **Glosario de terminos, siglas y abreviaturas** (auto): Extraido automaticamente de todos los capitulos.
7. **Lista de figuras, tablas y graficos** (auto): Indices generados post-compilacion.
8. **Indice general** (auto): Tabla de contenidos jerarquica con numeracion de paginas.

El usuario DEBE proporcionar: nombre completo del autor, nombre del director de tesis, institucion academica, programa de maestria, y ano de presentacion. Estos datos se almacenan en `Keys.F11_TESIS_METADATA`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.TITULO` (`proyecto.titulo`) | `str` | Titulo completo del proyecto/tesis |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General definitivo |
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central identificado |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos finales |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Localizacion geografica del proyecto |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Solucion final seleccionada |
| `Keys.F11_TESIS_METADATA` (`datos.f11.tesis_metadata`) | `dict` | Metadatos de autoria (autor, director, institucion, programa, ano) |

### Provides (outputs)

| Salida | Tipo | Descripcion |
|---|---|---|
| Secciones preliminares | document buffer | 8 secciones renderizadas en el documento DOCX |

## 3. Prompt Especializado — Resumen Ejecutivo (LLM)

```
SECCION: RESUMEN EJECUTIVO / ABSTRACT
EXTENSION: 350 palabras (espanol) + 350 palabras (ingles)
CLAVES DATABUS:
  Keys.TITULO — titulo completo del proyecto
  Keys.PROBLEMA — problema central
  Keys.OG_FINAL — objetivo general
  Keys.OES_FINALES — lista de objetivos especificos
  Keys.SOLUCION_FINAL_TEXTO — solucion seleccionada
  Keys.DONDE — localizacion geografica
  Keys.QUIEN_QUE — poblacion objetivo

INSTRUCCIONES:
Genera un resumen ejecutivo academico estructurado en 4 bloques:

1. CONTEXTO Y PROBLEMA (80 palabras): Describir el problema central "{PROBLEMA}" que
   afecta a "{QUIEN_QUE}" en "{DONDE}". Incluir una cifra cuantitativa de magnitud.

2. OBJETIVO Y METODOLOGIA (80 palabras): Presentar el objetivo general "{OG_FINAL}".
   Mencionar el enfoque metodologico (cuasi-experimental / mixto segun corresponda),
   la unidad de analisis y el horizonte temporal del proyecto.

3. RESULTADOS ESPERADOS (100 palabras): Sintetizar los {len(OES_FINALES)} objetivos
   especificos y sus resultados esperados principales. Incluir al menos 2 indicadores
   cuantitativos con metas concretas.

4. CONCLUSIONES Y RELEVANCIA (90 palabras): Contribucion esperada al campo academico
   y a la practica del desarrollo. Alineacion con instrumentos EU y ODS relevantes.

PALABRAS CLAVE: Generar exactamente 5 palabras clave en espanol, separadas por punto y coma.
   Deben cubrir: tema central, metodologia, poblacion, ubicacion, marco teorico.

ABSTRACT (INGLES): Traducir el resumen completo al ingles academico. Mantener estructura
   identica. Incluir 5 keywords en ingles.

FORMATO:
- Parrafo unico continuo para el resumen (sin subtitulos internos)
- Palabras clave en linea separada despues del resumen
- Abstract como seccion separada con Keywords

PROHIBIDO:
- Frases de relleno ("Es importante mencionar...", "Cabe destacar...")
- Lenguaje vago o generico — todo debe ser especifico al proyecto
- Repetir el titulo textualmente como primera oracion
```

## 4. Secciones Automaticas (Templates)

### 4.1 Portada

```
Campos requeridos de F11_TESIS_METADATA:
- titulo: Keys.TITULO
- autor: F11_TESIS_METADATA["autor"]
- director: F11_TESIS_METADATA["director"]
- institucion: F11_TESIS_METADATA["institucion"]
- programa: F11_TESIS_METADATA["programa"]
- ano: F11_TESIS_METADATA["ano"]
- ciudad: extraer de Keys.DONDE

Formato: Centrado, Times New Roman 14pt titulo, 12pt demas campos.
Incluir logo institucional si disponible.
```

### 4.2 Pagina de Aprobacion

```
Texto estandar:
"El presente trabajo de grado titulado '{TITULO}' presentado por {AUTOR}
para optar al titulo de {PROGRAMA}, ha sido aprobado por el siguiente tribunal:"

Tribunal:
- Presidente: [PENDIENTE — completar manualmente]
- Primer vocal: [PENDIENTE — completar manualmente]
- Segundo vocal: [PENDIENTE — completar manualmente]
- Director de tesis: {DIRECTOR}

Fecha de defensa: [PENDIENTE]
```

### 4.3 Declaracion de Autoria

```
Texto legal:
"Yo, {AUTOR}, declaro que el presente trabajo de investigacion titulado '{TITULO}'
es de mi autoria y que los resultados obtenidos son producto de mi investigacion
personal, con el apoyo de mi director de tesis {DIRECTOR}. Declaro que este trabajo
no ha sido previamente presentado para la obtencion de otro grado academico. Las
fuentes bibliograficas utilizadas han sido debidamente citadas siguiendo la norma
APA 7ma edicion."

Firma: ________________________
{AUTOR}
C.I.: [PENDIENTE]
Fecha: {ANO}
```

### 4.4 Glosario

```
Fuentes para el glosario:
- Siglas de marcos EU: IVCDCI, EU-LAC, PCM, GCP, ROM, MEAL, SMART
- Siglas del proyecto: OG, OE, RE, IOV, VD, VI
- Terminos tecnicos: Marco Logico, Arbol de Problemas, Operacionalizacion,
  Linea Base, Endline, Teoria del Cambio
- Siglas nacionales: INE, PDES, ODS, BID
- Minimo 20 entradas ordenadas alfabeticamente

Formato tabla: | Sigla/Termino | Significado completo |
```

## 5. Reglas de Calidad

1. El resumen ejecutivo debe ser autocontenido — un lector debe entender el proyecto completo solo con el resumen
2. Las 5 palabras clave deben ser terminos de busqueda academica efectivos (no genericos)
3. El abstract en ingles debe ser una traduccion academica, no literal
4. Todos los campos [PENDIENTE] deben estar claramente marcados para completar manualmente
5. El glosario debe incluir TODOS los terminos tecnicos usados en el documento (minimo 20)
6. El indice debe reflejar exactamente la estructura de 13 capitulos + anexos

## 6. Validacion

- [ ] Resumen ejecutivo = 350 +/- 20 palabras
- [ ] Abstract en ingles presente y coherente
- [ ] 5 palabras clave en espanol + 5 keywords en ingles
- [ ] Glosario con 20+ entradas
- [ ] Todos los campos de autoria completados o marcados [PENDIENTE]
- [ ] Indice con 13 capitulos + preliminares + referencias + anexos
