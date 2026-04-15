# PROMPT CLAUDE CODE — FASE 12: GENERACIÓN AUTOMÁTICA DE TESIS DE MAESTRÍA
# Proyecto FORMULADOR · Python + CustomTkinter · SQLite
# v3.0 — incorpora 4 correcciones tras revisión completa del código fuente:
#   C1: investigacion_oe_service.py — investigaciones por OE (ignoradas en v2)
#   C2: costos_bolivia_service.py  — tabla de costos reales del país
#   C3: eu_context.py / LimitesEU  — límites financieros de convocatoria
#   C4: _fase3.py prompt           — campos ricos del JSON F3 (hipótesis,
#                                    pregunta investigación, vars. mediadoras)
# ─────────────────────────────────────────────────────────────────────────────

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 0 — LEE ESTOS ARCHIVOS ANTES DE ESCRIBIR CUALQUIER CÓDIGO
## ══════════════════════════════════════════════════════════════════

Sin esta lectura no puedes conocer los patrones, convenciones de nombres
y estructuras de datos exactas del proyecto. Lee en este orden:

```bash
# 0.1 Árbol del proyecto
find src/formulador -name "*.py" | sort

# 0.2 Modelo de datos canónico (lo más importante)
cat src/formulador/core/models.py

# 0.3 Patrón de fase y registro
cat src/formulador/core/phase_registry.py
cat src/formulador/phases/base.py

# 0.4 Servicio RAG+LLM+DOCX de Fase 11 (TU REFERENCIA PRINCIPAL)
#     Contiene: _Chunk, _build_rag_corpus, extraer_datos_completos,
#               rellenar_seccion, build_prompt_seccion, generar_docx_a1
cat src/formulador/services/fase11_docgen_service.py

# 0.5 Servicio RAG+LLM de Fase 7 (referencia alternativa, patrón FAISS/TF-IDF)
cat src/formulador/services/fase7_docgen_service.py

# 0.6 LLMService (call_and_parse retorna LLMResult con .data/.raw/.error)
cat src/formulador/services/llm_service.py

# 0.7 CasoService y _COMPLETION_MAP (para registrar la fase correctamente)
cat src/formulador/services/caso_service.py

# 0.8 Schema SQLite y patrón de migración
cat src/formulador/repositories/database.py

# 0.9 Pantalla más reciente como plantilla UI (CustomTkinter)
cat src/formulador/ui/screens/fase11_screens.py

# 0.10 main_window para registrar el botón de navegación
cat src/formulador/ui/main_window.py

# 0.11 Dependencias disponibles
cat pyproject.toml

# ── NUEVOS archivos a leer (correcciones v3) ──────────────────────
# C1: Investigaciones profundas por OE — cada una es ~900 palabras
#     con estado del arte, casos internacionales e indicadores
cat src/formulador/services/investigacion_oe_service.py

# C2: Costos de referencia reales del país (tabla JSON con precios de mercado)
cat src/formulador/services/costos_bolivia_service.py
cat src/formulador/config/data/costos_bolivia.json   # si existe

# C3: Dataclass LimitesEU con límites financieros de la convocatoria
cat src/formulador/services/eu_context.py

# C4: Prompts de Fase 3 — estructura real del JSON F3 (hipótesis,
#     pregunta de investigación, variables mediadoras/control)
cat src/formulador/config/prompts/_fase3.py
```

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 1 — ROL Y OBJETIVO
## ══════════════════════════════════════════════════════════════════

Eres arquitecto senior Python especializado en generación documental
académica con LLM. Tu tarea es implementar la **Fase 12** de FORMULADOR.

### Qué debe hacer la Fase 12

Leer **todos los datos ya calculados y aprobados** en las Fases
EU → ONG → 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11
y generar automáticamente un documento DOCX de **tesis de maestría**
con estas propiedades:

1. **Basada en datos reales del proyecto**: cada capítulo extrae datos
   del `CasoModel` mediante los mismos helpers que ya usa `extraer_datos_completos()`
   en `fase11_docgen_service.py`. No se inventa nada.

2. **RAG sobre datos de fases + corpus bibliográfico + investigaciones OE**:
   reutilizar `_build_rag_corpus()` y `_Chunk` de `fase11_docgen_service.py`,
   ampliados con chunks de los PDFs descargados en Fase 4.2 **y** con los
   PDFs de investigaciones por OE generados por `investigacion_oe_service.py`.

3. **LLM como redactor académico**: cada sección narrativa llama al
   LLMService con el texto de datos como contexto, igual que
   `rellenar_seccion()` en Fase 11 pero con prompts de tono académico.

4. **Reutilización de F11 y F3**: las secciones narrativas ya generadas en
   Fase 11 (pertinencia, diseño, sostenibilidad, metodología) se inyectan
   directamente en los capítulos correspondientes; la pregunta de
   investigación e hipótesis de F3 se usan sin regenerar con LLM.

5. **Modo offline garantizado**: si el LLM no responde, generar el
   documento con plantillas de texto estructurado usando los datos crudos.

6. **Sin interrupciones**: cualquier error en una sección se registra
   y la generación continúa.

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 2 — DICT CANÓNICO: `extraer_datos_completos(caso)` + EXTENSIÓN
## ══════════════════════════════════════════════════════════════════

La Fase 12 llama a `extraer_datos_completos(caso)` de
`fase11_docgen_service.py` para obtener el dict ya probado,
y luego lo extiende con los campos que la tesis necesita.

### 2.1 Claves del dict base (ya calculadas por `extraer_datos_completos`)

```python
datos = extraer_datos_completos(caso)

# ── IDENTIFICACIÓN DEL PROYECTO ────────────────────────────────────
datos["titulo"]                  # Título oficial del proyecto (F_EU / caso.nombre)
datos["numero_convocatoria"]     # Número convocatoria UE
datos["ubicacion"]               # Localización construida (canton, provincia, depto, país)
datos["pais"]                    # caso.f0_pais
datos["donde"]                   # Descripción libre del área (caso.donde)
datos["duracion_meses"]          # Duración en meses (F5.3 / F_EU)

# ── PROBLEMA Y DIAGNÓSTICO (Fases 0 y 1) ───────────────────────────
datos["problema"]                # caso.problema
datos["problema_ampliado"]       # caso.problema_ampliado (50–100 palabras)
datos["quien_que"]               # Población objetivo (caso.quien_que)
datos["causas_directas"]         # list[str] – get_causas_directas()
datos["causas_estructurales"]    # list[str] – get_causas_estructurales()
datos["consecuencias_directas"]  # list[str] – get_consecuencias_directas()
datos["consecuencias_sistemicas"]# list[str] – get_consecuencias_sistemicas()

# ── OBJETIVOS Y SOLUCIÓN (Fase 2) ──────────────────────────────────
datos["og_final"]                # Objetivo general aprobado
datos["oes_finales"]             # list[str] – objetivos específicos aprobados
datos["solucion"]                # Solución propuesta aprobada
datos["vd"]                      # dict: nombre, definicion, indicador, unidad
datos["vis"]                     # list[dict]: variables independientes

# ── RESULTADOS Y ACTIVIDADES (Fases 5, 7) ──────────────────────────
datos["resultados"]              # list[str] – extraídos del logframe F5/F7
datos["actividades"]             # list[dict] – del logframe F5.2 / F7
datos["indicadores"]             # list[dict] – F7 > F5 > F4.4
datos["ml_resumido"]             # list[tuple] – 4 filas del logframe
datos["gantt"]                   # list[dict] – del F8.2

# ── EQUIPO Y PRESUPUESTO (Fases 8, 10) ─────────────────────────────
datos["rrhh"]                    # list[dict] – F8.3 personal
datos["importe_eur"]             # Presupuesto total en EUR
datos["porcentaje_ue"]           # % de aportación UE

# ── ONG Y CONVOCATORIA ──────────────────────────────────────────────
datos["ong"]                     # dict – datos de la ONG
datos["representante"]           # dict – representante legal
datos["nombre_solicitante"]      # ong["razon_social"]
datos["convocatoria"]            # dict – datos de la convocatoria EU
datos["proyecto_eu"]             # dict – datos del proyecto EU
datos["lineamientos"]            # dict – lineamientos de la convocatoria
datos["experiencia_ong"]         # Experiencia de la ONG

# ── RESULTADOS DE CADA FASE (raw) ──────────────────────────────────
datos["f3_consistencia"]         # get_fase3_resultado()
datos["f4_5_sustentos"]          # get_fase4_5_resultado()
datos["f4_6_presupuesto_acciones"]
datos["f5_logframe"]             # get_fase5_resultado()
datos["f5_2_actividades"]        # get_fase5_2_resultado()
datos["f5_3_presupuesto"]        # get_fase5_3_resultado()
datos["f6_operacionalizacion"]   # get_fase6_resultado()
datos["f7_marco_logico"]         # get_fase7_resultado()
datos["f8_1_presupuesto"]        # get_fase8_presupuesto()
datos["f8_2_gantt"]              # get_fase8_gantt()
datos["f8_3_rrhh"]               # get_fase8_rrhh()
datos["f9_ficha_legal"]          # get_fase9_resultado()
datos["f10_ficha_financiera"]    # get_fase10_resultado()
```

### 2.2 Extensión del dict para la Fase 12

```python
# ── CAMPOS PROPIOS DE LA TESIS (nuevos en el CasoModel) ────────────
datos["tesis_autor"]        = caso.tesis_autor        or "[PENDIENTE]"
datos["tesis_director"]     = caso.tesis_director     or "[PENDIENTE]"
datos["tesis_institucion"]  = caso.tesis_institucion  or "[PENDIENTE]"
datos["tesis_idioma"]       = caso.tesis_idioma       or "es"

# ── DATOS ADICIONALES DEL CASO ─────────────────────────────────────
datos["f0_departamento"]    = caso.f0_departamento
datos["f0_provincia"]       = caso.f0_provincia
datos["f0_canton"]          = caso.f0_canton
datos["variable_dep_principal"] = caso.variable_dependiente_principal
datos["unidad_analisis"]    = caso.unidad_analisis
datos["fenomeno_observable"]= caso.fenomeno_observable
datos["justificacion_var"]  = caso.justificacion_variable
datos["opciones_medicion"]  = caso.get_opciones_medicion()

# ── TEXTO DE FASE 11 REUTILIZABLE ───────────────────────────────────
f11 = caso.get_fase11_resultado()
datos["f11_pertinencia"]    = f11.get("sec_1_5", "")
datos["f11_diseno"]         = f11.get("sec_1_6", "")
datos["f11_indicadores"]    = f11.get("sec_1_7", "")
datos["f11_descripcion"]    = f11.get("sec_2_2_1", "")
datos["f11_pertinencia_ext"]= f11.get("sec_2_2_2", "")
datos["f11_metodologia"]    = f11.get("sec_2_2_5", "")
datos["f11_sostenibilidad"] = f11.get("sec_2_2_6", "")

# ── CORPUS BIBLIOGRÁFICO (Fase 4.2) ─────────────────────────────────
datos["corpus_manifest"]    = caso.get_fase4_corpus_manifest()
datos["corpus_dir"]         = caso.fase4_corpus_dir
datos["f4_antecedentes"]    = caso.get_fase4_antecedentes()

# ══════════════════════════════════════════════════════════════════
# [C1] CORRECCIÓN: Investigaciones profundas por OE
#      generadas por investigacion_oe_service.py
#      Cada archivo es un PDF de ~900 palabras con:
#      1. Estado del arte  2. Soluciones con evidencia empírica
#      3. Casos internacionales  4. Mejores prácticas
#      5. Barreras y cómo superarlas  6. Indicadores de éxito
# ══════════════════════════════════════════════════════════════════
datos["investigaciones_oe"] = _buscar_investigaciones_oe(caso.fase4_corpus_dir)
# Implementar _buscar_investigaciones_oe:
#   - Buscar archivos PDF en corpus_dir con nombre que contenga
#     "investigacion_OE" o "investigacion_oe" (patrón del servicio)
#   - Para cada PDF: extraer texto con pypdf, truncar a 6000 chars
#   - Retornar list[dict]: [{oe_idx, titulo_oe, texto, ruta}]
#   - Si corpus_dir vacío o no existen → retornar []
# Uso en tesis:
#   Cap. 2.7 (estado del arte): inyectar como RAG chunks
#   Cap. 4.9 (sustento técnico): inyectar sección 2 de cada investigación

# ══════════════════════════════════════════════════════════════════
# [C2] CORRECCIÓN: Tipo de cambio y costos de referencia del país
#      desde costos_bolivia_service.py
# ══════════════════════════════════════════════════════════════════
from formulador.services.costos_bolivia_service import get_tipo_cambio
_tc = get_tipo_cambio(datos["pais"])  # dict con "moneda", "tasa", "fecha"
datos["tipo_cambio_eur_local"] = _tc
# Uso en tesis:
#   Cap. 7.2 (parámetros presupuestarios): moneda local, tasa de cambio,
#             costos indirectos máx (de LimitesEU), inflación anual
#   Cap. 7.4 (presupuesto detallado): nota sobre moneda de referencia

# ══════════════════════════════════════════════════════════════════
# [C3] CORRECCIÓN: Límites financieros de la convocatoria EU
#      desde eu_context.extraer_limites_eu(caso) → LimitesEU
# ══════════════════════════════════════════════════════════════════
from formulador.services.eu_context import extraer_limites_eu
_lim = extraer_limites_eu(caso)
datos["limites_eu"] = {
    "subvencion_max_eur":         _lim.subvencion_max_eur,
    "subvencion_min_eur":         _lim.subvencion_min_eur,
    "cofinanciacion_min_pct":     _lim.cofinanciacion_min_pct,
    "cofinanciacion_max_pct":     _lim.cofinanciacion_max_pct,
    "financiacion_eu_max_pct":    _lim.financiacion_eu_max_pct,
    "costes_indirectos_max_pct":  _lim.costes_indirectos_max_pct,
    "reserva_imprevistos_max_pct":_lim.reserva_imprevistos_max_pct,
    "duracion_max_meses":         _lim.duracion_max_meses,
    "duracion_min_meses":         _lim.duracion_min_meses,
}
# Uso en tesis:
#   Cap. 1.7 (alcance): duración min/max de la convocatoria
#   Cap. 7.2 (parámetros presupuestarios): subvención máx, % cofinanciación,
#             % costes indirectos, % reserva imprevistos
#   Cap. 8.3 (riesgos): riesgo financiero si presupuesto > subvencion_max

# ══════════════════════════════════════════════════════════════════
# [C4] CORRECCIÓN: Campos ricos del JSON de Fase 3
#      Estructura real según _fase3.py / FASE3_MATRIZ_PROMPT:
#        f3["pregunta_investigacion"]["principal"]   → pregunta central
#        f3["pregunta_investigacion"]["subpreguntas"]→ list[str], una por OE
#        f3["hipotesis"]                             → list[dict]
#          cada hipótesis: {id, enunciado, variable, direccion}
#        f3["variables"]["vms"]                      → vars. mediadoras
#        f3["variables"]["vcs"]                      → vars. de control
#        f3["validacion_consistencia"]["riesgos"]    → list[str]
# ══════════════════════════════════════════════════════════════════
_f3 = datos.get("f3_consistencia", {})
datos["pregunta_investigacion"] = _f3.get("pregunta_investigacion", {})
# → {"principal": "...", "subpreguntas": ["...", "..."]}
datos["hipotesis"]              = _f3.get("hipotesis", [])
# → [{"id":"H1", "enunciado":"...", "variable":"VI1", "direccion":"positiva"}]
datos["variables_mediadoras"]   = _f3.get("variables", {}).get("vms", [])
# → [{"id":"VM1", "nombre":"...", "definicion_operacional":"..."}]
datos["variables_control"]      = _f3.get("variables", {}).get("vcs", [])
# → [{"id":"VC1", "nombre":"...", "definicion_operacional":"..."}]
datos["riesgos_consistencia"]   = (
    _f3.get("validacion_consistencia", {}).get("riesgos", [])
)
# → list[str]: riesgos metodológicos detectados en la consistencia
# Uso en tesis:
#   Cap. 1.3 (planteamiento): usar datos["pregunta_investigacion"]["principal"]
#             directamente [AUTO], sin regenerar con LLM
#   Cap. 6.1 (introducción metodología): usar subpreguntas, una por OE
#   Cap. 6.2 (diseño): hipótesis completas con dirección
#   Cap. 6.4 (variables independientes): mencionar vars. mediadoras/control
#   Cap. 4.10 (coherencia del diseño): riesgos_consistencia como base
```

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 3 — PATRÓN RAG (REUTILIZAR Y EXTENDER fase11_docgen_service.py)
## ══════════════════════════════════════════════════════════════════

### 3.1 Reutilización del RAG existente

```python
from formulador.services.fase11_docgen_service import (
    _Chunk,
    _build_rag_corpus,      # corpus de datos de fases F0–F10
    _retrieve,              # TF-IDF / cosine similarity
    _format_context,        # formatea chunks como contexto para LLM
    extraer_datos_completos,
)
```

### 3.2 Extensión: chunks de PDFs del corpus bibliográfico

```python
def _build_pdf_chunks(datos: dict, max_pdfs: int = 5,
                      max_chars: int = 3000) -> list[_Chunk]:
    """
    Extrae texto de los PDFs descargados en Fase 4.2.
    Ordena el corpus por pertinencia DESC, procesa los max_pdfs mejores.
    Usa pypdf; si un PDF falla → continuar en silencio.
    """
    import os
    manifest = datos.get("corpus_manifest", [])
    corpus_dir = datos.get("corpus_dir", "")
    if not manifest or not corpus_dir:
        return []
    sorted_manifest = sorted(manifest,
                             key=lambda x: int(x.get("pertinencia", 0)),
                             reverse=True)
    chunks = []
    count = 0
    for entry in sorted_manifest:
        if count >= max_pdfs:
            break
        pdf_path = entry.get("ruta_pdf", "")
        if not pdf_path or not os.path.isfile(pdf_path):
            continue
        try:
            import pypdf
            reader = pypdf.PdfReader(pdf_path)
            text = " ".join(
                page.extract_text() or "" for page in reader.pages
            )[:max_chars]
            if text.strip():
                titulo = entry.get("titulo", "Sin título")
                autores = entry.get("autores", [])
                año = entry.get("año", "")
                autor_str = autores[0] if autores else ""
                tags = set(entry.get("resumen", "").lower().split()[:20])
                chunks.append(_Chunk(
                    source="corpus_bib",
                    topic=f"{autor_str} ({año}) — {titulo}",
                    text=text,
                    tags=tags,
                ))
                count += 1
        except Exception:
            continue
    return chunks
```

### 3.3 [C1] Extensión: chunks de investigaciones por OE

```python
def _buscar_investigaciones_oe(corpus_dir: str) -> list[dict]:
    """
    Busca los PDFs generados por investigacion_oe_service.py.
    El servicio los guarda en corpus_dir con nombre que contiene
    'investigacion_OE' o 'investigacion_oe' (verificar nombre exacto
    leyendo investigacion_oe_service.py antes de implementar).
    Retorna list[dict]:
      [{oe_idx: int, titulo_oe: str, texto: str, ruta: str}]
    Si corpus_dir está vacío o no hay PDFs → retorna [].
    """
    import os, re
    result = []
    if not corpus_dir or not os.path.isdir(corpus_dir):
        return result
    patron = re.compile(r"investigacion[_-]?oe", re.IGNORECASE)
    for fname in sorted(os.listdir(corpus_dir)):
        if not fname.lower().endswith(".pdf"):
            continue
        if not patron.search(fname):
            continue
        full_path = os.path.join(corpus_dir, fname)
        try:
            import pypdf
            reader = pypdf.PdfReader(full_path)
            texto = " ".join(p.extract_text() or "" for p in reader.pages)
            # Extraer índice OE del nombre del archivo (OE1, OE2, ...)
            m = re.search(r"OE(\d+)", fname, re.IGNORECASE)
            oe_idx = int(m.group(1)) if m else len(result) + 1
            result.append({
                "oe_idx": oe_idx,
                "titulo_oe": fname.replace(".pdf", "").replace("_", " "),
                "texto": texto[:8000],  # truncar para no saturar contexto
                "ruta": full_path,
            })
        except Exception:
            continue
    return result


def _investigaciones_oe_a_chunks(investigaciones: list[dict]) -> list[_Chunk]:
    """Convierte las investigaciones por OE en _Chunk para el RAG."""
    chunks = []
    for inv in investigaciones:
        texto = inv.get("texto", "")
        oe_idx = inv.get("oe_idx", "?")
        titulo = inv.get("titulo_oe", f"Investigación OE{oe_idx}")
        if not texto.strip():
            continue
        # Extraer sección de estado del arte (sección 1 del informe)
        # y sección de soluciones (sección 2) por separado
        for sec_num, sec_label, tags in [
            (1, "Estado del arte",
             {"estado", "arte", "evidencia", "literatura", "revision"}),
            (2, "Soluciones con evidencia empírica",
             {"solucion", "intervencion", "evidencia", "efecto", "impacto"}),
            (3, "Casos internacionales",
             {"caso", "internacional", "experiencia", "referencia"}),
        ]:
            fragmento = _extraer_seccion_texto(texto, sec_num, max_chars=2000)
            if fragmento:
                chunks.append(_Chunk(
                    source=f"investigacion_OE{oe_idx}",
                    topic=f"{sec_label} — OE{oe_idx}: {titulo}",
                    text=fragmento,
                    tags=tags,
                ))
    return chunks


def _extraer_seccion_texto(texto: str, num_sec: int,
                            max_chars: int = 2000) -> str:
    """Extrae la sección N de un informe de investigacion_oe_service
    (texto plano numerado, sin markdown, según su PROMPT_TEMPLATE).
    """
    import re
    pat = re.compile(rf"^{num_sec}\.\s+[A-ZÁÉÍÓÚÑ]", re.MULTILINE)
    m = pat.search(texto)
    if not m:
        return ""
    inicio = m.start()
    pat_next = re.compile(rf"^{num_sec + 1}\.\s+[A-ZÁÉÍÓÚÑ]", re.MULTILINE)
    m_next = pat_next.search(texto, inicio + 1)
    fin = m_next.start() if m_next else inicio + max_chars * 2
    return texto[inicio:fin].strip()[:max_chars]
```

### 3.4 Corpus RAG unificado

```python
def _construir_corpus_rag(datos: dict) -> list[_Chunk]:
    """
    Construye el corpus RAG completo combinando:
      1. Corpus de datos de fases F0–F10 (ya probado, de F11)
      2. PDFs bibliográficos de Fase 4.2
      3. [C1] Investigaciones por OE de investigacion_oe_service
    """
    corpus_fases = _build_rag_corpus(datos)
    corpus_pdfs  = _build_pdf_chunks(datos, max_pdfs=5, max_chars=3000)
    corpus_oe    = _investigaciones_oe_a_chunks(
                       datos.get("investigaciones_oe", []))
    return corpus_fases + corpus_pdfs + corpus_oe
```

### 3.5 System prompt para la tesis

```python
SYSTEM_PROMPT_TESIS = (
    "Eres un redactor académico senior especializado en formulación de proyectos "
    "sociales con financiación de la Unión Europea. "
    "Redactas en {idioma} con tono académico formal y estructura APA 7. "
    "REGLAS ABSOLUTAS:\n"
    "1. Usas SOLO los datos proporcionados en el contexto. "
    "NUNCA inventas cifras, nombres, entidades ni estadísticas.\n"
    "2. Si un dato aparece como [PENDIENTE], lo mantienes como "
    "'[PENDIENTE — completar: nombre_campo]' sin inventar un valor.\n"
    "3. Cuando citas fuentes del corpus bibliográfico usas formato APA inline: "
    "(Apellido, Año).\n"
    "4. Respondes ÚNICAMENTE con el texto del apartado solicitado. "
    "Sin preamble, sin markdown, sin encabezados propios.\n"
    "5. Extensión objetivo: {palabras} palabras (±10%)."
)
```

### 3.6 Función de llamada al LLM con fallback offline

```python
def _llamar_llm_tesis(llm_service, seccion: str, user_prompt: str,
                      max_tokens: int = 2000,
                      cancel_event=None) -> str:
    """
    Llama al LLM y retorna texto plano (no JSON).
    Igual que fase7_docgen_service.py: llama a llm_service._call_api()
    directamente para obtener texto plano sin JSON.
    Si falla → retornar _plantilla_offline(seccion, user_prompt).
    """
```

### 3.7 Estrategia de recuperación por sección

| Tipo de sección                | Estrategia RAG                                       |
|-------------------------------|------------------------------------------------------|
| Datos estructurados (tablas)  | Directo del dict `datos`, sin LLM                   |
| Narrativa del proyecto        | `_retrieve(corpus_fases, query, top_k=5)` + LLM     |
| Marco teórico (Cap. 2)        | `_retrieve(corpus_pdfs + corpus_oe, q, 7)` + LLM   |
| Investigaciones OE (Cap. 2.7) | chunks `investigacion_OE*` → sin LLM (texto directo)|
| Sección ya en F11             | `datos["f11_clave"]` → adaptar tono + LLM           |
| Tablas MML / presupuesto      | AUTO desde `datos["f5_logframe"]` / `datos["f8_1_presupuesto"]` |
| Pregunta investigación        | [AUTO] desde `datos["pregunta_investigacion"]`       |
| Hipótesis                     | [AUTO] desde `datos["hipotesis"]`                    |

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 4 — ESTRUCTURA COMPLETA DEL DOCUMENTO TESIS
## ══════════════════════════════════════════════════════════════════

Notación:
- **[AUTO]** → datos directos del dict, sin LLM
- **[LLM]** → llamada al LLM con contexto del proyecto (RAG fases F0–F10)
- **[RAG+LLM]** → RAG sobre PDFs bibliográficos + datos del proyecto + LLM
- **[F11→LLM]** → texto de F11 como contexto principal + LLM adapta tono
- **[F3→AUTO]** → dato directo del JSON de Fase 3, sin LLM (ya elaborado)
- **[OE→AUTO]** → texto de investigacion_oe_service, sin LLM

---

### PRELIMINARES

```
[AUTO]   Portada
           datos["titulo"]                → Título del proyecto
           datos["ong"]["razon_social"]   → Nombre de la ONG ejecutora
           datos["tesis_autor"]           → Nombre completo del tesista
           datos["tesis_director"]        → Director/Tutor
           datos["tesis_institucion"]     → Universidad
           datos["convocatoria"]["nombre"]→ Programa/Convocatoria UE
           datos["pais"]                  → País de intervención
           Año de elaboración

[AUTO]   Página de aprobación del tribunal
           Plantilla con líneas de firma (sin datos)

[LLM]    Resumen ejecutivo en español (350 palabras)
           CONTEXTO: datos["problema"] + datos["og_final"] +
           datos["oes_finales"] + datos["solucion"] +
           datos["importe_eur"] + datos["duracion_meses"] +
           datos["ong"]["razon_social"] + datos["convocatoria"]["nombre"]
           Incluir al final: "Palabras clave: [5–7 términos]"

[LLM]    Abstract en inglés (350 palabras)
           CONTEXTO: mismo que resumen ES + instrucción de idioma EN

[AUTO]   Tabla de contenidos (TOC de python-docx)
[AUTO]   Lista de tablas numeradas
[AUTO]   Lista de figuras numeradas
[AUTO]   Lista de siglas y abreviaturas
```

---

### CAPÍTULO 1 — INTRODUCCIÓN

```
1.1  Presentación del trabajo
     [LLM]  CONTEXTO: datos["convocatoria"]["nombre"] +
            datos["ong"]["razon_social"] + datos["og_final"] +
            datos["tesis_institucion"]

1.2  Antecedentes del problema
     [LLM]  CONTEXTO: datos["problema_ampliado"] +
            datos["causas_estructurales"] + datos["pais"]
            RAG query: "antecedentes problema {pais} {sector}"

1.3  Planteamiento del problema y pregunta de investigación
     [AUTO] datos["problema"]               → enunciado central
     [AUTO] datos["problema_ampliado"]      → contexto
     [AUTO] datos["causas_directas"]        → evidencia causal
     [F3→AUTO] datos["pregunta_investigacion"]["principal"]
               → pregunta central YA elaborada en F3, insertar directamente
               SIN regenerar con LLM (ya cumple la regla de alineación OG→pregunta)
     [F3→AUTO] datos["pregunta_investigacion"]["subpreguntas"]
               → una subpregunta por OE, lista numerada

1.4  Justificación del estudio
     [F11→LLM]  Contexto: datos["f11_pertinencia"] (sec. 1.5 de F11)
                Adaptar de "propuesta" a justificación académica en
                3 dimensiones: teórica, práctica, metodológica.

1.5  Objetivo general
     [AUTO]  datos["og_final"]

1.6  Objetivos específicos
     [AUTO]  datos["oes_finales"] → lista numerada

1.7  Alcance del proyecto
     [LLM]  DATOS: datos["pais"] + datos["f0_departamento"] +
            datos["f0_provincia"] + datos["f0_canton"] +
            datos["duracion_meses"] + datos["quien_que"]
            [C3] + datos["limites_eu"]["duracion_max_meses"] y
            datos["limites_eu"]["duracion_min_meses"]
            para contextualizar el alcance dentro de los límites de la convocatoria.

1.8  Limitaciones del estudio
     [LLM]  Derivado de: campos vacíos del dict (marcar [PENDIENTE]),
            [C4] datos["riesgos_consistencia"] (riesgos metodológicos de F3),
            supuestos del logframe.

1.9  Estructura del documento
     [AUTO]  Un párrafo por capítulo (1–10) describiendo su contenido.
```

---

### CAPÍTULO 2 — MARCO TEÓRICO Y CONCEPTUAL

```
2.1  Introducción al capítulo
     [LLM]  Párrafo que contextualiza el marco teórico en el sector
            y país (datos["ong"]["sector_actividad"] + datos["pais"]).

2.2  Enfoques teóricos sobre el sector de intervención
     [RAG+LLM]  RAG query: "teoria {sector} desarrollo social ONG"
                Corpus: corpus_pdfs + corpus_oe (chunks OE estado del arte)
                + corpus_fases
                Citar mínimo 3 fuentes con (Autor, Año).

2.3  Marco conceptual de las variables
     [LLM]  DATOS DIRECTOS:
            - datos["vd"]                   → variable dependiente
            - datos["vis"]                  → variables independientes
            [C4] - datos["variables_mediadoras"] → si existen, incluirlas
            [C4] - datos["variables_control"]    → si existen, incluirlas
            - datos["f6_operacionalizacion"]["matriz_operacionalizacion"]
              → definiciones conceptuales y operacionales ya elaboradas

2.4  Contexto y situación del sector en el país
     [RAG+LLM]  RAG query: "{sector} {pais} situacion estadisticas"
                Datos: datos["problema_ampliado"] + datos["causas_estructurales"]

2.5  Marco normativo e institucional
     [LLM]  DATOS: datos["convocatoria"] + datos["lineamientos"] +
            datos["pais"]
            [C3] + datos["limites_eu"] para mencionar el marco financiero EU.
            Cubrir: ODS relevantes, normativa EU/EuropeAid, marco legal del país.

2.6  Metodología de formulación de proyectos (Marco Lógico PCM)
     [LLM]  Fundamentos del enfoque UE/PCM: fases del ciclo del proyecto,
            árbol de problemas, logframe, indicadores SMART.

2.7  Revisión de antecedentes / Estado del arte
     [OE→AUTO]  Para cada entrada de datos["investigaciones_oe"]:
                Extraer la sección "1. ESTADO DEL ARTE" de cada investigación.
                Presentar como subsecciones 2.7.1, 2.7.2... (una por OE).
                NO llamar al LLM aquí: el texto ya es académico y fue generado
                por investigacion_oe_service.py con SYSTEM_PROMPT académico.
                Completar con chunks de corpus_bib si existen.
                Mínimo 5 fuentes con (Autor, Año).

2.8  Síntesis del capítulo
     [LLM]  Articular marco teórico con la lógica de intervención:
            datos["og_final"] + datos["solucion"] + sector.
```

---

### CAPÍTULO 3 — DIAGNÓSTICO SITUACIONAL

```
3.1  Introducción al capítulo
     [LLM]  Descripción del proceso de diagnóstico y sus herramientas.

3.2  Delimitación del área de intervención
     [LLM]  DATOS: datos["pais"] + datos["f0_departamento"] +
            datos["f0_provincia"] + datos["f0_canton"] + datos["donde"]

3.3  Caracterización de la población objetivo
     [LLM]  DATOS: datos["quien_que"] + datos["ong"]["sector_actividad"]

3.4  Análisis del problema central
     [LLM]  DATOS: datos["problema"] + datos["problema_ampliado"] +
            datos["variable_dep_principal"] + datos["fenomeno_observable"]

3.5  Árbol del Problema
     3.5.1  Causas directas
            [LLM]  datos["causas_directas"] + sustento de
                   datos["f4_5_sustentos"] si existe por cada causa.
     3.5.2  Causas estructurales
            [LLM]  datos["causas_estructurales"]
     3.5.3  Consecuencias directas
            [LLM]  datos["consecuencias_directas"]
     3.5.4  Consecuencias sistémicas
            [LLM]  datos["consecuencias_sistemicas"]
     [AUTO] Tabla árbol del problema (3 col: Causas | PROBLEMA | Efectos)

3.6  Árbol de Objetivos
     [LLM]  DATOS: datos["og_final"] + datos["oes_finales"] +
            datos["solucion"] + datos["resultados"]
     [AUTO] Tabla árbol de objetivos

3.7  Análisis de consistencia interna
     [LLM]  DATOS: datos["f3_consistencia"] completo.
     [C4]   Incluir datos["riesgos_consistencia"] como subsección
            "Riesgos identificados en la consistencia metodológica".
     [AUTO] Tabla de consistencia desde datos["f3_consistencia"]["matriz"]

3.8  Análisis FODA del contexto
     [LLM]  F: datos["ong"]["experiencia"] + datos["f9_ficha_legal"]
            O: datos["lineamientos"] + datos["convocatoria"]
               [C3] + datos["limites_eu"]["subvencion_max_eur"]
            D: datos["riesgos_consistencia"] + campos [PENDIENTE]
            A: datos["causas_estructurales"] + datos["consecuencias_sistemicas"]
     [AUTO] Tabla 2×2 FODA

3.9  Análisis de actores (Stakeholders)
     [LLM]  DATOS: datos["quien_que"] + datos["ong"] + datos["convocatoria"]
     [AUTO] Tabla: Actor | Tipo | Interés | Influencia | Estrategia

3.10 Síntesis del diagnóstico
     [LLM]  Conectar con datos["f11_pertinencia"] si existe.
```

---

### CAPÍTULO 4 — DISEÑO DEL PROYECTO

```
4.1  Introducción al capítulo
     [LLM]  Lógica de intervención del Marco Lógico: inputs → actividades
            → outputs → outcomes → impacto.

4.2  Estrategia de intervención
     [F11→LLM]  datos["f11_diseno"] (sec. 1.6 de F11).

4.3  Objetivo general y específicos
     [AUTO]  datos["og_final"] + datos["oes_finales"]
     [LLM]  Trazabilidad OE → causa atendida.

4.4  Resultados esperados
     [AUTO]  datos["resultados"] → lista del logframe.
     [LLM]  Narrativa por resultado.

4.5  Componentes y actividades
     [AUTO]  Tabla desde datos["actividades"]:
             Código | Descripción | Resultado | Responsable | Duración

4.6  Indicadores de desempeño
     [LLM]  Párrafo introductorio sobre indicadores SMART.
     [AUTO]  Tabla de indicadores del logframe (datos["indicadores"])
     [AUTO]  Tabla de indicadores de ejecución desde datos["f4_5_sustentos"]

4.7  Supuestos y riesgos del diseño
     [LLM]  DATOS: supuestos del logframe (datos["ml_resumido"] col supuestos)
            [C4] + datos["riesgos_consistencia"]

4.8  Matriz del Marco Lógico (Logframe UE)
     [AUTO]  Tabla completa desde datos["f7_marco_logico"] (preferencia)
             o datos["f5_logframe"]["logframe"] (fallback).
             Reutilizar _add_table_marco_logico() de fase11_docgen_service.py.

4.9  Sustento técnico y científico de las intervenciones
     [OE→AUTO + RAG+LLM]
     Para cada VI/acción:
       - Contexto principal [AUTO]: datos["f4_5_sustentos"]["sustentos"]
         → vi_nombre + accion_titulo + sustento_texto + fundamento_teorico
       - [C1] Si existe investigacion_oe correspondiente al OE de esa VI:
         Inyectar la sección "2. SOLUCIONES CON EVIDENCIA EMPÍRICA" y
         "3. CASOS DE REFERENCIA" directamente como evidencia adicional.
         (Texto ya académico, sin regenerar con LLM — solo concatenar)
       - RAG complementario: query con vi_nombre sobre corpus_pdfs

4.10 Análisis de coherencia del diseño
     [LLM]  DATOS: datos["f3_consistencia"]["analisis"] +
            datos["f5_logframe"]["validacion_logica"]
            [C4] + datos["riesgos_consistencia"] para mostrar que los
            riesgos identificados en F3 fueron mitigados en el diseño.
```

---

### CAPÍTULO 5 — PLANIFICACIÓN OPERATIVA

```
5.1  Introducción al capítulo
     [LLM]  Importancia de la planificación operativa en proyectos EU.

5.2  Plan de actividades detallado
     [LLM]  Narrativa de la secuencia lógica.
     [AUTO]  Tabla desde datos["actividades"]

5.3  Cronograma de ejecución (Gantt)
     [LLM]  Explicación de periodización e hitos críticos.
     [AUTO]  Tabla Gantt desde datos["gantt"] o datos["f8_2_gantt"].
             N = datos["duracion_meses"]
             [C3] Verificar coherencia con datos["limites_eu"]["duracion_max_meses"]

5.4  Estructura organizacional
     5.4.1  Roles y responsabilidades
            [LLM]  DATOS: datos["rrhh"] (F8.3)
     5.4.2  Perfiles requeridos
            [AUTO]  Tabla: Cargo | Perfil | Dedicación % | Duración meses
     5.4.3  Capacidad organizacional de la ONG
            [LLM]  datos["f9_ficha_legal"] + datos["ong"]["experiencia_cooperacion"]

5.5  Plan de adquisiciones
     [LLM]  Desde datos["f8_1_presupuesto"]["partidas"] filtrando bienes/servicios.
            [C2] Mencionar referencia a precios de mercado en
            datos["tipo_cambio_eur_local"]["moneda"].

5.6  Gestión de la información
     [LLM]  Sistema de reporte interno al financiador EU.
```

---

### CAPÍTULO 6 — METODOLOGÍA E INSTRUMENTOS DE MEDICIÓN

```
6.1  Introducción al capítulo / Enfoque metodológico
     [LLM]  Enfoque cuantitativo/cualitativo/mixto basado en el tipo de
            indicadores en datos["f6_operacionalizacion"].
     [F3→AUTO] Presentar las subpreguntas de investigación:
               datos["pregunta_investigacion"]["subpreguntas"]
               (ya elaboradas en F3, una por OE — insertar directamente)

6.2  Diseño de la investigación / evaluación
     [LLM]  DATOS: datos["f6_operacionalizacion"]["evaluacion_impacto"]
     [F3→AUTO] Presentar hipótesis completas:
               datos["hipotesis"] → lista con enunciado + dirección
               (texto ya elaborado en F3, insertar directamente sin LLM)

6.3  Variable dependiente
     [AUTO]  datos["vd"]: nombre, definicion, indicador, unidad
     [LLM]  Justificación: datos["justificacion_var"] + datos["unidad_analisis"]

6.4  Variables independientes
     [AUTO]  Tabla desde datos["vis"]: Variable | Definición | Indicador | Unidad
     [LLM]  Narrativa de cómo cada VI influye sobre la VD.
     [C4]   Si datos["variables_mediadoras"] no está vacío:
            Agregar subsección 6.4.1 "Variables mediadoras" con tabla:
            Variable | Definición operacional
     [C4]   Si datos["variables_control"] no está vacío:
            Agregar subsección 6.4.2 "Variables de control" con tabla.

6.5  Matriz de operacionalización de variables
     [AUTO]  Tabla completa desde datos["f6_operacionalizacion"]["matriz_operacionalizacion"]

6.6  Instrumentos y fuentes de datos
     [LLM]  DATOS: medios de verificación del logframe + instrumentos de F6.

6.7  Plan de análisis de datos
     [LLM]  Métodos estadísticos o cualitativos para los indicadores.
```

---

### CAPÍTULO 7 — PRESUPUESTO Y FINANCIAMIENTO

```
7.1  Introducción al capítulo
     [LLM]  Principios presupuestarios del programa EU.

7.2  Supuestos y parámetros presupuestarios
     [LLM]  [C2+C3] DATOS DIRECTOS (presentar como tabla):
            - Moneda de referencia: EUR
            - Moneda local: datos["tipo_cambio_eur_local"]["moneda"]
            - Tipo de cambio: datos["tipo_cambio_eur_local"]["tasa"]
              (fuente: datos["tipo_cambio_eur_local"]["fecha"])
            - Subvención máxima: datos["limites_eu"]["subvencion_max_eur"] EUR
            - Subvención mínima: datos["limites_eu"]["subvencion_min_eur"] EUR
            - Cofinanciación mínima requerida: datos["limites_eu"]["cofinanciacion_min_pct"]%
            - Financiación EU máxima: datos["limites_eu"]["financiacion_eu_max_pct"]%
            - Costes indirectos máx. permitidos: datos["limites_eu"]["costes_indirectos_max_pct"]%
            - Reserva para imprevistos máx.: datos["limites_eu"]["reserva_imprevistos_max_pct"]%
            - Elegibilidad de gastos: según lineamientos de la convocatoria.

7.3  Presupuesto consolidado por componente
     [AUTO]  Tabla desde datos["f5_3_presupuesto"]["presupuesto"]["resumen_por_categoria"]

7.4  Presupuesto detallado
     [AUTO]  Tabla completa desde datos["f8_1_presupuesto"]["partidas"]
             [C2] Añadir nota al pie: "Costos unitarios basados en precios
             de mercado de {datos['pais']} en {datos['tipo_cambio_eur_local']['fecha']}"

7.5  Fuentes de financiamiento
     [LLM]  Descripción narrativa de cada fuente.
     [AUTO]  Tabla desde datos["f10_ficha_financiera"] +
             datos["importe_eur"] + datos["porcentaje_ue"]:
             Fuente | Tipo | Monto EUR | %
             [C3] Verificar que % UE ≤ datos["limites_eu"]["financiacion_eu_max_pct"]

7.6  Análisis de costos por categoría (norma EU)
     [AUTO]  Tabla desde datos["f5_3_presupuesto"]["presupuesto"]["resumen_por_categoria"]
             [C3] Verificar que "costes_indirectos" ≤
             datos["limites_eu"]["costes_indirectos_max_pct"]% del total.
             Si supera el límite → insertar nota de advertencia [PENDIENTE].

7.7  Análisis de sostenibilidad financiera post-proyecto
     [F11→LLM]  datos["f11_sostenibilidad"] → adaptar tono.

7.8  Transparencia y rendición de cuentas
     [LLM]  Mecanismos de control financiero, auditorías.
```

---

### CAPÍTULO 8 — GESTIÓN DE RIESGOS

```
8.1  Introducción al capítulo
     [LLM]  Importancia de la gestión de riesgos en proyectos EU/PCM.

8.2  Metodología de valoración
     [LLM]  Escala probabilidad (1–3) × impacto (1–3) = nivel riesgo.

8.3  Registro de riesgos
     [LLM]  DATOS:
            - Supuestos del logframe:
              datos["f7_marco_logico"]["marco_logico"]["impacto"]["supuestos"]
              datos["f7_marco_logico"]["marco_logico"]["efectos"]["supuestos"]
              datos["f7_marco_logico"]["marco_logico"]["productos"][*]["supuestos"]
              (Fallback: datos["ml_resumido"] columna supuestos)
            [C4] - datos["riesgos_consistencia"] → categoría "diseño"
            [C3] - Riesgo financiero: si datos["importe_eur"] >
                   datos["limites_eu"]["subvencion_max_eur"] → riesgo ALTO
            - datos["pais"] + datos["ong"]["sector_actividad"] → riesgos de contexto
            Identificar mínimo 8 riesgos en 4 categorías:
            contexto | diseño | operativo | financiero
     [AUTO] Tabla: ID | Categoría | Descripción | Prob | Impacto | Nivel |
                   Estrategia | Responsable

8.4  Mapa de calor
     [AUTO] Matriz 3×3 como tabla DOCX con sombreado.

8.5  Plan de respuesta a riesgos críticos
     [LLM]  Para cada riesgo nivel ALTO.

8.6  Monitoreo de riesgos
     [LLM]  Frecuencia, responsable, mecanismo de escalamiento.
```

---

### CAPÍTULO 9 — MONITOREO, EVALUACIÓN Y CIERRE

```
9.1  Introducción al capítulo
     [LLM]  Gestión orientada a resultados y rendición de cuentas EU.

9.2  Sistema de monitoreo
     9.2.1  Indicadores bajo seguimiento
            [LLM]  datos["indicadores"]
     9.2.2  Instrumentos de recolección
            [LLM]  datos["f6_operacionalizacion"]["matriz_*"] → instrumentos
     9.2.3  Flujo de información
            [LLM]
     [AUTO] Tabla: Indicador | Fuente | Frecuencia | Responsable | Instrumento

9.3  Plan de evaluación
     [LLM]  datos["f6_operacionalizacion"]["evaluacion_impacto"]
     [AUTO] Tabla: Tipo | Momento | Alcance | Responsable

9.4  Sostenibilidad de resultados
     [F11→LLM]  datos["f11_sostenibilidad"] → tono académico.

9.5  Plan de comunicación y visibilidad EU
     [LLM]  Requisitos de visibilidad del programa EU.

9.6  Gestión del conocimiento
     [C1]   Si datos["investigaciones_oe"] no está vacío:
            Mencionar que se han generado investigaciones académicas por OE
            como insumo del proceso de formulación — estas constituyen
            capital de conocimiento del proyecto disponible para publicación.
     [LLM]  Sistematización de experiencias, publicaciones previstas.

9.7  Plan de cierre
     [LLM]  Actividades de cierre, transferencia, liquidación, informe final.
```

---

### CAPÍTULO 10 — CONCLUSIONES Y RECOMENDACIONES

```
10.1 Conclusiones generales
     [LLM]  Síntesis crítica del proceso de formulación.
            Mínimo 6 conclusiones numeradas.

10.2 Conclusiones por dimensión
     [LLM]  Una conclusión por capítulo (diagnóstico, diseño,
            planificación, presupuesto, riesgos, M&E).

10.3 Contribución al conocimiento
     [LLM]  Aporte metodológico al campo de formulación de proyectos EU.
            [C1] Si existen investigaciones_oe, mencionar que el proceso
            generó N investigaciones académicas por objetivo específico.

10.4 Recomendaciones para la implementación
     [LLM]  Mínimo 5 recomendaciones.
            [C3] Incluir recomendación sobre vigilancia del cumplimiento
            de los límites financieros de la convocatoria EU
            (datos["limites_eu"]).

10.5 Líneas de investigación futura
     [LLM]  Preguntas abiertas derivadas del proceso.
            [C4] Partir de datos["riesgos_consistencia"] como base de
            temas donde la evidencia sigue siendo débil.
```

---

### REFERENCIAS BIBLIOGRÁFICAS

```
[AUTO]  Desde datos["corpus_manifest"] (get_fase4_corpus_manifest()).
        Para cada entrada: formato APA 7:
          Apellido(s), I. (Año). Título. Revista. https://doi.org/[doi]
        Solo referencias citadas en el cuerpo del texto.
        Orden alfabético por apellido del primer autor.
        [C1] Incluir también las fuentes citadas en las investigaciones_oe
        que pudieron ser referenciadas en Cap. 2.7 y Cap. 4.9.
```

---

### ANEXOS

```
[AUTO]  Anexo A — Árbol del Problema completo
          Datos: datos["causas_directas/estructurales"] + datos["consecuencias_*"]

[AUTO]  Anexo B — Árbol de Objetivos completo

[AUTO]  Anexo C — Matriz de Consistencia completa
          [C4] Tabla desde datos["f3_consistencia"]["matriz"] (campo real del JSON)
          Incluir también columna de hipótesis asociada desde datos["hipotesis"].

[AUTO]  Anexo D — Logframe UE completo
          Reutilizar _add_table_marco_logico() de fase11_docgen_service.py.

[AUTO]  Anexo E — Presupuesto detallado completo

[AUTO]  Anexo F — Cronograma Gantt completo

[AUTO]  Anexo G — Matriz de Operacionalización de Variables
          [C4] Si existen variables mediadoras o de control, incluirlas
          como filas adicionales al final de la tabla.

[AUTO]  Anexo H — Ficha de la ONG

[AUTO]  Anexo I — Registro completo de riesgos
          [C3] Incluir como primera fila: riesgo financiero basado en
          datos["limites_eu"] vs datos["importe_eur"].

[AUTO]  Anexo J — Glosario técnico

[C1]    Anexo K — Resumen de investigaciones por Objetivo Específico
          Una página por OE (si datos["investigaciones_oe"] no está vacío).
          Para cada OE: título, sección 6 "Indicadores de éxito sugeridos",
          y enlace a la sección 2.7.N del Cap. 2.
          (Texto directo desde investigaciones_oe, sin LLM)

[LLM]   Anexo L — Ficha resumen del proyecto (1 página, estilo donante)
          [C3] Incluir: Subvención solicitada | % EU | Límite EU aplicable
```

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 5 — ARCHIVOS A CREAR O MODIFICAR
## ══════════════════════════════════════════════════════════════════

### 5.1  `phases/phase_12.py`

```python
from formulador.core.phase_registry import PhaseRegistry
from formulador.phases.base import PhaseBase

@PhaseRegistry.register
class Phase12GeneracionTesis(PhaseBase):
    @property
    def phase_id(self) -> str:
        return "fase_12"

    @property
    def phase_name(self) -> str:
        return "Generacion de Tesis"

    @property
    def required_phases(self) -> list[str]:
        return ["fase_11"]

    @property
    def steps_count(self) -> int:
        return 1

    def is_complete(self, caso) -> bool:
        return bool(getattr(caso, "tesis_docx_path", ""))
```

### 5.2  `services/thesis_generator_service.py`

```python
def generar_tesis(
    self,
    caso: CasoModel,
    output_dir: str,
    config: dict,
    progress_cb: Callable,
    cancel_event: threading.Event,
) -> dict:
    """
    Orquestación:
    1. extraer_datos_completos(caso) → dict base
    2. Extender con campos de tesis (§2.2):
       - [C1] _buscar_investigaciones_oe(caso.fase4_corpus_dir)
       - [C2] get_tipo_cambio(datos["pais"])
       - [C3] extraer_limites_eu(caso) → datos["limites_eu"]
       - [C4] Desempaquetar campos ricos de f3_consistencia
    3. Construir corpus RAG unificado = _construir_corpus_rag(datos)
    4. Para cada capítulo: _gen_capX(doc, datos, corpus, progress_cb)
    5. Guardar DOCX y actualizar caso.tesis_docx_path
    Retorna: {"docx_path": str, "errores": list[str],
              "secciones_ok": int, "secciones_pendiente": int}
    """
```

### 5.3  `services/thesis_formatter.py`

- Estilos APA 7: Times New Roman 12pt cuerpo, 14pt H1, 13pt H2
- Márgenes: izq 3cm, der/sup/inf 2.5cm
- `agregar_encabezado(doc, texto, nivel)`
- `agregar_parrafo(doc, texto)` — sangría primera línea
- `agregar_tabla(doc, encabezados, filas, landscape=False)`
- `agregar_tabla_logframe(doc, datos)` → reutilizar `_add_table_marco_logico()`
- `agregar_tabla_presupuesto(doc, datos)`
- `agregar_gantt(doc, datos, duracion_meses)`
- `agregar_arbol_problema(doc, datos)`
- `agregar_pendiente(doc, campo)` → párrafo estilizado de aviso
- `aplicar_portada(doc, datos)`

### 5.4  Nuevos campos en `core/models.py`

```python
tesis_autor: str = ""
tesis_director: str = ""
tesis_institucion: str = ""
tesis_idioma: str = "es"
tesis_docx_path: str = ""
tesis_generada_en: str = ""
fase12_tesis_completa: bool = False
```

`to_dict()["fase12"]`:
```python
"fase12": {
    "tesis_autor":           self.tesis_autor,
    "tesis_director":        self.tesis_director,
    "tesis_institucion":     self.tesis_institucion,
    "tesis_idioma":          self.tesis_idioma,
    "tesis_docx_path":       self.tesis_docx_path,
    "tesis_generada_en":     self.tesis_generada_en,
    "fase12_tesis_completa": self.fase12_tesis_completa,
},
```

### 5.5  Migración `repositories/database.py`

```sql
ALTER TABLE casos ADD COLUMN tesis_autor TEXT DEFAULT '';
ALTER TABLE casos ADD COLUMN tesis_director TEXT DEFAULT '';
ALTER TABLE casos ADD COLUMN tesis_institucion TEXT DEFAULT '';
ALTER TABLE casos ADD COLUMN tesis_idioma TEXT DEFAULT 'es';
ALTER TABLE casos ADD COLUMN tesis_docx_path TEXT DEFAULT '';
ALTER TABLE casos ADD COLUMN tesis_generada_en TEXT DEFAULT '';
ALTER TABLE casos ADD COLUMN fase12_tesis_completa INTEGER DEFAULT 0;
```
Usar patrón PRAGMA table_info ya existente.

### 5.6  `caso_service.py` — `_COMPLETION_MAP`

```python
"fase12": {
    "flag": "fase12_tesis_completa",
    "estado": "tesis_generada",
},
```

### 5.7  `ui/screens/fase12_screens.py`

**Panel A — Configuración**:
```
Autor (tesista):    [________________________________]
Director/Tutor:     [________________________________]
Institución:        [________________________________]
Idioma:             (● Español  ○ Inglés  ○ Francés)
Carpeta destino:    [C:\...\tesis\]   [📁 Seleccionar]

Estado de fases requeridas:
✓ Fase EU  ✓ ONG  ✓ F0  ...  ✓ F11
⚠ Investigaciones OE: N archivos encontrados en corpus_dir
  (0 = se omitirá Anexo K y enriquecimiento de Cap. 2.7 y 4.9)

         [  GENERAR TESIS COMPLETA  ]
```

**Panel B — Progreso** (hilo separado):
```
[10:23:01] ✓ Portada — datos EU + ONG
[10:23:08] ✓ Resumen ejecutivo ES — 352 palabras
[10:23:16] ✓ Cap. 1.3 — Pregunta de investigación [F3→AUTO]
[10:23:20] ⚠ Cap. 1.1 — tesis_institucion [PENDIENTE]
[10:23:26] → Cap. 2.7 — Estado del arte (N investigaciones OE)
[10:23:31] ✓ Cap. 7.2 — Parámetros EU: subv. máx 500.000 EUR, 7,85 BOB/EUR
```

**Panel C — Resultado**:
```
✅ TESIS GENERADA

📊 Estadísticas:
   • Secciones completadas: 52 / 56
   • Secciones [PENDIENTE]: 4
   • Referencias APA: 23
   • Investigaciones OE incorporadas: N

⚠ Campos pendientes:
   • tesis_institucion (Portada, Cap. 1)
   • tesis_director (Portada)

[ ABRIR ]   [ CARPETA ]   [ REGENERAR ]
```

### 5.8  `ui/main_window.py`

Botón "F12 Tesis" activado cuando `caso.fase11_completa == True`.

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 6 — DEPENDENCIAS
## ══════════════════════════════════════════════════════════════════

```toml
"python-docx>=1.1.0",  # probablemente ya instalado
"pypdf>=4.0.0",        # probablemente ya instalado
```

`eu_context`, `costos_bolivia_service` e `investigacion_oe_service`
ya están en el proyecto — solo importar, no instalar.

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 7 — MANEJO DE DATOS VACÍOS Y ERRORES
## ══════════════════════════════════════════════════════════════════

| Situación                                | Comportamiento                                         |
|------------------------------------------|--------------------------------------------------------|
| `datos["campo"]` vacío o ""              | `[PENDIENTE — completar: nombre_campo]`                |
| JSON de una fase mal formado             | try/except → dict/list vacío, registrar, continuar     |
| LLM no disponible                        | Modo offline: plantilla con datos crudos organizados   |
| PDF del corpus ilegible                  | Saltar ese PDF, continuar                              |
| `datos["investigaciones_oe"]` vacío      | Omitir Anexo K, usar solo corpus_bib en Cap. 2.7      |
| `datos["limites_eu"]` todos en cero      | Omitir verificaciones de límite EU, continuar          |
| `datos["pregunta_investigacion"]` vacío  | Generar pregunta con LLM desde datos["og_final"]       |
| `datos["hipotesis"]` vacío               | Generar hipótesis con LLM desde datos["vis"]           |
| `datos["variables_mediadoras"]` vacío    | Omitir subsección 6.4.1 sin error                      |
| `datos["f11_*"]` vacío                   | Generar con LLM en lugar de reutilizar F11             |
| Cancelación usuario                      | Guardar DOCX parcial hasta ese punto                   |
| Archivo ya existe                        | Preguntar: sobreescribir / versión nueva / cancelar    |

**Principio absoluto**: la generación NUNCA se interrumpe por fallo
de una sección.

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 8 — CRITERIOS DE ACEPTACIÓN
## ══════════════════════════════════════════════════════════════════

```
□ El DOCX contiene los 10 capítulos + referencias + 12 anexos (A–L)
□ Cap. 1.3 usa la pregunta de investigación de F3 sin regenerar [F3→AUTO]
□ Cap. 2.7 usa el texto de investigacion_oe_service si existe [OE→AUTO]
□ Cap. 4.9 inyecta secciones 2 y 3 de investigaciones OE si existen [C1]
□ Cap. 7.2 muestra tabla con tipo de cambio real y límites EU [C2+C3]
□ Anexo K existe si hay investigaciones_oe, se omite silenciosamente si no [C1]
□ Hipótesis del Cap. 6.2 provienen de F3 sin regenerar [C4]
□ Variables mediadoras/control aparecen en Cap. 6.4 si existen [C4]
□ El Logframe aparece como tabla formateada en Cap. 4.8 y Anexo D
   (reutilizando _add_table_marco_logico de fase11_docgen_service.py)
□ El Gantt aparece como tabla mes×actividad en Cap. 5.3 y Anexo F
□ Las referencias APA están ordenadas alfabéticamente
□ El modo offline genera un documento útil sin LLM
□ La barra de progreso avanza en tiempo real con mensajes claros
□ Panel A muestra conteo de investigaciones_oe encontradas
□ Panel C lista los campos [PENDIENTE]
□ Los campos tesis_* persisten en SQLite
□ El botón en main_window activo solo cuando fase11_completa=True
□ extraer_datos_completos() llamado UNA sola vez y reutilizado
□ get_tipo_cambio() y extraer_limites_eu() llamados UNA sola vez
```

---

## ══════════════════════════════════════════════════════════════════
## SECCIÓN 9 — ORDEN DE IMPLEMENTACIÓN
## ══════════════════════════════════════════════════════════════════

```
PASO 1   Leer TODOS los archivos de §0 (incluyendo los 4 nuevos de C1–C4)
PASO 2   Agregar campos tesis_* a CasoModel (models.py) + to_dict()
PASO 3   Migración DB: PRAGMA table_info + ALTER TABLE (database.py)
PASO 4   Agregar "fase12" a _COMPLETION_MAP (caso_service.py)
PASO 5   Crear phase_12.py y registrar en PhaseRegistry
PASO 6   Crear thesis_formatter.py (métodos de formato DOCX)
PASO 7   Crear thesis_generator_service.py:
           7a. Importar extraer_datos_completos + _Chunk + _build_rag_corpus
               desde fase11_docgen_service
           7b. Importar get_tipo_cambio desde costos_bolivia_service [C2]
           7c. Importar extraer_limites_eu desde eu_context [C3]
           7d. Implementar _buscar_investigaciones_oe() [C1]
           7e. Implementar _investigaciones_oe_a_chunks() [C1]
           7f. Implementar _extraer_seccion_texto() [C1]
           7g. Implementar _construir_corpus_rag() unificado
           7h. Implementar _build_pdf_chunks() con pypdf
           7i. Implementar _llamar_llm_tesis() con fallback offline
           7j. Extender el dict en generar_tesis() con C1–C4
           7k. Implementar cada _gen_capX() con datos reales del dict
           7l. Orquestador generar_tesis()
PASO 8   Crear fase12_screens.py con 3 paneles CustomTkinter
           (Panel A: mostrar conteo investigaciones_oe encontradas)
PASO 9   Registrar pantalla y botón en main_window.py
PASO 10  Verificar pyproject.toml y agregar deps faltantes
PASO 11  Test de integración: abrir un caso existente y generar tesis
PASO 12  Revisar el DOCX visualmente, ajustar estilos si es necesario
```

---

*Ruta del proyecto:*
*C:\Users\HP\Desktop\PORTAFOLIO DE PROYECTOS\PROYECTO IMPADE CRADOR DE FASE INICIAL\formulador\*
*Archivo: formulador\PROMPT_FASE12_TESIS_v3.md*
