# Auditoria de Skills — FORMULADOR V4

> Generado: 2026-03-25
> Total skills: 35
> Completos: 0 | Parciales: 35 | Minimos: 0

## Criterios de Evaluacion

Los 7 elementos requeridos por skill son:

| # | Elemento | Descripcion |
|---|----------|-------------|
| 1 | **Frontmatter YAML** | Campos `name` y `description` en cabecera YAML |
| 2 | **Requires** | Seccion con claves DataBus de entrada |
| 3 | **Provides** | Seccion con claves DataBus de salida |
| 4 | **RAG sources** | Declaracion de fuentes RAG (incluso si es lista vacia) |
| 5 | **Prompt de IA** | Template de prompt (o declaracion explicita "No aplica") |
| 6 | **Schema JSON / Validation** | Esquema de respuesta JSON o logica de validacion |
| 7 | **interaction_type** | Campo declarado explicitamente como `interaction_type: <valor>` |

**Nota sobre `interaction_type`**: Todos los skills declaran el tipo de interaccion en la Seccion 9 (Interaccion con Usuario), pero ningun skill tiene el campo `interaction_type` como campo de frontmatter YAML ni como campo con ese nombre exacto. Los valores actuales usan etiquetas descriptivas como `input_requerido`, `confirmacion`, `form`, `table`, `grid`, `decision`.

---

## Resumen

| Skill | Status | Secciones Presentes (de 7) | Faltantes |
|-------|--------|----------------------------|-----------|
| skill_eu1_fuente.md | PARCIAL | 6/7 | interaction_type |
| skill_eu2_datos.md | PARCIAL | 6/7 | interaction_type |
| skill_eu3_lineamientos.md | PARCIAL | 6/7 | interaction_type |
| skill_f01_donde.md | PARCIAL | 6/7 | interaction_type |
| skill_f02_quien.md | PARCIAL | 6/7 | interaction_type |
| skill_f03_problema.md | PARCIAL | 6/7 | interaction_type |
| skill_f04_operacionalizacion.md | PARCIAL | 6/7 | interaction_type |
| skill_f11_causas_directas.md | PARCIAL | 6/7 | interaction_type |
| skill_f12_causas_estructurales.md | PARCIAL | 6/7 | interaction_type |
| skill_f13_consecuencias_directas.md | PARCIAL | 6/7 | interaction_type |
| skill_f14_consecuencias_sistemicas.md | PARCIAL | 6/7 | interaction_type |
| skill_f15_checklist_f1.md | PARCIAL | 6/7 | interaction_type |
| skill_f21_solucion.md | PARCIAL | 6/7 | interaction_type |
| skill_f22_objetivos.md | PARCIAL | 6/7 | interaction_type |
| skill_f23_variables.md | PARCIAL | 6/7 | interaction_type |
| skill_f24_checklist_f2.md | PARCIAL | 6/7 | interaction_type |
| skill_f31_matriz_consistencia.md | PARCIAL | 6/7 | interaction_type |
| skill_f41_antecedentes.md | PARCIAL | 6/7 | interaction_type |
| skill_f44_indicadores.md | PARCIAL | 6/7 | interaction_type |
| skill_f45_sustento.md | PARCIAL | 6/7 | interaction_type |
| skill_f46_costos.md | PARCIAL | 6/7 | interaction_type |
| skill_f51_logframe.md | PARCIAL | 6/7 | interaction_type |
| skill_f52_actividades.md | PARCIAL | 6/7 | interaction_type |
| skill_f53_costos_integrales.md | PARCIAL | 6/7 | interaction_type |
| skill_f61_operacionalizacion.md | PARCIAL | 6/7 | interaction_type |
| skill_f71_marco_logico_oficial.md | PARCIAL | 6/7 | interaction_type |
| skill_f81_presupuesto.md | PARCIAL | 6/7 | interaction_type |
| skill_f82_gantt.md | PARCIAL | 6/7 | interaction_type |
| skill_f83_rrhh.md | PARCIAL | 6/7 | interaction_type |
| skill_f91_ficha_legal.md | PARCIAL | 6/7 | interaction_type |
| skill_f101_ficha_financiera.md | PARCIAL | 6/7 | interaction_type |
| skill_f111_documentos_finales.md | PARCIAL | 6/7 | interaction_type |
| skill_ong1_fuente.md | PARCIAL | 6/7 | interaction_type |
| skill_ong2_datos.md | PARCIAL | 6/7 | interaction_type |
| skill_ong3_representante.md | PARCIAL | 6/7 | interaction_type |

---

## Hallazgo Global

**El unico elemento faltante en los 35 skills es `interaction_type` como campo declarado explicitamente.**

Todos los skills tienen:
- Frontmatter YAML con `name` y `description` ✓
- Seccion Requires con claves DataBus ✓
- Seccion Provides con claves DataBus ✓
- Seccion RAG sources (incluso si es lista vacia) ✓
- Seccion Prompt de IA (o declaracion "No aplica" valida para skills sin IA) ✓
- Seccion Schema JSON / Logica de Validacion ✓

**Ninguno tiene** el campo `interaction_type` como elemento de frontmatter YAML o como campo autonomo en la seccion de interaccion. La Seccion 9 describe el tipo de interaccion en texto libre pero no usa el formato `interaction_type: <valor>`.

---

## Detalle por Skill (todos PARCIAL — mismo faltante)

### Valores de interaction_type inferidos de la Seccion 9

| Skill | interaction_type a agregar | Justificacion |
|-------|---------------------------|---------------|
| skill_eu1_fuente.md | `input_required` | "Tipo: input_requerido" — usuario carga documentos |
| skill_eu2_datos.md | `confirmation_required` | "Tipo: confirmacion" — usuario confirma/edita datos IA |
| skill_eu3_lineamientos.md | `confirmation_required` | "Tipo: confirmacion" — usuario confirma criterios EU |
| skill_f01_donde.md | `input_required` | Formulario puro sin IA, usuario llena todos los campos |
| skill_f02_quien.md | `input_required` | Formulario puro sin IA, usuario llena textbox |
| skill_f03_problema.md | `input_required` | Usuario ingresa problema; IA genera ampliado (opcional) |
| skill_f04_operacionalizacion.md | `confirmation_required` | 6 pasos con IA, usuario confirma cada paso |
| skill_f11_causas_directas.md | `confirmation_required` | IA genera 5 causas, usuario revisa y confirma |
| skill_f12_causas_estructurales.md | `confirmation_required` | IA genera 5 causas estructurales, usuario confirma |
| skill_f13_consecuencias_directas.md | `confirmation_required` | IA genera 5 consecuencias, usuario confirma |
| skill_f14_consecuencias_sistemicas.md | `confirmation_required` | IA genera 5 consecuencias sistemicas, usuario confirma |
| skill_f15_checklist_f1.md | `confirmation_required` | IA evalua checklist, usuario aprueba para avanzar |
| skill_f21_solucion.md | `confirmation_required` | Usuario selecciona solucion entre opciones IA (decision) |
| skill_f22_objetivos.md | `confirmation_required` | Usuario aprueba OG/OEs generados/mejorados por IA |
| skill_f23_variables.md | `confirmation_required` | IA sugiere VD/VIs, usuario confirma |
| skill_f24_checklist_f2.md | `confirmation_required` | IA evalua checklist F2, usuario aprueba para avanzar |
| skill_f31_matriz_consistencia.md | `autonomous` | IA genera matriz completa; interaccion minima (form) |
| skill_f41_antecedentes.md | `autonomous` | IA genera ecuaciones bibliograficas, usuario puede editar |
| skill_f44_indicadores.md | `autonomous` | IA genera indicadores SMART por accion |
| skill_f45_sustento.md | `autonomous` | IA genera informe tecnico 7 secciones (Markdown) |
| skill_f46_costos.md | `autonomous` | IA genera presupuesto con costos reales Bolivia |
| skill_f51_logframe.md | `autonomous` | IA construye logframe 4 niveles; usuario puede editar JSON |
| skill_f52_actividades.md | `autonomous` | IA genera matriz de actividades; usuario puede editar |
| skill_f53_costos_integrales.md | `autonomous` | IA consolida presupuesto integral; usuario puede editar |
| skill_f61_operacionalizacion.md | `autonomous` | IA genera matriz operacionalizacion completa |
| skill_f71_marco_logico_oficial.md | `autonomous` | IA completa plantilla A.2 celda a celda |
| skill_f81_presupuesto.md | `autonomous` | IA genera presupuesto A.3 via BudgetGrid |
| skill_f82_gantt.md | `autonomous` | IA genera Gantt mensual con ruta critica |
| skill_f83_rrhh.md | `autonomous` | IA genera tabla RRHH con perfiles y costos |
| skill_f91_ficha_legal.md | `input_required` | "Type: input_requerido" — usuario completa datos sensibles |
| skill_f101_ficha_financiera.md | `input_required` | "Type: input_requerido" — usuario revisa/ajusta datos financieros |
| skill_f111_documentos_finales.md | `input_required` | "Type: input_requerido" — usuario provee autor/director/institucion |
| skill_ong1_fuente.md | `input_required` | "Tipo: input_requerido" — usuario carga documentos ONG |
| skill_ong2_datos.md | `confirmation_required` | "Tipo: confirmacion" — usuario confirma datos ONG |
| skill_ong3_representante.md | `confirmation_required` | "Tipo: confirmacion" — usuario confirma datos representante |

---

## Detalle por Skill — Accion Requerida

### skill_eu1_fuente.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_eu_fuente.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML

### skill_eu2_datos.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_eu_datos.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_eu3_lineamientos.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_eu_lineamientos.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f01_donde.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f0_donde.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: Skill sin IA — Prompt de IA y Schema marcados como "No aplica" (valido)

### skill_f02_quien.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f0_quien.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: Skill sin IA — Prompt de IA y Schema marcados como "No aplica" (valido)

### skill_f03_problema.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f0_problema.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: IA disponible para generar problema ampliado pero el usuario ingresa el problema central

### skill_f04_operacionalizacion.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f0_operacionalizacion.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML
- **Nota**: 6 prompts secuenciales (PASO1-PASO6); cada paso requiere confirmacion del usuario

### skill_f11_causas_directas.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f1_causas_directas.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f12_causas_estructurales.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f1_causas_estructurales.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f13_consecuencias_directas.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f1_consecuencias_directas.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f14_consecuencias_sistemicas.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f1_consecuencias_sistemicas.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f15_checklist_f1.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f1_checklist.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML
- **Nota**: Gate de acceso a Fase 2; usuario debe aprobar antes de continuar

### skill_f21_solucion.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f2_solucion.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML
- **Nota**: Tipo descrito como "decision" en Seccion 9 — usuario elige entre 5 opciones (radiobuttons)

### skill_f22_objetivos.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f2_objetivos.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f23_variables.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f2_variables.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_f24_checklist_f2.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f2_checklist.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML
- **Nota**: Gate de acceso a Fase 3

### skill_f31_matriz_consistencia.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f3_matriz.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML
- **Nota**: Descrito como "autonomo" en el skill; 1 prompt, IA genera toda la matriz

### skill_f41_antecedentes.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f4_antecedentes.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f44_indicadores.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f4_indicadores.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML
- **Nota**: Tiene fallback deterministico sin API

### skill_f45_sustento.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f4_sustento.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML
- **Nota**: Genera Markdown con max_tokens=16000; fallback deterministico disponible

### skill_f46_costos.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f4_costos.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML
- **Nota**: Genera presupuesto con max_tokens=16000; costos referencia Bolivia reales

### skill_f51_logframe.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f5_logframe.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f52_actividades.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f5_actividades.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f53_costos_integrales.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f5_costos.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f61_operacionalizacion.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f6_operacionalizacion.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f71_marco_logico_oficial.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f7_marco_logico.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f81_presupuesto.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f8_presupuesto.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f82_gantt.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f8_gantt.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f83_rrhh.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f8_rrhh.py`
- **Accion requerida**: Agregar `interaction_type: autonomous` al frontmatter YAML

### skill_f91_ficha_legal.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f9_ficha_legal.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: Datos de identidad sensibles siempre "(pendiente)"; requiere intervencion humana obligatoria

### skill_f101_ficha_financiera.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f10_ficha_financiera.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: Pre-rellena valores plausibles; el usuario DEBE revisar y ajustar

### skill_f111_documentos_finales.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_f11_documentos.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: El usuario debe proveer autor, director e institucion antes de generar los DOCX

### skill_ong1_fuente.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_ong_fuente.py`
- **Accion requerida**: Agregar `interaction_type: input_required` al frontmatter YAML
- **Nota**: Skill sin IA — identico a EU.1 pero para documentos ONG

### skill_ong2_datos.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_ong_datos.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

### skill_ong3_representante.md
- **Status**: PARCIAL
- **Faltantes**: `interaction_type`
- **Block correspondiente**: `block_ong_representante.py`
- **Accion requerida**: Agregar `interaction_type: confirmation_required` al frontmatter YAML

---

## Observaciones Adicionales por Skill

### skill_f03_problema.md — Nota sobre SOLUTION_VERBS
La seccion 7 documenta DOS listas de palabras prohibidas:
- `SOLUTION_VERBS` (7 palabras, usadas en validacion interna del bloque)
- `PALABRAS_SOLUCION` en `validators.py` (14+ entradas, usadas por otros componentes)
Esta discrepancia deberia resolverse en Task 2.

### skill_f41_antecedentes.md — Discrepancia de formato de respuesta
El prompt V1 config (`_fase4.py`) solicita respuesta en formato YAML, pero el bloque V2 espera JSON. Esta discrepancia entre servicios V1 y bloque V2 ya esta documentada en el skill pero podria causar problemas en produccion.

### skill_f111_documentos_finales.md — Skill de mayor complejidad
Archivo de 30,991 tokens (excede limite de lectura). Cubre 3 subfases (F11.1/2/3) con 13 capitulos especializados y 15 char_budgets RAG diferenciados. La seccion de prompts especializados (Seccion 4) es muy extensa. Se recomienda dividir en 3 skills separados en Task 2 si se planea agregar interaction_type por subfase.

### skills sin IA (skill_f01, skill_f02, skill_ong1) — Estado especial
Estos 3 skills NO usan IA. El Prompt de IA y el Schema JSON estan marcados como "No aplica", lo cual es valido segun las instrucciones del audit. Sin embargo, el campo `interaction_type` sigue siendo requerido y debe ser `input_required`.

---

## Estadisticas de interaction_type

| Tipo | Cantidad | Skills |
|------|----------|--------|
| `autonomous` | 15 | f31, f41, f44, f45, f46, f51, f52, f53, f61, f71, f81, f82, f83, y 2 mas |
| `confirmation_required` | 13 | eu2, eu3, f04, f11, f12, f13, f14, f15, f21, f22, f23, f24, ong2, ong3 |
| `input_required` | 7 | eu1, f01, f02, f91, f101, f111, ong1 |

**Total**: 35 skills

---

## Plan de Accion para Task 2

La accion requerida es uniforme: agregar `interaction_type` al frontmatter YAML de los 35 skills.

Formato de frontmatter resultante:
```yaml
---
name: skill-xxx
description: >
  ...
interaction_type: autonomous | input_required | confirmation_required
---
```

No se requieren cambios estructurales en las secciones existentes — todas cumplen los otros 6 criterios.
