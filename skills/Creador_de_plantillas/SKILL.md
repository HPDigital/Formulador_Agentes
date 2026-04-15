---
name: Creador_de_plantillas
description: |
  Skill para crear, evaluar y corregir plantillas DOCX de documentos de proyecto 
  para ONG y financiadores internacionales. Usa RAG semantico de 2 etapas para que 
  cada seccion busque datos diferenciados de la memoria compartida. Genera tablas 
  tematicas con columnas adecuadas al contenido (NO tablas genericas de volcado).
  
  ACTIVAR SIEMPRE cuando el usuario mencione: crear plantilla, evaluar plantilla, 
  corregir plantilla, indice de documento, estructura de proyecto, mejorar plantilla, 
  template de proyecto, plantilla ONG, formato de documento de proyecto, enriquecer 
  plantilla con metadatos, agregar META tags, RAG de 2 etapas en plantilla, columnas 
  de tabla en plantilla, o cualquier variacion de "hacer una plantilla para documento 
  de proyecto". Tambien cuando se detecten problemas como: tablas de volcado generico, 
  busquedas copy-paste en todas las secciones, o secciones sin metadatos diferenciados.
---

# Creador de Plantillas - RAG Semantico de 2 Etapas

## Proposito

Transformar un indice de materias (DOCX, texto o descripcion verbal) en una 
plantilla profesional donde CADA SECCION tiene:

1. **Metadatos RAG de 2 etapas** diferenciados (nunca copy-paste generico)
2. **Tablas tematicas** con columnas adecuadas al contenido (nunca volcado campo-valor)
3. **Instrucciones de redaccion** especificas por seccion
4. **Puntos obligatorios** verificables

## Flujo de trabajo

```
1. DIAGNOSTICAR  ->  2. DISENAR RAG  ->  3. GENERAR DOCX  ->  4. VALIDAR
   Leer fuente       por seccion         con docx-js          Coherencia
   Detectar fallas   Tablas tematicas    (Node.js)            y anti-patrones
   Comparar ref
```

---

## Fase 1: Diagnosticar

Antes de crear o corregir, leer el SKILL de docx en `/mnt/skills/public/docx/SKILL.md`.

### Si hay plantilla existente

```bash
pandoc plantilla.docx -t markdown | head -300
```

Diagnosticar estos **5 anti-patrones**:

| Anti-patron | Como detectar | Gravedad |
|---|---|---|
| Tablas de volcado | Todas las tablas son 2 cols x 100+ filas con header "Campo/Valor" | CRITICA |
| BUSCAR_EN_MEMORIA copy-paste | >50% de secciones con los mismos 5 campos genericos | CRITICA |
| Sin RAG de 2 etapas | No hay distincion entre filtro rapido y seleccion fina | ALTA |
| Headings corruptos | Tablas o contenido aparecen como encabezados H2/H3 | ALTA |
| Sin formato de tabla definido | Secciones tipo tabla sin especificar columnas ni filas minimas | MEDIA |

### Si hay documento de referencia

Comparar contra el para extraer:
- Estructura de tablas (cuantas columnas, que headers)
- Proporcion narrativa vs tabla por capitulo
- Nivel de detalle por seccion

### Si es creacion desde cero

Identificar el financiador y comparar con estandares. Leer 
`references/estandares_financiadores.md` para los requisitos especificos.

---

## Fase 2: Disenar RAG por seccion

### Principio fundamental: CADA SECCION ES UNICA

Nunca usar el mismo bloque de busqueda para dos secciones diferentes. 
Si la seccion trata sobre presupuesto, busca campos de presupuesto. 
Si trata sobre riesgos, busca campos de riesgos.

### Estructura del bloque META por seccion

Cada seccion DEBE tener un bloque con TODOS estos campos:

```
[META: max=N, min=M, formato=narrativa|tabla|mixto]
[TIPO: narrativa_generada | tabla_estructurada | narrativa_con_datos]
[RAG_ETAPA_1_FILTRO: keyword1 | keyword2 | keyword3]
[RAG_ETAPA_2_SELECCION: campo_exacto_1 | campo_exacto_2 | campo_exacto_3]
[INSTRUCCION_REDACCION: texto especifico de que y como redactar]
[PUNTOS_OBLIGATORIOS: punto1; punto2; punto3]
[TABLA_COLUMNAS: col1 | col2 | col3]     <- solo si formato=tabla o mixto
[TABLA_FILAS_MIN: N]                       <- solo si formato=tabla o mixto
```

### RAG Etapa 1 - Filtro por categoria

Keywords amplias que identifican la CATEGORIA de informacion necesaria.
Sirven para descartar rapidamente agentes/registros irrelevantes.

**Regla**: 3-5 keywords por seccion. Deben ser categorias, no campos exactos.

Ejemplos correctos:
```
Seccion "Presupuesto":        presupuesto | costos | financiamiento | rubros
Seccion "Arbol de problemas": arbol_problemas | causas | efectos | diagnostico
Seccion "Cronograma":         cronograma | gantt | hitos | duracion_proyecto
```

Ejemplo INCORRECTO (generico para todas las secciones):
```
problema_central | objetivo_general | objetivos_especificos | zona_geografica
```

### RAG Etapa 2 - Seleccion por similitud semantica

Campos EXACTOS de la memoria que esta seccion necesita.
Estos se comparan por similitud semantica con los `agent_description` 
y `data.tag` + `data.narrative_hint` de la memoria compartida.

**Regla**: 3-7 campos por seccion. Deben ser los nombres exactos de campos 
que existen en la memoria del proyecto.

Ejemplo para "9.5 Presupuesto consolidado":
```
[RAG_ETAPA_2_SELECCION: 
  Presupuesto total del proyecto en EUR |
  Presupuesto detallado por rubro |
  Porcentaje de cofinanciamiento |
  Costos por categoria |
  Fuentes de contrapartida
]
```

### Tabla de asignacion de RAG por tipo de seccion

Leer `references/rag_por_seccion.md` para la tabla completa de 87 secciones 
con sus RAG diferenciados. Aqui el resumen de patrones:

| Capitulo | RAG Etapa 1 (categorias) | RAG Etapa 2 (campos tipicos) |
|---|---|---|
| Preliminares | identificacion, organizacion | Nombre ONG, pais, duracion, presupuesto |
| Cap 1 Introduccion | contexto, problema, causas | Problema central, causas, datos cuantitativos |
| Cap 2 Objetivos | objetivos, indicadores, trazabilidad | OG, OEs, IOVs, fuentes verificacion |
| Cap 3 Resultados | resultados, linea_base, metas | Resultados por OE, indicadores, metas |
| Cap 4 Acciones | actividades, recursos, responsables | Actividades detalladas, cronograma |
| Cap 5 Marco Teorico | teoria, enfoques, literatura | Sector tematico, variables, estado del arte |
| Cap 6 Metodologia | diseno_investigacion, variables | VD, VI, hipotesis, muestra |
| Cap 7 Diagnostico | diagnostico, territorial, stakeholders | Zona geografica, partes interesadas |
| Cap 8 Marco Logico | marco_logico, alternativas, coherencia | Matriz ML completa, test IF-THEN |
| Cap 9 Planificacion | cronograma, presupuesto, RRHH | Gantt, presupuesto, contrataciones |
| Cap 10 Riesgos | riesgos, sostenibilidad, salida | Riesgos identificados, mitigacion |
| Cap 11 MEAL | monitoreo, evaluacion, indicadores | Plan M&E, indicadores, frecuencia |
| Cap 12 Resultados | resultados_cuantitativos, hipotesis | Resultados por OE, contraste hipotesis |
| Cap 13 Conclusiones | conclusiones, recomendaciones | Hallazgos por OE, lineas futuras |

---

## Fase 3: Disenar tablas tematicas

### Principio: las tablas NUNCA son volcados de memoria

Una tabla debe tener:
- Columnas con headers descriptivos (no "Campo" / "Valor")
- Filas tematicas que correspondan al contenido de la seccion
- Anchos de columna proporcionales al contenido

### Catalogo de formatos de tabla por tipo de seccion

Leer `references/catalogo_tablas.md` para el catalogo completo. Resumen:

| Seccion tipo | Columnas | Ejemplo |
|---|---|---|
| Presentacion proyecto | Dato / Valor | Titulo, ONG, pais, duracion... (max 12 filas) |
| Arbol problemas | Nivel / ID / Enunciado | CNS, CND, PC, CD, CE (15-22 filas) |
| OEs con indicadores | OE / Enunciado / IOV / Meta | 4 OEs con indicador y meta |
| Resultados por OE | RE / Indicador / Linea base / Meta | 2-3 REs por OE |
| Acciones por OE | Accion / Indicador / Recurso / Responsable / Plazo | 3+ acciones |
| Resumen OE-RE-FdV | OE / RE / IOV / FdV / Frecuencia | 8+ filas |
| Operacionalizacion | Variable / Tipo / Dimensiones / Indicadores / Escala | 4+ variables |
| Hipotesis | Problema / Objetivo / Hipotesis / Variable / Indicador / Metodo | 4+ filas |
| Riesgos | Riesgo / Prob. / Impacto / Mitigacion | 5-8 riesgos |
| Presupuesto | Rubro / Unidad / Cantidad / Costo unit. / Total | 10+ rubros |
| Cronograma | Actividad / M1-MN / Responsable / Hito | 10+ actividades |
| Glosario | Sigla-Termino / Definicion | 20+ terminos |

### Anchos de columna

Para A4 con margenes de 1 pulgada: ancho util = 9026 DXA.

**Dos columnas iguales**: 4513 + 4513
**Dos columnas 60/40**: 5416 + 3610
**Tres columnas**: distribuir segun contenido, minimo 1500 DXA por columna
**Cuatro+ columnas**: calcular proporcionalmente, nunca menos de 1200 DXA

---

## Fase 4: Generar DOCX

Usar `docx-js` (Node.js) siguiendo el skill `/mnt/skills/public/docx/SKILL.md`.

### Checklist de generacion

1. Instalar: `npm install -g docx`
2. Pagina A4 con margenes de 1 pulgada
3. Estilos: Arial, H1=28pt, H2=24pt, H3=22pt, body=11pt
4. Cada seccion con heading + bloque META + tabla modelo (si aplica)
5. Tables con dual widths (columnWidths + cell width)
6. ShadingType.CLEAR para headers de tabla (nunca SOLID)
7. Validar: `python scripts/office/validate.py output.docx`

### Estructura del script de generacion

```javascript
// Patron para cada seccion:
children.push(heading2("N.N Titulo de seccion"));
children.push(metaBlock({
  max: N, min: M, formato: "...",
  tipo: "...",
  rag1: ["keyword_especifica_1", "keyword_especifica_2"],  // NUNCA generico
  rag2: ["campo_exacto_1", "campo_exacto_2"],              // NUNCA generico
  instruccion: "Instruccion especifica para ESTA seccion",
  puntos: ["punto1", "punto2"],
  tabla_columnas: ["Col1", "Col2", "Col3"],                 // Si aplica
  tabla_filas_min: N                                         // Si aplica
}));
// Si la seccion tiene tabla:
children.push(makeTableNCol(
  ["Header1", "Header2", "Header3"],
  [["placeholder1", "placeholder2", "placeholder3"]],
  [ancho1, ancho2, ancho3]  // Deben sumar 9026
));
```

---

## Fase 5: Validar

### Validacion automatica

Ejecutar: `python scripts/validate_template.py plantilla.docx --verbose`

O validar en codigo:

```python
from docx import Document

doc = Document("plantilla.docx")

# 1. Verificar que NO hay tablas de volcado
for t in doc.tables:
    assert len(t.rows) < 50, f"Tabla con {len(t.rows)} filas - posible volcado"
    
# 2. Verificar variedad de columnas
col_counts = set(len(t.columns) for t in doc.tables)
assert len(col_counts) > 1, "Todas las tablas tienen el mismo nro de columnas"

# 3. Verificar RAG diferenciado
rag2_blocks = [p.text for p in doc.paragraphs if 'RAG_ETAPA_2' in p.text]
unique_rag2 = set(rag2_blocks)
ratio = len(unique_rag2) / len(rag2_blocks) if rag2_blocks else 0
assert ratio > 0.7, f"Solo {ratio:.0%} de bloques RAG son unicos - hay copy-paste"

# 4. Verificar que no hay headings corruptos
for p in doc.paragraphs:
    if p.style and 'Heading' in str(p.style.style_id):
        assert len(p.text) < 200, f"Heading sospechoso: {p.text[:80]}..."
```

### Checklist manual

- [ ] Cada seccion tiene RAG_ETAPA_1 con keywords de SU categoria
- [ ] Cada seccion tiene RAG_ETAPA_2 con campos de SU tematica
- [ ] Las tablas tienen entre 2 y 7 columnas segun la seccion
- [ ] Las tablas tienen filas tematicas (no dump de toda la memoria)
- [ ] Los headings son limpios (solo titulos de seccion)
- [ ] La suma de max_words no excede el target del documento
- [ ] Hay tabla modelo para cada seccion tipo tabla o mixto

---

## Anti-patrones a evitar (lista de verificacion negativa)

Estos son los errores mas comunes. Verificar que NINGUNO esta presente:

1. **Tabla volcado**: 2 columnas "Campo/Valor" con 50+ filas = FALLA
2. **RAG copy-paste**: mismo BUSCAR_EN_MEMORIA en >3 secciones = FALLA
3. **RAG generico**: "Problema central + OG + OEs + Zona + Sector" en seccion 
   que no trata de eso = FALLA
4. **Tabla sin columnas**: seccion tipo tabla sin TABLA_COLUMNAS definido = FALLA
5. **Heading corrupto**: titulo de tabla o parrafo largo como H2/H3 = FALLA
6. **Instruccion generica**: "Redactar la seccion X utilizando los datos de 
   la memoria central" sin especificar QUE datos = FALLA

---

## Integracion con el protocolo RAG de 2 niveles

Este skill genera plantillas compatibles con `protocolo_agentes_RAG_dos_niveles.md`.

Los bloques `RAG_ETAPA_1_FILTRO` corresponden al **Nivel 1 - Agent Discovery** 
del protocolo: keywords para encontrar al agente correcto por su `agent_description`.

Los bloques `RAG_ETAPA_2_SELECCION` corresponden al **Nivel 2 - Data Retrieval**: 
campos exactos para filtrar dentro de `data` usando `tag` y `narrative_hint`.

Cuando el agente redactor consume la plantilla:
1. Lee `RAG_ETAPA_1_FILTRO` -> usa `mem.descubrir_agente()` con esos keywords
2. Lee `RAG_ETAPA_2_SELECCION` -> usa `mem.extraer_datos()` con esos campos como tags
3. La tabla modelo le indica QUE FORMATO dar al resultado (columnas, filas)
4. La instruccion de redaccion le indica COMO escribir el contenido

---

## Archivos de referencia del skill

- `references/estandares_financiadores.md` - Requisitos por financiador (EU, FAO, UNDP, etc.)
- `references/rag_por_seccion.md` - Tabla completa de RAG diferenciado para 87 secciones
- `references/catalogo_tablas.md` - Catalogo de formatos de tabla por tipo de seccion
- `scripts/validate_template.py` - Script de validacion automatica de plantilla
