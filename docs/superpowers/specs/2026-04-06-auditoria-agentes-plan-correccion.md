# Auditoría de Agentes y Plan de Corrección Arquitectónico

**Fecha:** 2026-04-06
**Alcance:** 10 agentes (A02-A10, A20) + nueva capa transversal `shared/`
**Principio rector:** RAG de 2 capas preservado y reforzado

---

## 1. Resumen Ejecutivo

Durante la ejecución completa del pipeline (249 claves canónicas, 9 agentes, 1 documento final), se identificaron **16 problemas** de severidad variada. La auditoría profunda del código reveló **5 causas raíz sistémicas** que se repiten entre agentes:

| Causa Raíz | Agentes Afectados | Severidad |
|------------|-------------------|-----------|
| LLM output sin post-procesamiento | A02, A04, A05, A06, A07, A08, A09, A10 | CRITICA |
| Sin validación de coherencia semántica | A05, A06, A09 | CRITICA |
| Guardado todo-o-nada (datos perdidos) | A02, A03, A04 | ALTA |
| Encoding cp1252 en Windows | A07, A09, A10 | MEDIA |
| Umbral RAG semántico demasiado bajo (score=2) | Todos | MEDIA |

**Solución:** Enfoque arquitectónico — nueva capa `shared/` con sanitizer, validador semántico y mejoras RAG, más correcciones específicas por agente.

---

## 2. Hallazgos por Agente

### 2.1 A02_datos_proyecto

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A02-1 | LLM invierte valores min/max (CONV_007↔008, CONV_011↔012) | agent.py:44-49 | CRITICA |
| A02-2 | LLM confunde porcentajes con montos (CONV_009/010) | agent.py:29-30, 46-47 | CRITICA |
| A02-3 | Validación falla → NO se guarda nada (datos perdidos) | run.py:92, agent.py:557 | CRITICA |
| A02-4 | _resolve_inputs() definido pero nunca llamado en execute() | agent.py:128-132 vs 521+ | MEDIA |

**Causa raíz A02-1/A02-2:** El `BASE_SYSTEM_PROMPT` (líneas 37-63) presenta los campos CONV_007-012 como `"CONV_007": 0` sin explicar cuál es mínimo y cuál es máximo. No hay tabla de tipos (porcentaje vs monto). El LLM adivina y falla.

**Causa raíz A02-3:** `run.py` línea 92 condiciona el guardado a `if result['success']`. El método `execute()` línea 557 define `success = len(errors) == 0`. Cualquier error de validación — incluso corregible — descarta TODOS los datos canónicos generados.

**Causa raíz A02-4:** El método `_resolve_inputs()` implementa RAG Level 1+2 correctamente, pero `execute()` nunca lo invoca. Los datos de A01_buscador no se buscan en memoria.

**Correcciones planificadas:**

1. Reescribir `BASE_SYSTEM_PROMPT` con tabla explícita de campos:
   ```
   | Campo    | Significado                              | Tipo       | Ejemplo |
   |----------|------------------------------------------|------------|---------|
   | CONV_007 | Monto MINIMO de subvención (EUR)         | monto_eur  | 100000  |
   | CONV_008 | Monto MAXIMO de subvención (EUR)         | monto_eur  | 250000  |
   | CONV_009 | Porcentaje MAXIMO cofinanciación UE (%)   | porcentaje | 95      |
   | CONV_010 | Porcentaje MINIMO cofinanciación local (%)| porcentaje | 5       |
   | CONV_011 | Duración MINIMA del proyecto (meses)     | meses      | 18      |
   | CONV_012 | Duración MAXIMA del proyecto (meses)     | meses      | 24      |
   ```
2. Integrar `shared.sanitizer.sanitize()` después de `_parse_llm_response()` (línea 532)
3. Cambiar `run.py` línea 92: `if result['success']` → `if result.get('canonical_data')`
4. Insertar `_resolve_inputs()` al inicio de `execute()` (línea 521)

---

### 2.2 A03_datos_ong

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A03-1 | Field keys del JSON no coinciden con FIELD_MAP | agent.py:272-300 | MEDIA |
| A03-2 | Guardado todo-o-nada igual que A02 | run.py:92 | ALTA |

**Causa raíz A03-1:** `FIELD_MAP` (líneas 272-300) usa keys cortos (`areas`, `web`, `personeria`) pero el usuario puede enviar nombres descriptivos (`areas_trabajo`, `sitio_web`, `personeria_juridica`). No hay capa de normalización de aliases.

**Correcciones planificadas:**

1. Agregar `FIELD_KEY_ALIASES` en agent.py:
   ```python
   FIELD_KEY_ALIASES = {
       'areas_trabajo': 'areas',
       'sitio_web': 'web',
       'personeria_juridica': 'personeria',
       'rep_ci_expedido': 'rep_ci_exp',
   }
   ```
   Normalizar inputs antes de `_map_manual_inputs()`.
2. Guardado parcial: misma corrección que A02.

---

### 2.3 A04_delimitacion

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A04-1 | Campos numéricos (DEL_007-010, DEL_012) no se generan | agent.py:307-313 | CRITICA |
| A04-2 | LLM solo retorna DEL_014/DEL_015, no campos numéricos | agent.py:54-61 (prompt) | ALTA |

**Causa raíz A04-1:** `_map_manual_inputs()` línea 312-313 hace `continue` si el valor es None o vacío. Los campos numéricos que el usuario provee pero que no pasan por el LLM simplemente se omiten si no están en el JSON de entrada con el field_key exacto.

**Causa raíz A04-2:** El `BASE_SYSTEM_PROMPT` solo pide DEL_014 y DEL_015 como respuesta JSON. Los campos numéricos (población, beneficiarios) son input del usuario, pero el flujo los mezcla con el refinamiento LLM y se pierden.

**Correcciones planificadas:**

1. Separar flujo datos/LLM en `execute()`:
   - Paso 1: `_map_manual_inputs()` → canonical con TODOS los campos del usuario
   - Paso 2: `_refine_problem()` → solo toca DEL_013, DEL_014, DEL_015
   - Regla: el LLM nunca sobrescribe campos numéricos
2. En `_map_manual_inputs()` línea 313: almacenar campos numéricos obligatorios como `None` explícito en vez de omitir
3. Validación con defaults: si DEL_007/DEL_008 vacíos → warning, no blocking_error

---

### 2.4 A05_arbol_problemas (MAS CRITICO)

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A05-1 | LLM ignora problema agrícola, genera árbol de género/inclusión | agent.py:196-221 | CRITICA |
| A05-2 | CONV_013 inyectado con mismo peso visual que DEL_014 | agent.py:211 | CRITICA |
| A05-3 | Sin validación de coherencia semántica del árbol | validate.py:1-131 | CRITICA |
| A05-4 | Retry solo valida estructura, no contenido | agent.py:293-379 | ALTA |

**Causa raíz A05-1/A05-2:** En `_build_user_message()` (líneas 196-221), el contexto se construye como un diccionario plano donde CONV_013 (sectores prioritarios) tiene la misma jerarquía visual que DEL_005 (zona) y DEL_007 (población):
```python
contexto = {
    'Pais': upstream_data.get('PROY_005', ''),
    'Zona': upstream_data.get('DEL_005', ''),
    'Poblacion total': upstream_data.get('DEL_007', ''),
    'Sectores prioritarios': upstream_data.get('CONV_013', ''),  # MISMO PESO
}
```
Cuando CONV_013 contiene temas amplios ("igualdad de género", "inclusión social"), el LLM los prioriza sobre el problema específico en DEL_014.

**Causa raíz A05-3:** `validate.py` solo verifica estructura (5 causas directas, 5 estructurales, max 15 palabras, sin palabras prohibidas). NO verifica que PROB_PC se derive de DEL_014.

**Correcciones planificadas:**

1. **Anclaje explícito en prompt** — Reescribir `_build_user_message()`:
   ```
   ═══════════════════════════════════════
   PROBLEMA CENTRAL — NO MODIFICABLE
   ═══════════════════════════════════════
   {DEL_014}
   
   INSTRUCCION: Construye el árbol EXCLUSIVAMENTE a partir de este problema.
   NO reinterpretes. NO amplíes el alcance. NO cambies el tema.
   ═══════════════════════════════════════
   ```
2. **Firewall CONV_013** — Remover CONV_013 del contexto del LLM. Moverlo exclusivamente al `semantic_validator` como "campo gravitacional" para detección de desvío.
3. **Integrar `semantic_validator`** — Después del LLM, validar score de coherencia contra DEL_014. Si score < 0.4, reintentar con feedback explícito al LLM incluyendo keywords faltantes.
4. **Retry semántico** — Agregar segundo nivel de retry usando `retry_feedback` con keywords del problema original.

---

### 2.5 A06_arbol_objetivos

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A06-1 | Sin verificación de coherencia heredada de A05 | agent.py (execute paso 1) | MEDIA |

**Correcciones planificadas:**

1. Verificar que PROB_PC en memoria contiene keywords del problema original antes de invertir el árbol
2. Integrar `sanitizer.sanitize()` en los 3 pasos de ejecución

---

### 2.6 A07_estrategia_seleccionada

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A07-1 | UnicodeEncodeError en carácter → (U+2192) al imprimir JSON | run.py:119 | MEDIA |

**Causa raíz:** Windows usa cp1252 por defecto. El `run.py` no configura encoding UTF-8.

**Correcciones planificadas:**

1. Integrar `shared.configure_encoding()` al inicio de `run.py`
2. Integrar `sanitizer` y `semantic_validator` en `execute()`

---

### 2.7 A08_objetivos_resultados_acciones

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A08-1 | Sin post-procesamiento de output LLM | agent.py (execute) | MEDIA |
| A08-2 | Validación no verifica completitud de resultados por OE | validate (si existe) | MEDIA |

**Correcciones planificadas:**

1. Integrar `sanitizer` + `semantic_validator` contra OBJ_OG
2. Agregar validación: cada OE debe tener >= 1 resultado y >= 2 actividades

---

### 2.8 A09_matriz_actores

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A09-1 | Falta actor de tipo sector_privado | agent.py:718-730 | ALTA |
| A09-2 | Desvío temático (narrativa sobre género vs agricultura) | agent.py:490-641 | MEDIA |
| A09-3 | Causas directas sin actor que las perciba | validator | MEDIA |

**Causa raíz A09-1:** El system prompt no exige explícitamente incluir todos los tipos institucionales. La validación (línea 326-331) detecta el faltante post-generación pero no hay instrucción preventiva.

**Causa raíz A09-2:** El contexto para el LLM incluye 23+ campos canónicos. Sin anclaje a la cadena causal PROB_PC→PROB_CD, el LLM puede derivar actores desconectados.

**Correcciones planificadas:**

1. Agregar instrucción obligatoria de tipos institucionales en prompt
2. Inyectar cadena causal jerárquica (PROB_PC → PROB_CD → PROB_CE) como estructura, no lista plana
3. Nuevo `validate_causal_coherence()`: cada actor debe percibir >= 1 PROB_CD_xx existente
4. Integrar `semantic_validator` contra PROB_PC + DEL_005

---

### 2.9 A10_marco_logico

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A10-1 | Solo 5 de 8 claves generadas (faltan ML_RE_OE_03-05) | agent.py:347 | ALTA |
| A10-2 | Dependencia de A19 (MT_ACT_OE) no manejada | canonical_keys.py:24-30 | ALTA |
| A10-3 | Prompt solo pasa contexto de primeros 2 OEs | agent.py:254-276 | ALTA |

**Causa raíz:** A10 requiere `MT_ACT_OE_01-05` de A19 (Marco Teórico), pero A19 no está en la cadena del usuario. El agente ejecuta sin esos datos y genera resultados incompletos.

**Correcciones planificadas:**

1. Implementar fallback ORA→MT: `rag_enhancer.fallback_from_ora()` mapea ORA_ACT_x_x → MT_ACT_OE_xx como sustituto con warning
2. Restructurar prompt para iterar sobre los 5 OEs explícitamente
3. Validar que ML_RE_OE_xx exista para cada OBJ_OE_xx presente

---

### 2.10 A20_redactor

**Problemas detectados:**

| ID | Problema | Archivo:Línea | Severidad |
|----|----------|---------------|-----------|
| A20-1 | 9 secciones tipo tabla vacías [PENDIENTE] | content_generator.py:98-152 | CRITICA |
| A20-2 | Extensión insuficiente en 2 secciones narrativas | validator.py:92-104 | ALTA |
| A20-3 | Pérdida de 16 títulos (14 vs 30 originales) | agent.py:163, docx_writer.py:114 | ALTA |
| A20-4 | 2 secciones saltadas sin retry semántico | agent.py:194-198 | MEDIA |

**Causa raíz A20-1:** `_extract_table_data()` (líneas 98-138) solo parsea arrays JSON `[...]` con regex `r'\[[\s\S]*?\]'`. Los datos canónicos frecuentemente son objetos JSON `{...}` o dicts de dicts, que el regex no captura. Resultado: rows=[] → validador rechaza → `[PENDIENTE]`.

**Causa raíz A20-2:** El canal 2 (narrativa_con_datos) genera contenido una sola vez. Si el word count < mínimo de la sección, no hay retry.

**Causa raíz A20-3:** `_insert_paragraph_after()` (línea 163) inserta nuevos párrafos por índice numérico. Al insertar, los índices posteriores se desplazan pero no se actualizan, causando que títulos posteriores apunten a posiciones incorrectas.

**Correcciones planificadas:**

1. Agregar 3 parsers adicionales en `_extract_table_data()`:
   - JSON object `{...}` → keys como columnas
   - Lista de diccionarios → filas directas
   - Texto markdown con `|` → parse tabla
   Orden: JSON array → JSON object → dict list → markdown → key-value fallback
2. Retry de extensión: si word count < mínimo, segundo LLM call con instrucción de ampliación
3. Referenciar párrafos por UUID en vez de índice numérico
4. Integrar `rag_enhancer.structured_data_for_tables()` cuando placeholder requiere tabla pero RAG retorna narrativa
5. Encoding seguro via `shared.configure_encoding()`

---

## 3. Arquitectura de la Capa `shared/`

### 3.1 Estructura de archivos

```
shared/
├── __init__.py              — configure_encoding() + re-exports
├── sanitizer.py             — Post-procesamiento de output LLM
├── semantic_validator.py    — Validación de coherencia temática
└── rag_enhancer.py          — Mejoras al RAG (threshold, fallbacks, tablas)
```

### 3.2 `shared/sanitizer.py`

**Input:** `(llm_data: dict, metadata: dict)` → `(cleaned_data: dict, warnings: list)`

**Pipeline de sanitización:**

| Paso | Operación | Detalle |
|------|-----------|---------|
| 1 | Normalizar tipos | String → int/float según `metadata[key].tipo` |
| 2 | Detectar inversiones min/max | Pares configurables: (CONV_007,008), (CONV_011,012) |
| 3 | Validar rangos por tipo | porcentaje: 0-100; monto_eur: >0; meses: >0 |
| 4 | Detectar confusión porcentaje/monto | Si CONV_009 > 100 → warning "probablemente es monto" |
| 5 | Limpiar strings | trim, normalizar espacios múltiples |

**Función adicional:** `safe_print(text)` — reemplaza caracteres no-cp1252 con equivalentes ASCII.

### 3.3 `shared/semantic_validator.py`

**Input:** `(generated_data: dict, anchor_text: str, gravity_fields: dict)` → `(score: float, errors: list, warnings: list)`

**Algoritmo:**

1. Extraer keywords significativas del `anchor_text` (DEL_014 típicamente), ignorando stopwords español
2. Extraer keywords del output generado
3. Calcular `score = keywords_ancla_en_output / total_keywords_ancla`
4. Calcular `gravity_score` para cada campo gravitacional (CONV_013, ONG_015)
5. Decisión:
   - score >= 0.6 → OK
   - 0.4 <= score < 0.6 → warning
   - score < 0.4 → blocking_error
   - gravity_score > score → blocking_error con campo identificado

**Configuración por agente:**

| Agente | anchor_key | gravity_fields | target_keys |
|--------|-----------|----------------|-------------|
| A05 | DEL_014 | CONV_013 | PROB_PC, PROB_CD_01-05 |
| A06 | PROB_PC | CONV_013 | OBJ_001, OBJ_OG |
| A08 | OBJ_OG | - | ORA_OG, ORA_OE |
| A09 | PROB_PC | CONV_013, ONG_015 | ACT_NARRATIVA |
| A10 | OBJ_OG | - | ML_LOGFRAME |

### 3.4 `shared/rag_enhancer.py`

**Función 1:** `recommended_threshold(query: str) → int`
- Calcula umbral dinámico: `max(3, palabras_significativas * 0.4)`
- Reemplaza el hardcoded score=2 en `resolve_semantic()`

**Función 2:** `fallback_from_ora(canonical: dict) → dict`
- Para A10: mapea ORA_ACT_1_1..1_4 → MT_ACT_OE_01 como sustituto
- Retorna dict con MT_ACT_OE_01..05 provisionales + warnings

**Función 3:** `structured_data_for_tables(rag_result: dict, canonical: dict) → list[dict]`
- Para A20: convierte data_items RAG en filas tabulares
- Intenta: JSON → dict-to-rows → key-value pairs

### 3.5 Cambio en data_store.py (todos los agentes)

Un solo cambio retrocompatible en `resolve_semantic()` (línea 342):
```python
def resolve_semantic(self, project_id, requires_semantic, min_score=2):
    # línea 373: if results and results[0]['score'] >= min_score:
```
Default=2 preserva comportamiento actual. Agentes que usen `rag_enhancer` pasan valor calculado.

### 3.6 Flujo integrado

```
run.py
  │
  ├─ shared.configure_encoding()
  ├─ store = DataStore()
  ├─ agent.execute()
  │     │
  │     ├─ RAG Layer 1: discover_agents (memoria)
  │     ├─ RAG Layer 2: retrieve_data (datos)
  │     ├─ resolve_semantic(min_score=rag_enhancer.recommended_threshold())
  │     │
  │     ├─ LLM genera (prompt con ancla semántica, CONV_013 degradado)
  │     │
  │     ├─ shared.sanitizer.sanitize()        ← NUEVO
  │     ├─ shared.semantic_validator.validate() ← NUEVO
  │     ├─ validate() estructural              (existente)
  │     │
  │     └─ return result con canonical_data
  │
  ├─ if result['canonical_data']:   ← GUARDADO PARCIAL (antes: if success)
  │     save_results()
  │     write_agent_memory()
  │
  └─ log_execution()
```

---

## 4. Resumen de Cambios por Archivo

### Archivos NUEVOS (4)

| Archivo | Líneas est. | Descripción |
|---------|-------------|-------------|
| shared/__init__.py | ~30 | configure_encoding() + re-exports |
| shared/sanitizer.py | ~120 | Post-procesamiento LLM |
| shared/semantic_validator.py | ~150 | Coherencia temática |
| shared/rag_enhancer.py | ~100 | Threshold, fallbacks, tablas |

### Archivos MODIFICADOS por agente

| Agente | run.py | agent.py | data_store.py | Otros |
|--------|--------|----------|---------------|-------|
| A02 | guardado parcial, encoding | prompt, sanitizer, RAG call | min_score param | - |
| A03 | guardado parcial, encoding | FIELD_KEY_ALIASES | min_score param | - |
| A04 | encoding | flujo separado datos/LLM | min_score param | - |
| A05 | encoding | anclaje prompt, firewall CONV_013, semantic_validator, retry semántico | min_score param | validate.py: coherencia |
| A06 | encoding | verificación herencia, sanitizer | min_score param | - |
| A07 | encoding | sanitizer, semantic_validator | min_score param | - |
| A08 | encoding | sanitizer, semantic_validator, validación completitud | min_score param | - |
| A09 | encoding | tipos obligatorios en prompt, cadena causal, coherencia causal | min_score param | - |
| A10 | encoding | fallback ORA→MT, 5 OEs en prompt, validar completitud | min_score param | - |
| A20 | encoding | parsers tabla, retry extensión, UUID párrafos, RAG→tabla | min_score param | content_generator.py, docx_writer.py |

### Patrón de cambio en run.py (TODOS los agentes)

```python
# AGREGAR al inicio:
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'shared'))
from shared import configure_encoding
configure_encoding()

# CAMBIAR línea de guardado:
# ANTES: if result['success']:
# DESPUES: if result.get('canonical_data'):
```

### Patrón de cambio en data_store.py (TODOS los agentes)

```python
# CAMBIAR firma de resolve_semantic:
# ANTES: def resolve_semantic(self, project_id, requires_semantic):
# DESPUES: def resolve_semantic(self, project_id, requires_semantic, min_score=2):

# CAMBIAR línea de threshold:
# ANTES: if results and results[0]['score'] >= 2:
# DESPUES: if results and results[0]['score'] >= min_score:
```

---

## 5. Riesgos y Mitigación

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|-------------|---------|------------|
| Sanitizer corrige valor correcto (falso positivo) | Baja | Media | Solo emite warnings, no blocking_errors. El usuario revisa. |
| Semantic validator rechaza contenido válido | Media | Alta | Threshold 0.4 es conservador. Score < 0.4 significa < 40% de keywords coinciden — muy improbable en contenido correcto. |
| Fallback ORA→MT produce logframe de menor calidad | Media | Media | Warning explícito "Ejecutar A19 para mayor rigor". Datos provisionales, no finales. |
| UUID de párrafos rompe templates existentes | Baja | Alta | UUIDs son internos al procesamiento, no se escriben en el .docx final. |
| Guardado parcial genera datos inconsistentes | Media | Media | Flag `partial: True` en resultado. Downstream agents verifican con `is_ready()`. |

---

## 6. Orden de Implementación Recomendado

### Fase 1: Capa shared/ (sin romper nada existente)
1. `shared/__init__.py`
2. `shared/sanitizer.py`
3. `shared/semantic_validator.py`
4. `shared/rag_enhancer.py`

### Fase 2: Cambios universales (todos los agentes)
5. Encoding en todos los `run.py`
6. Guardado parcial en todos los `run.py`
7. `min_score` param en todos los `data_store.py`

### Fase 3: Agentes críticos
8. A05 — anclaje, firewall, semantic_validator, retry
9. A02 — prompt, sanitizer, RAG call
10. A20 — parsers tabla, extensión, UUID

### Fase 4: Agentes restantes
11. A04 — flujo separado, campos numéricos
12. A03 — aliases
13. A09 — tipos obligatorios, coherencia causal
14. A10 — fallback ORA→MT, completitud
15. A06, A07, A08 — integrar sanitizer + semantic_validator
