# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Descripcion

Agentes Python independientes para formulacion de proyectos de cooperacion internacional.
Sistema modular basado en marco logico y gestion por resultados, adaptable a distintos financiadores.
Cada agente es un paquete autonomo que produce datos canonicos en formato JSON enriquecido.

## Comandos

### Ejecutar un agente

```bash
cd A02_datos_proyecto
pip install -r requirements.txt
python run.py --project-id mi_proyecto --interactive
python run.py --project-id mi_proyecto --input-json inputs.json
python run.py --project-id mi_proyecto --validate-only
python run.py --project-id mi_proyecto --export
```

### Importar datos upstream

```bash
python run.py --project-id mi_proyecto --import-from ../A02_datos_proyecto/data/project_mi_proyecto/canonical.json
```

### Configurar entorno (cada agente tiene su .env)

```bash
cp .env.example .env
# Editar: LLM_PROVIDER=anthropic, ANTHROPIC_API_KEY=sk-ant-..., ANTHROPIC_MODEL=claude-sonnet-4-20250514
# Alternativa OpenAI: LLM_PROVIDER=openai, OPENAI_API_KEY=sk-..., OPENAI_MODEL=gpt-5.4
```

### Tests

```bash
python test_v2_migration.py  # Verifica METADATA, REQUIRES_SEMANTIC, data_store v2
```

No hay linter ni build system centralizado.

## Arquitectura

### Estructura de cada agente

Todos siguen el mismo patron de 6 archivos:
- `agent.py` — Logica principal, interaccion con LLM, validacion, retry (MAX_RETRIES=2)
- `ai_service.py` — Cliente LLM unificado (Anthropic o OpenAI)
- `canonical_keys.py` — Define `ALL_KEYS`, `REQUIRES`, `OPTIONAL`, `REQUIRES_SEMANTIC`, `METADATA`
- `data_store.py` — Persistencia JSON enriquecido en `data/{project_id}/canonical.json`
- `run.py` — CLI con argparse (modos: interactive, input-json, export, validate-only, import-from)
- `requirements.txt` — Solo requests y python-dotenv

### Cadena de dependencias

```
A02 (Datos Proyecto) + A03 (Datos ONG)
  → A04 (Delimitacion)
    → A05 (Arbol Problemas)
      → A06 (Arbol Objetivos)
        → A07 (Estrategia Seleccionada)
          → A08 (Objetivos, Resultados, Acciones)
            → A09 (Matriz Actores)
            → A18 (Operacionalizacion) ← tambien necesita A06
            → A19 (Marco Teorico) ← necesita A18
            → A17 (Justificaciones) ← necesita A19
            → A11 (Presupuesto) — deterministico, sin LLM
            → A12 (Riesgos)
              → A20 (Redactor) ← lee TODOS los datos canonicos (READS_ALL=True)
```

### Resolucion de dependencias: RAG 2 capas

Los agentes no usan REQUIRES rigido para todas las dependencias. El mecanismo principal es `REQUIRES_SEMANTIC`:
- **Capa 1 (Agent Discovery)**: Busca agente por `agent_description` + `agent_role_tags`
- **Capa 2 (Data Retrieval)**: Extrae datos por `tags` + `narrative_hints`
- Cada entrada en REQUIRES_SEMANTIC tiene: `necesita`, `descripcion`, `tipo`, `obligatorio`, `codigo_preferido`
- Protocolo completo documentado en `protocolo_agentes_RAG_dos_niveles.md`

### shared/ — Utilidades post-procesamiento (importacion opcional)

Todos los agentes importan estas utilidades con try/except fallback para mantener portabilidad:
- `rag_enhancer.py` — `fallback_from_ora()` (construye MT_ACT_OE_01-05 desde ORA cuando A19 no ejecutado), `structured_data_for_tables()`, `recommended_threshold()`
- `sanitizer.py` — `sanitize()` limpieza post-LLM (conversion numerica, deteccion inversion min/max, 13 pares DEFAULT_MIN_MAX_PAIRS)
- `semantic_validator.py` — `validate_coherence()` contra anclas problematicas, deteccion de "campos gravitacionales" (CONV_013), `build_retry_feedback()` cuando coherencia < 0.4
- `__init__.py` — `configure_encoding()` para fix UTF-8 en Windows, `safe_print()`

### Format JSON enriquecido (data_store v2)

Cada clave canonica se almacena con metadata:

```json
{
  "KEY_001": {
    "valor": "contenido",
    "meta": {"inmutable": true, "timestamp": "ISO-8601", "source": "llm|user|computed"}
  }
}
```

Metodos clave: `set_enriched()`, `get_valor()`, `get_entry()`, `save_enriched_batch()`, `search_by_text()`, `resolve_semantic()`

### Prefijos de claves canonicas por dominio
PROY_, CONV_ (A02) | ONG_ (A03) | DEL_ (A04) | PROB_ (A05) | OBJ_ (A06) | EST_ (A07) | ORA_ (A08) | ACT_ (A09) | VAR_ (A18) | MT_ (A19) | JUST_ (A17) | PRES_ (A11)

### LLM
- Soporta Anthropic (claude-sonnet-4-20250514) y OpenAI (gpt-5.4) via ai_service.py
- Prompts del sistema construidos desde archivos de skills/ (metodologia inyectada como contexto)
- Retry con feedback semantico cuando coherencia < 0.4

### Skills (directorio skills/)
- `v4oai_skills/` — 85+ archivos markdown con metodologia inyectada como contexto en prompts
- `v4oai_prompts/` — Generadores de prompts en Python por fase
- `v4oai_docs/` — Validadores y documentacion de arquitectura
- `v4oai_agents/` — Descriptores de agentes por fase
- `v3_*` — Versiones legacy (no usar para desarrollo nuevo)
- `SKILL_MAP.md` — Mapa de skills a agentes

### Agente_Orquestador/

Coordinador raiz (capa estrategica). Enruta a orquestadores especializados por programa (USAID, Erasmus+, BID, PNUD, Horizonte Europa). Protocolo de escalacion para RAG_FAIL_TOTAL, conflictos de dominio. Definido solo en su CLAUDE.md, sin codigo Python.

### Datos de prueba
- `data_combined/canonical_vilavila.json` — Dataset completo del proyecto Vila Vila (Cochabamba, Bolivia) con 100+ claves
- `test_run_v2/` — Archivos .docx, .xlsx y JSON generados de prueba
- `test_run_v2/input_a02.json`, `input_a03.json`, `input_a04.json` — Inputs de usuario de ejemplo

## Reglas Canonicas (C1-C25)

Reglas criticas que impactan la generacion de contenido:

- **C1**: Problemas describen situaciones negativas EXISTENTES, nunca ausencia de solucion
- **C2**: 18 palabras prohibidas en problemas (implementar, construir, falta de, ausencia de...)
- **C3**: Cada nodo del arbol maximo 15 palabras
- **C4**: Objetivo General usa formula de impacto del financiador o estructura PCM por defecto
- **C5**: OEs no usan verbos de actividad
- **C6**: Cada OE maximo 25 palabras
- **C7/C8**: Arbol de problemas exactamente 5+5+5+5 (5 causas directas, 5 estructurales, 5 consecuencias directas, 5 indirectas)
- **C13**: A08 produce marco logico completo con IOV, FdV y supuestos
- **C15**: Cofinanciacion EU + cofinanciacion local = 100%
- **C17**: 6 justificaciones obligatorias (tecnica, social, economica, ambiental, genero, ODS)
- **C19**: Claves canonicas son inmutables una vez escritas
- **C20**: Cada agente valida REQUIRES antes de ejecutar
- **C21**: JSON como formato unico de intercambio
- **C25**: Total 197+ claves canonicas en el sistema

## Agentes

| ID  | Nombre                        | LLM | Claves | Descripcion                                    |
|-----|-------------------------------|-----|--------|------------------------------------------------|
| A01 | Buscador de Convocatorias     | Si  | 0      | Busqueda y analisis de convocatorias           |
| A02 | Datos del Proyecto            | Si  | 35     | Datos basicos + convocatoria EU                |
| A03 | Datos de la ONG               | Si  | 31     | Datos institucionales de la ONG                |
| A04 | Delimitacion                  | Si  | 15     | Geografia, poblacion, problema central         |
| A05 | Arbol de Problemas            | Si  | 22     | Causas y consecuencias (5+5+5+5)               |
| A06 | Arbol de Objetivos            | Si  | 32     | Medios, fines, OG, OEs                         |
| A07 | Estrategia Seleccionada       | Si  | 31     | Clusters, alternativas, scope, logica          |
| A08 | Objetivos Resultados Acciones | Si  | 63     | OG, OE, R1-R5, IOV, FdV, actividades, crono   |
| A09 | Matriz de Actores             | Si  | 7      | Stakeholders poder-interes                     |
| A11 | Presupuesto                   | No  | 15     | Motor financiero deterministico (sin LLM)      |
| A12 | Riesgos                       | Si  | —      | Analisis de riesgos del proyecto               |
| A17 | Justificaciones               | Si  | 6      | Tecnica, social, economica, ambiental, genero, ODS |
| A18 | Operacionalizacion            | Si  | 11     | Variables dependientes e independientes por OE  |
| A19 | Marco Teorico                 | Si  | 8      | Acciones y antecedentes por OE                 |
| A20 | Redactor                      | Si  | 0      | Documento final .docx desde plantilla (READS_ALL) |

A16_Intro_y_Antecedentes existe como directorio placeholder sin implementacion.
