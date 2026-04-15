---
name: skill-template-architect
description: |
  Skill para crear y evaluar plantillas de documentos de proyecto.
  Lee estructura DOCX, compara con mejores prácticas internacionales,
  genera descriptivos por sección hasta 4 niveles, define max/min palabras.
  Resultado: plantilla oficial con [META:] tags lista para el sistema.
---

# Skill: Template Architect — Creador de Plantillas Profesionales

## Propósito

Este skill transforma un índice de materias DOCX en una plantilla profesional
completa con metadatos de calidad por sección. Garantiza que cada sección del
documento tenga instrucciones claras de qué debe contener, cuántas palabras,
qué formato y qué puntos obligatorios abordar.

## Cuándo se activa

- Al crear una nueva plantilla desde un DOCX de índice
- Al ejecutar `seed_templates` con plantillas nuevas
- Al evaluar/mejorar una plantilla existente
- Cuando el usuario pide "crear plantilla" o "evaluar estructura"

## Proceso de trabajo

### Fase 1: Lectura y clasificación de estructura

1. Abrir el DOCX con python-docx
2. Clasificar cada párrafo en niveles:
   - **Nivel 1**: Capítulos (CAPÍTULO N, PRELIMINARES, ANEXOS, REFERENCIAS)
   - **Nivel 2**: Secciones (1.1, 1.2, 2.1, etc.)
   - **Nivel 3**: Subsecciones (1.1.1, 1.1.2, etc.)
   - **Nivel 4**: Sub-subsecciones (1.1.1.1, etc.)
3. Contar total de secciones por nivel
4. Identificar secciones faltantes comparando con mejores prácticas

### Fase 2: Evaluación contra mejores prácticas

Comparar la estructura con los estándares de:

**Para documentos de proyecto UE (EuropeAid):**
- Formulario de solicitud (Concept Note + Full Application)
- Formato A.2 (Marco Lógico), A.3 (Presupuesto), A.4 (Ficha Legal), A.5 (Ficha Financiera)
- Guías PRAG (Practical Guide to Contract Procedures)

**Para documentos tipo tesis/documento madre:**
- Estructura PCM estándar (13 capítulos)
- Preliminares: portada, resumen, glosario, lista figuras, índice
- Capítulos: introducción, objetivos, resultados, acciones, marco teórico,
  metodología, diagnóstico, marco lógico, planificación, riesgos, MEAL,
  resultados/discusión, conclusiones
- Anexos: mínimo 15 (árboles, matrices, presupuesto, Gantt, RRHH, fichas)

**Para documentos FAO/FIDA/PNUD:**
- Estructura de Project Document (ProDoc)
- Resultados y marco de resultados
- Plan de M&E integrado

### Fase 3: Generación de descriptivos por sección

Para CADA sección (hasta nivel 4), generar un tag [META:] con:

```
[META: max=N, min=M, formato=narrativa|tabla|mixto, puntos=punto1; punto2; punto3]
```

#### Reglas de asignación de palabras:

| Tipo de sección | max_words | min_words | formato |
|-----------------|-----------|-----------|---------|
| Portada/datos básicos | 100 | 50 | tabla |
| Resumen ejecutivo | 400 | 300 | narrativa |
| Glosario | 500 | 200 | tabla |
| Sección narrativa principal (intro, justificación) | 600 | 300 | narrativa |
| Sección narrativa secundaria (subsección) | 400 | 150 | narrativa |
| Tabla obligatoria (logframe, presupuesto, Gantt) | 100 | 0 | tabla |
| Sección mixta (narrativa + tabla) | 500 | 200 | mixto |
| Anexo con tabla | 100 | 0 | tabla |
| Anexo narrativo | 300 | 100 | narrativa |

#### Reglas de content_spec (puntos obligatorios):

Cada sección DEBE tener entre 2 y 5 puntos obligatorios que indican QUÉ debe
contener. Los puntos se derivan de:

1. **Requisitos del financiador** (si la plantilla es para convocatoria específica)
2. **Estándares PCM** (para documentos tipo tesis/proyecto)
3. **Lógica interna del documento** (coherencia entre secciones)

#### Ejemplo de descriptivo completo:

Para la sección "1.2.1 Descripción del problema central":
```
[META: max=300, min=150, formato=mixto, puntos=problema central textual inmutable 25-40 palabras; magnitud con datos cuantitativos INE CEPAL; población afectada con cifras desagregadas por género; tendencia histórica del problema con fuente]
```

### Fase 4: Validación de coherencia

Verificar que:
- [ ] Todas las secciones nivel 1-4 tienen [META:] tag
- [ ] La suma de max_words no excede el target del documento (~60,000 para 200 páginas)
- [ ] Las secciones tipo tabla NO tienen narrativa excesiva (max 100w)
- [ ] Cada sección tiene al menos 2 puntos en content_spec
- [ ] Las dependencias entre secciones son lógicas (no se pide dato que aún no existe)
- [ ] Los anexos referencian tablas que existen en el cuerpo del documento

### Fase 5: Output

Guardar el DOCX enriquecido en `PLANTILLAS_ONG/` con los [META:] tags visibles
como párrafos en gris 8pt italic debajo de cada título de sección.

## Formato de [META:] tag

```
[META: max=N, min=M, formato=X, puntos=P1; P2; P3]
```

Donde:
- `max`: Máximo de palabras (obligatorio)
- `min`: Mínimo de palabras (opcional, default 0)
- `formato`: narrativa | tabla | mixto (obligatorio)
- `puntos`: Lista separada por `;` de puntos a abordar (obligatorio, 2-5 puntos)

## Estándares de referencia para evaluar plantillas

### Documento tipo Tesis/Proyecto (Plantilla Por Defecto)

| Capítulo | Páginas target | Formato dominante |
|----------|---------------|-------------------|
| Preliminares | 8-12 | Mixto |
| Cap 1 Introducción | 15-20 | Narrativa |
| Cap 2 Objetivos | 5-8 | Mixto |
| Cap 3 Resultados | 8-12 | Mixto (tablas) |
| Cap 4 Acciones | 8-12 | Tablas |
| Cap 5 Marco Teórico | 15-20 | Narrativa |
| Cap 6 Metodología | 12-15 | Mixto |
| Cap 7 Diagnóstico | 10-12 | Mixto |
| Cap 8 Marco Lógico | 8-10 | Tablas |
| Cap 9 Planificación | 10-12 | Tablas |
| Cap 10 Riesgos | 8-10 | Mixto |
| Cap 11 MEAL | 8-10 | Tablas |
| Cap 12 Resultados | 8-10 | Mixto |
| Cap 13 Conclusiones | 5-8 | Narrativa |
| Referencias | 5-8 | Lista |
| Anexos | 15-20 | Tablas |
| **TOTAL** | **~150-200** | |

### Formulario UE External Action

| Sección | Páginas target | Formato |
|---------|---------------|---------|
| 1. Relevancia | 8-10 | Narrativa |
| 2. Diseño | 6-8 | Mixto |
| 3. Objetivos | 4-6 | Mixto |
| 4. Descripción | 8-10 | Mixto |
| 5. Metodología | 6-8 | Narrativa |
| 6. Experiencia | 4-6 | Mixto |
| 7. Plan acción | 4-6 | Tablas |
| 8. Marco lógico | 2-4 | Tabla |
| 9. Riesgos/sostenibilidad | 6-8 | Mixto |
| 10. Presupuesto | 4-6 | Tablas |
| 11. Elegibilidad | 4-6 | Mixto |
| 12. Formularios | 8-10 | Tablas |
| 13. Trazabilidad | 4-6 | Tablas |
| **TOTAL** | **~70-100** | |

## Archivos que usa este skill

- `PLANTILLAS_ONG/*.docx` — Plantillas fuente (lee y escribe)
- `templates_doc/services/parser.py` — Parser que lee [META:] tags
- `templates_doc/services/cell_generator.py` — Genera celdas con meta
- `scripts/enrich_template.py` — Script de enriquecimiento masivo

## Ejemplo de ejecución

```python
# 1. Evaluar plantilla existente
evaluate_template("PLANTILLAS_ONG/indice_ideal_FAO_Full_Project_Proposal.docx")
# Output: reporte de cobertura, secciones faltantes, meta tags propuestos

# 2. Enriquecer plantilla
enrich_template("PLANTILLAS_ONG/indice_ideal_FAO_Full_Project_Proposal.docx")
# Output: DOCX actualizado con [META:] tags

# 3. Crear plantilla nueva desde índice
create_template_from_index("mi_indice.docx", financiador="AECID")
# Output: plantilla profesional con estructura evaluada y meta tags
```
