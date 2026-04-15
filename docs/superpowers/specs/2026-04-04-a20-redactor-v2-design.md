# A20 Redactor v2 — Spec de Diseno

> Fecha: 2026-04-04
> Estado: Aprobado por usuario
> Scope: Reescritura del agente A20_redactor para generar documentos Word
> profesionales desde plantillas .docx con metadatos embebidos.

---

## 1. Problema

El redactor actual (v1) genera texto plano sin formato. El documento Word
de salida no tiene estilos, tablas reales, ni jerarquia visual. Las 87
secciones de la plantilla `Indice_Por_DEFECTO.docx` salen como parrafos
planos en estilo "Normal". Ademas, todas las secciones pasan por el LLM
(4.7M tokens, ~$15 USD por corrida).

## 2. Solucion

Reescribir A20 con arquitectura modular de 5 archivos, 3 canales de
generacion por tipo de contenido, motor Word dedicado, y validador
interno con reintento.

## 3. Principios Obligatorios

**P1 — RAG de 2 capas para TODA busqueda de datos:**
El redactor NUNCA busca datos por codigo de clave. Toda busqueda pasa por:
- Nivel 1 (Agent Discovery): `discover_agents(query)` — encuentra QUE agente
  tiene la informacion buscada, leyendo `agent_description` y `agent_role_tags`
- Nivel 2 (Data Retrieval): `retrieve_data(filename)` — extrae datos
  especificos con `narrative_hint` y `tag`
Los terminos de busqueda vienen de `[BUSCAR_EN_MEMORIA]` de cada placeholder.

**P2 — Plantilla proporcionada por el Orquestador:**
El redactor NO decide que plantilla usar. El orquestador le pasa la ruta
al invocar al agente. Si no recibe ruta, ESCALA al orquestador pidiendo:
```
RAG_FAIL_TOTAL {
  agent_id: "A13",
  dato_buscado: "ruta de la plantilla .docx asignada por el orquestador",
  accion_sugerida: "solicitar al orquestador la plantilla del programa"
}
```
En modo CLI, se recibe via `--template`. En modo orquestado, el orquestador
pasa `template_path` en los inputs.

**P3 — Formato APA 7ma edicion:**
Todo el documento de salida respeta APA 7:
- Fuente: Times New Roman 12pt para texto, 11pt para tablas
- Interlineado: doble espacio para narrativas, simple para tablas
- Margenes: 2.54cm (1 pulgada) en todos los lados
- Titulos: 5 niveles APA (centrado negrita, alineado izq negrita,
  alineado izq negrita cursiva, indentado negrita, indentado negrita cursiva)
- Tablas: formato APA (sin bordes verticales, solo 3 lineas horizontales:
  arriba del encabezado, debajo del encabezado, al final de la tabla)
- Figuras: titulo arriba en cursiva, nota debajo
- Citas: formato (Autor, Ano) en texto, lista de referencias al final
- Numeros: escritos con cifras a partir de 10, palabras del 1 al 9

**P4 — Respetar estructura de la plantilla:**
El redactor NO modifica la jerarquia de titulos de la plantilla. Lee los
estilos Word del parrafo titulo (Heading 1/2/3 o la numeracion 1.1, 1.1.1)
y los preserva exactamente. Solo reemplaza los parrafos de metadatos
`[META:...]` con contenido generado, dejando intactos los titulos.

El validador verifica post-escritura que:
- Los titulos originales siguen en su posicion correcta
- No se insertaron ni eliminaron titulos
- La numeracion de secciones no cambio

---

## 4. Arquitectura de Modulos

```
A20_redactor/
  agent.py              — Orquestador interno (coordina flujo)
  template_parser.py    — Lee .docx, extrae placeholders con metadatos
  content_generator.py  — 3 canales de generacion por tipo
  docx_writer.py        — Motor Word: estilos, tablas, parrafos, formato
  validator.py          — Valida antes de escribir, reintenta si falla
  ai_service.py         — Cliente LLM (sin cambios)
  data_store.py         — Persistencia + RAG 2 capas (sin cambios)
  canonical_keys.py     — Sin cambios
  run.py                — CLI con --template y --output
  skills/               — Sin cambios
```

### Responsabilidades:
- `template_parser.py`: solo lee y parsea, no genera ni escribe
- `content_generator.py`: decide el canal y produce contenido
- `docx_writer.py`: solo recibe contenido + tipo y escribe con formato
- `validator.py`: recibe contenido + metadata, aprueba o rechaza
- `agent.py`: coordina: parsear -> buscar RAG -> generar -> validar -> escribir

## 4. Tres Canales de Generacion

### Canal 1 — tabla_estructurada (47 secciones, SIN LLM)
- Busca datos en memoria RAG (discover_agents + retrieve_data)
- Recibe datos JSON (listas, dicts) de la memoria
- `content_generator` estructura como {headers: [...], rows: [[...]]}
- `docx_writer` convierte a tabla Word real con bordes y formato
- Si no hay datos suficientes: marca [PENDIENTE: datos insuficientes]
- Cero tokens LLM consumidos

### Canal 2 — narrativa_con_datos (16 secciones, LLM + datos)
- Busca datos en memoria RAG
- Inyecta datos textuales en prompt del LLM
- LLM redacta integrando datos (C18: copia textual obligatoria)
- Validador verifica que datos aparezcan palabra por palabra
- `docx_writer` escribe parrafos formateados

### Canal 3 — narrativa_generada (24 secciones, LLM libre)
- Busca contexto general en memoria RAG
- LLM genera texto analitico/argumentativo
- Validador verifica extension y coherencia
- `docx_writer` escribe parrafos formateados

### Consumo estimado:
| Canal | Secciones | Llamadas LLM | Tokens |
|-------|-----------|--------------|--------|
| Canal 1 | 47 | 0 | 0 |
| Canal 2 | 16 | 16-32 | ~800K |
| Canal 3 | 24 | 24-48 | ~1.2M |
| Total | 87 | 40-80 | ~2M |

Reduccion: de 4.7M a ~2M tokens (57% menos).

## 5. Motor Word (`docx_writer.py`)

### Formato APA 7ma Edicion — Estilos de texto:

**Pagina:**
- Margenes: 2.54cm (1 pulgada) todos los lados
- Tamano: A4
- Numeracion de pagina: esquina superior derecha

**5 niveles de titulo APA 7:**
- Nivel 1: Centrado, Negrita (Capitulos: CAPITULO 1, PRELIMINARES, ANEXOS)
- Nivel 2: Alineado izquierda, Negrita (Secciones: 1.1, 2.1)
- Nivel 3: Alineado izquierda, Negrita Cursiva (Subsecciones: 1.1.1)
- Nivel 4: Indentado 1.27cm, Negrita, punto final (Sub-sub: 1.1.1.1.)
- Nivel 5: Indentado 1.27cm, Negrita Cursiva, punto final

**Texto narrativo:**
- Fuente: Times New Roman 12pt
- Interlineado: doble espacio (2.0)
- Sangria primera linea: 1.27cm (0.5 pulgada)
- Sin espacio extra entre parrafos

### Constructor de tablas APA 7:
```python
def write_table(doc, title: str, headers: list[str],
                rows: list[list[str]], note: str = None) -> Table:
```
- Titulo: arriba de la tabla, cursiva, Times New Roman 12pt
  Ej: "Tabla 1. Matriz de Marco Logico del Proyecto"
- Solo 3 lineas horizontales: arriba encabezado, debajo encabezado,
  al final de la tabla. SIN bordes verticales.
- Encabezado: negrita, centrado
- Celdas: Times New Roman 11pt, interlineado simple
- Nota: debajo de la tabla, "Nota. " en cursiva + texto normal
- Auto-numeracion: Tabla 1, Tabla 2, ... (contador interno)

### Constructor de parrafos:
```python
def write_narrative(doc, text: str) -> list[Paragraph]:
```
- Limpia artefactos markdown (**bold**, ##, ```, ---)
- Convierte **negrita** a runs con bold=True
- Convierte *cursiva* a runs con italic=True
- Respeta saltos de parrafo (doble newline)
- Aplica Times New Roman 12pt, interlineado doble, sangria 1.27cm
- Listas con vinetas -> parrafos con sangria francesa

### Contenido especial:
- Datos numericos: formato consistente (EUR 60,000.00)
- Numeros 1-9 escritos con palabras, >= 10 con cifras (APA 7)
- Texto [PENDIENTE: ...]: resaltado amarillo (WD_COLOR.YELLOW)
- Texto [REQUIERE REVISION]: resaltado naranja
- Citas: formato (Autor, Ano) — el LLM las genera en el texto

## 6. Validador (`validator.py`)

### Checklist por tipo:

| Verificacion | tabla | narr+datos | narr libre |
|---|---|---|---|
| Contenido no vacio | Si | Si | Si |
| Extension min/max palabras | — | Si | Si |
| Datos canonicos copiados textual (C18) | — | Si | — |
| JSON valido con headers+rows | Si | — | — |
| Sin artefactos markdown | Si | Si | Si |
| Sin meta-comentarios | — | Si | Si |

### Flujo:
```
contenido generado
  -> validator.validate(content, placeholder)
     -> APPROVED: pasa a docx_writer
     -> REJECTED {motivo}:
        -> intento < 2: regenerar con feedback del motivo
        -> intento >= 2: escribir con marca [REQUIERE REVISION]
```

Maximo 1 reintento por seccion. Evita loops infinitos.

### Validacion de coherencia global (post-escritura):

Despues de generar TODAS las secciones, el validador hace una pasada
final sobre el documento completo:

1. **Estructura preservada**: Los titulos de la plantilla original
   siguen en su posicion. No se inserto ni elimino ningun titulo.
   La numeracion (1.1, 1.1.1, etc.) no cambio.

2. **Coherencia de datos**: El objetivo general mencionado en la
   seccion 2 es identico al de la seccion 8 (Marco Logico) y al
   de la portada. Los nombres de OEs son consistentes en todo el
   documento.

3. **Formato APA 7**: Verifica que los 5 niveles de titulo estan
   correctamente aplicados, tablas tienen formato APA (3 lineas),
   interlineado doble en narrativas.

4. **Completitud**: Lista de secciones con [PENDIENTE] o
   [REQUIERE REVISION] para que el usuario sepa que falta.

## 7. Template Parser (`template_parser.py`)

Lee .docx y extrae placeholders. Cada placeholder tiene:
- paragraph_index: posicion en el documento
- title: titulo de la seccion (parrafo anterior)
- max_words, min_words: limites de extension
- formato: narrativa | tabla | mixto
- tipo: tabla_estructurada | narrativa_generada | narrativa_con_datos
- buscar_en_memoria: lista de queries para RAG

Detecta parrafos que empiezan con `[META:` y parsea:
- `[META: max=X, min=Y, formato=Z]`
- `[TIPO: tipo_contenido]`
- `[BUSCAR_EN_MEMORIA:]` + lineas `- "termino"`

Este modulo ya existe dentro de agent.py (clase TemplatePlaceholder
y funcion parse_template). Se extrae a archivo separado sin cambios
funcionales.

## 8. Content Generator (`content_generator.py`)

### Interfaz:
```python
class ContentGenerator:
    def generate(self, placeholder, rag_context, project_id) -> GeneratedContent:
        if placeholder.tipo == 'tabla_estructurada':
            return self._canal_tabla(placeholder, rag_context)
        elif placeholder.tipo == 'narrativa_con_datos':
            return self._canal_narrativa_datos(placeholder, rag_context)
        else:
            return self._canal_narrativa_libre(placeholder, rag_context)
```

### GeneratedContent:
```python
@dataclass
class GeneratedContent:
    content_type: str        # 'table' | 'narrative'
    text: str                # para narrativas
    headers: list[str]       # para tablas
    rows: list[list[str]]    # para tablas
    tokens_used: int
    source: str              # 'memory_direct' | 'llm_generated'
```

### Canal 1 — Tablas desde memoria:
- Recibe datos JSON de RAG (listas de dicts, matrices)
- Mapea campos a headers y rows automaticamente
- Si los datos son un dict plano: headers = keys, rows = [values]
- Si es lista de dicts: headers = keys del primer dict, rows = values
- Si es string con " | ": parsea como tabla markdown

### Canal 2 — Narrativa con datos:
- Prompt: "Redacta integrando estos datos TEXTUALMENTE: {datos}"
- Post-proceso: verificar que datos clave aparezcan en el texto

### Canal 3 — Narrativa libre:
- Prompt: "Redacta {seccion} con {min}-{max} palabras. Contexto: {rag}"

## 9. Flujo Completo en agent.py

```
ENTRADA: template_path + project_id

1. template_parser.parse_template(docx_path)
   -> 87 placeholders

2. Para cada placeholder:
   a. RAG 2 capas: buscar datos con BUSCAR_EN_MEMORIA
   b. content_generator.generate(placeholder, contexto)
      -> selecciona canal segun TIPO
   c. validator.validate(contenido, placeholder)
      -> APPROVED: continuar
      -> REJECTED: regenerar 1 vez con feedback
   d. docx_writer escribe al documento

3. docx_writer.save(output_path)

SALIDA: documento_completo.docx
```

## 10. Lo que NO cambia

- ai_service.py: sin cambios
- data_store.py: sin cambios (RAG 2 capas ya funciona cross-agente)
- canonical_keys.py: sin cambios
- skills/*.md: sin cambios (se inyectan al system prompt igual)
- run.py: cambios minimos (ya acepta --template)

## 11. Archivos a crear (nuevos)

1. `template_parser.py` — extraido de agent.py actual
2. `content_generator.py` — nuevo, 3 canales
3. `docx_writer.py` — nuevo, motor Word
4. `validator.py` — nuevo, validador con reintento

## 12. Archivos a reescribir

1. `agent.py` — simplificado: solo coordina los 4 modulos
