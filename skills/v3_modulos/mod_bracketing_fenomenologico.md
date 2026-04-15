---
name: mod-bracketing-fenomenologico
description: >
  Define protocolo de bracketing (epoche) y analisis de estructuras esenciales para diseños fenomenologicos en Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L04, L08]
requiere_modulos: [mod-saturacion-teorica]
opcional_con: [mod-codificacion-tematica]

requires:
  - Keys.PROBLEMA
  - Keys.QUIEN_QUE
  - Keys.OES_FINALES

provides:
  - Keys.INV_CODIFICACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Bracketing Fenomenologico

## 1. Proposito

Este modulo genera la seccion de procedimiento fenomenologico del Capitulo III para estudios que buscan comprender la esencia de la experiencia vivida. Cubre el bracketing (epoche husserliana), la reduccion fenomenologica, el analisis de unidades de significado (Giorgi, 2009), la identificacion de estructuras esenciales y la validacion por participantes. Es especifico para diseños fenomenologicos descriptivos (L04, Moustakas 1994) y fenomenologicos hermeneuticos (L08, van Manen 1990/2014), donde el objetivo es acceder al significado subjetivo de la experiencia sin imponerle marcos teoricos previos.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion y fenomeno vivido |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_CODIFICACION` (`datos.inv.codificacion`) | `dict` | Contribuye a codificacion con: procedimiento fenomenologico, unidades de significado, estructura esencial |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion fenomenologica con PhD y 15+ años de experiencia. Dominas la fenomenologia descriptiva de Husserl/Moustakas (1994), la fenomenologia hermeneutica de van Manen (1990/2014), el metodo de Giorgi (2009) para analisis de unidades de significado y el metodo de Colaizzi (1978). Has publicado estudios fenomenologicos en revistas indexadas y supervisado tesis doctorales con este enfoque.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Poblacion y fenomeno: {quien_que}
Objetivos especificos:
{oes_finales_enumerados}

=== TAREA ===
Genera la seccion de PROCEDIMIENTO FENOMENOLOGICO para el Cap III.

=== INSTRUCCIONES ===
1. EPOCHE / BRACKETING:
   - Definir que presupuestos del investigador deben suspenderse:
     * Conocimientos teoricos previos sobre el fenomeno
     * Experiencias personales relacionadas
     * Juicios de valor y expectativas sobre los resultados
   - Procedimiento de bracketing:
     * Escritura de un memo pre-investigativo: "Que creo saber sobre este fenomeno"
     * Revision periodica del memo durante la recoleccion de datos
     * Supervision con director para verificar suspension de juicios
   - Diferencia entre bracketing husserliano (suspension total) y hermeneutico (reconocimiento de pre-comprension)

2. METODO DE ANALISIS FENOMENOLOGICO (elegir Giorgi o Colaizzi):

   OPCION A — Metodo de Giorgi (2009):
   a) Lectura global de la descripcion completa para captar el sentido general
   b) Division del texto en unidades de significado (meaning units) marcando transiciones de sentido
   c) Transformacion de cada unidad del lenguaje del participante al lenguaje disciplinar
   d) Sintesis de las unidades transformadas en una estructura descriptiva del fenomeno
   e) Identificacion de los constituyentes esenciales (invariantes)

   OPCION B — Metodo de Colaizzi (1978):
   a) Lectura repetida de las transcripciones
   b) Extraccion de declaraciones significativas (significant statements)
   c) Formulacion de significados (formulated meanings)
   d) Agrupacion en clusters de temas
   e) Descripcion exhaustiva del fenomeno
   f) Reduccion a la estructura fundamental
   g) Validacion con participantes (member checking)

3. UNIDADES DE SIGNIFICADO:
   - Criterio de demarcacion: cambio de sentido o tema en el discurso del participante
   - Ejemplo operacional de como se identifica una unidad de significado
   - Transformacion: de lenguaje cotidiano a lenguaje fenomenologico-disciplinar
   - Tabla ejemplo: declaracion original | unidad de significado | significado formulado

4. ESTRUCTURA ESENCIAL (ESENCIA):
   - Que es una estructura esencial: los aspectos sin los cuales el fenomeno dejaria de ser lo que es
   - Como se identifica: a traves de la variacion imaginativa libre (imaginative free variation)
   - Resultado esperado: descripcion textural (que se experimenta) + descripcion estructural (como se experimenta)
   - Sintesis textural-estructural: la esencia del fenomeno vivido

5. VALIDACION CON PARTICIPANTES (member checking):
   - Devolucion de descripciones a 3-5 participantes clave
   - Formato: sesion de 30-60 minutos donde leen su descripcion y la estructura general
   - Pregunta clave: "¿Esto captura la esencia de su experiencia?"
   - Incorporacion de correcciones y matices aportados

=== REGLAS ===
- PROHIBIDO aplicar categorias teoricas ANTES del bracketing — la epoche precede al analisis
- Las unidades de significado deben extraerse del lenguaje del participante, no del investigador
- La variacion imaginativa libre es OBLIGATORIA para identificar la estructura esencial
- El member checking es obligatorio en fenomenologia descriptiva (Moustakas, 1994)
- Referenciar a Moustakas (1994), Giorgi (2009) o van Manen (2014) segun el subtipo
```

## 4. Schema JSON de Respuesta
```json
{
  "bracketing": {
    "tipo": "husserliano|hermeneutico",
    "presupuestos_suspendidos": [
      "Conocimientos teoricos previos sobre el fenomeno",
      "Experiencias personales del investigador",
      "Expectativas sobre resultados"
    ],
    "procedimiento": [
      "Redaccion de memo pre-investigativo: presupuestos explicitos",
      "Revision del memo antes de cada entrevista",
      "Supervision quincenal con director de tesis",
      "Diario reflexivo de bracketing durante todo el proceso"
    ],
    "memo_preinvestigativo": "Documento de 2-3 paginas con creencias y experiencias del investigador sobre el fenomeno"
  },
  "metodo_analisis": {
    "nombre": "Metodo modificado de Giorgi (2009)",
    "fases": [
      {"numero": 1, "nombre": "Lectura global", "descripcion": "Leer cada descripcion completa sin marcar, para captar el sentido general"},
      {"numero": 2, "nombre": "Division en unidades de significado", "descripcion": "Releer marcando cada transicion de sentido"},
      {"numero": 3, "nombre": "Transformacion", "descripcion": "Reformular cada unidad en lenguaje fenomenologico disciplinar"},
      {"numero": 4, "nombre": "Sintesis individual", "descripcion": "Estructura descriptiva del fenomeno para cada participante"},
      {"numero": 5, "nombre": "Estructura esencial", "descripcion": "Constituyentes invariantes a traves de variacion imaginativa"}
    ]
  },
  "unidades_significado": {
    "criterio_demarcacion": "Cambio tematico o de sentido en el discurso del participante",
    "ejemplo": {
      "declaracion_original": "Cuando me dijeron que tenia que irme, senti que el mundo se me venia encima...",
      "unidad_significado": "Reaccion emocional ante la noticia de desplazamiento",
      "significado_formulado": "La experiencia de desplazamiento forzado se vive como un derrumbe existencial subito"
    },
    "transformacion_lenguaje": "Del lenguaje cotidiano al fenomenologico-disciplinar, preservando la vivencia"
  },
  "estructura_esencial": {
    "descripcion_textural": "QUE experimentan: contenido de la experiencia vivida",
    "descripcion_estructural": "COMO lo experimentan: condiciones y contexto de la vivencia",
    "sintesis": "Integracion textural-estructural que revela la esencia del fenomeno",
    "variacion_imaginativa": "Procedimiento de eliminacion sistematica de atributos para identificar los invariantes"
  },
  "validacion_participantes": {
    "n_participantes": "3-5 informantes clave",
    "formato": "Sesion individual de 30-60 minutos",
    "pregunta_clave": "¿Esta descripcion captura la esencia de su experiencia?",
    "incorporacion": "Ajustes y matices se integran en la estructura final"
  }
}
```

## 5. Reglas de Validacion

- `bracketing.procedimiento` debe incluir minimo 3 acciones concretas
- `bracketing.memo_preinvestigativo` debe estar presente (no vacio)
- `metodo_analisis.fases` debe tener minimo 5 fases para Giorgi o 7 para Colaizzi
- `unidades_significado.ejemplo` debe incluir los 3 componentes (declaracion, unidad, significado)
- `estructura_esencial` debe incluir tanto la descripcion textural como la estructural
- `validacion_participantes.n_participantes` debe ser minimo 3
- Si el diseño es L04 (fenomenologia descriptiva), `bracketing.tipo` debe ser "husserliano"
- Si el diseño es L08 (fenomenologia hermeneutica), `bracketing.tipo` debe ser "hermeneutico"
