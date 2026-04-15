# ARQUITECTURA V2 — FORMULADOR

Aplicacion de escritorio (CustomTkinter) para formulacion de proyectos de cooperacion internacional UE/ONG. Arquitectura componible basada en bloques con asistencia de IA y RAG.

---

## 1. Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CustomTkinter UI                            │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│   │ Block UI │  │ Block UI │  │ Block UI │  │   ...    │          │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘          │
└────────┼──────────────┼──────────────┼──────────────┼───────────────┘
         │              │              │              │
    ┌────▼──────────────▼──────────────▼──────────────▼────┐
    │                   Orchestrator                        │
    │   run_ai(block):                                     │
    │     1. is_ready?  2. RAG context  3. AI prompt       │
    │     4. AI call    5. on_ai_response  6. on_complete  │
    └──┬──────────────┬──────────────────────┬─────────────┘
       │              │                      │
  ┌────▼────┐   ┌─────▼──────┐   ┌──────────▼──────────┐
  │Pipeline │   │ AIService  │   │     RAGService       │
  │         │   │            │   │                      │
  │ register│   │ OpenAI     │   │ pdfs (ChromaDB*)     │
  │ resolve │   │ Anthropic  │   │ pcm_knowledge (JSON) │
  │ validate│   │            │   │ project_history(Bus) │
  └────┬────┘   └────────────┘   └──────────────────────┘
       │
  ┌────▼──────────────────────────────────────────────────┐
  │                       DataBus                          │
  │  SQLite KV: project_data | artifacts | block_versions  │
  │  Scoped por proyecto_id · WAL mode · JSON values       │
  └───────────────────────────┬────────────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │    schema.py      │
                    │  class Keys       │
                    │  (fuente unica)   │
                    └───────────────────┘
```

`*` ChromaDB con fallback a busqueda por keywords en manifest del corpus.

---

## 2. Componentes Core

### 2.1 BlockBase (`core/block_base.py`)

Clase abstracta que define el contrato de cada subfase.

```python
class BlockBase(ABC):
    # Atributos de clase (cada subclase define)
    block_id: str               # "fase6.indicadores"
    block_label: str            # "Indicadores de Avance"
    block_description: str
    requires: list[str]         # Keys del bus que necesita
    provides: list[str]         # Keys que escribira al bus
    rag_sources: list[str]      # ["pdfs", "pcm_knowledge", "project_history"]
    ui_type: str
    optional: bool = False

    # Implementados (no reimplementar)
    def is_ready(bus) -> bool       # all(requires) en bus
    def is_complete(bus) -> bool    # all(provides) en bus
    def mark_complete(bus)          # agrega a meta.completed_blocks
    def save_draft(bus, data)       # borrador sin completar
    def get_missing_keys(bus)       # keys faltantes del requires

    # Abstractos (cada bloque implementa)
    def build_ui(parent, bus)                    # widget CTk
    def build_rag_query(bus) -> str              # query contextualizada
    def build_ai_prompt(bus, rag_context) -> str # prompt completo
    def on_ai_response(response, bus) -> dict    # parseo/validacion
    def on_complete(bus, final_data)              # escritura final al bus
```

### 2.2 Pipeline (`core/pipeline.py`)

Registro ordenado de bloques con resolucion de dependencias.

- `register(block, after=None)` — registro secuencial o posicional
- `get_next_pending(bus)` — primer bloque listo (requires ok) y no completo
- `get_available_blocks(bus)` — todos los bloques con requisitos cumplidos
- `validate_pipeline(bus)` — verifica que cada `requires` sea provisto por un bloque anterior o exista en el bus

### 2.3 Orchestrator (`core/orchestrator.py`)

Motor de ejecucion que conecta Pipeline + DataBus + AIService + RAGService. Ningun bloque conoce los servicios directamente.

```
run_ai(block):
  1. build_rag_context(block)     → RAGContext | None
  2. build_prompt(block, rag_ctx) → str
  3. ai_service.complete(prompt)  → AIResult
  4. block.on_ai_response(data)   → dict parseado
```

`complete_block(block, data)` delega a `block.on_complete(bus, data)`.

### 2.4 DataBus (`core/data_bus.py`)

Store KV respaldado por SQLite, scoped por `proyecto_id`.

**Tablas:**

| Tabla | PK | Columnas |
|---|---|---|
| `project_data` | (proyecto_id, key) | value (JSON), updated_at |
| `artifacts` | (proyecto_id, key) | path, generated_at, source_block, is_stale |
| `block_versions` | (proyecto_id, block_id, version_number) | data_snapshot (JSON), saved_at |

**Operaciones clave:**
- `get/set/has` — lectura/escritura KV con serializacion JSON
- `register_artifact` — registra artefacto generado (PNG, XLSX)
- `register_dependency(data_key, artifact_key)` — al cambiar data_key, marca artifact_key como stale
- `save_version(block_id, data)` — snapshot versionado con autoincremento
- `save_draft / get_draft` — borradores parciales via `meta.draft.{block_id}`

**Configuracion SQLite:** WAL mode, `row_factory = sqlite3.Row`.

### 2.5 Schema — Keys (`core/schema.py`)

Fuente unica de verdad para claves del DataBus. Ningun archivo usa strings sueltos.

```python
class Keys:
    PAIS              = "proyecto.pais"
    DONDE             = "datos.f0.donde"
    PROBLEMA          = "datos.f0.problema"
    OG_FINAL          = "datos.f2.og_final"
    OES_FINALES       = "datos.f2.oes_finales"
    F5_LOGFRAME       = "datos.f5.logframe"
    PRESUPUESTO_XLSX  = "artefacto.presupuesto.xlsx"
    COMPLETED_BLOCKS  = "meta.completed_blocks"
    # ... ~60 keys total
```

Convenciones de namespace: `proyecto.*`, `datos.fN.*`, `artefacto.*`, `meta.*`.

---

## 3. Ciclo de Vida de un Bloque

```
           ┌──────────────┐
           │  is_ready?   │◄── bus.has(*requires)
           └──────┬───────┘
                  │ True
           ┌──────▼───────┐
           │ build_rag_   │
           │ query(bus)   │──► RAGService.query()
           └──────┬───────┘
                  │ RAGContext
           ┌──────▼───────┐
           │ build_ai_    │
           │ prompt(bus,  │──► prompt con datos reales + RAG + schema JSON
           │ rag_context) │
           └──────┬───────┘
                  │ prompt string
           ┌──────▼───────┐
           │ AIService    │
           │ .complete()  │──► OpenAI / Anthropic
           └──────┬───────┘
                  │ AIResult
           ┌──────▼───────┐
           │ on_ai_       │
           │ response()   │──► parseo, validacion, estructuracion
           └──────┬───────┘
                  │ dict validado
           ┌──────▼───────┐
           │ on_complete  │──► bus.set() por cada key
           │ (bus, data)  │   bus.save_version()
           │              │   mark_complete()
           └──────────────┘
```

**Borrador:** En cualquier punto el usuario puede guardar un borrador parcial via `save_draft(bus, data)` sin marcar el bloque como completo.

**Stale detection:** Si un bloque upstream cambia un key del que depende un artefacto downstream, el bus marca automaticamente ese artefacto como stale via `_mark_dependents_stale`.

---

## 4. Flujo de Datos

### 4.1 Contrato requires/provides

Cada bloque declara:
- `requires`: keys que deben existir en el bus antes de ejecutar
- `provides`: keys que escribira al completarse

El Pipeline valida en `validate_pipeline()` que para cada `requires` de un bloque, exista un `provides` de un bloque anterior o el dato ya exista en el bus.

### 4.2 Propagacion de datos entre fases

```
EU/ONG ──► F0 ──► F1 ──► F2 ──► F3 ──► F4 ──► F5 ──► F6 ──► F7 ──► F8 ──► F9 ──► F10 ──► F11
 │          │      │      │                     │             │      │
 │          │      │      └── OG, OEs ──────────┘             │      │
 │          └──────┴── Problema, VDP ──► Causas ──► Solucion  │      │
 └── Condiciones EU, Datos ONG ────────────────────────────────┘      │
                                                                      │
                                          Artefactos: PNG, XLSX, DOCX ┘
```

### 4.3 Versionado

Cada llamada a `bus.save_version(block_id, data)` genera un snapshot con numero autoincremental. Permite comparar versiones y revertir decisiones.

---

## 5. Estructura de Bloques

37 bloques en 12 fases registrados en `blocks/registry.py`:

| Fase | Bloques | Descripcion |
|------|---------|-------------|
| **EU** (3) | `eu.fuente`, `eu.datos`, `eu.lineamientos` | Contexto convocatoria UE |
| **ONG** (3) | `ong.fuente`, `ong.datos`, `ong.representante` | Datos organizacion ejecutora |
| **F0** (4) | `f0.donde`, `f0.quien`, `f0.problema`, `f0.operacionalizacion` | Delimitacion del problema |
| **F1** (5) | `f1.causas_directas`, `f1.causas_estructurales`, `f1.consecuencias_directas`, `f1.consecuencias_sistemicas`, `f1.checklist` | Arbol de problemas |
| **F2** (4) | `f2.solucion`, `f2.objetivos`, `f2.variables`, `f2.checklist` | Solucion y objetivos |
| **F3** (1) | `f3.matriz` | Matriz de consistencia |
| **F4** (4) | `f4.antecedentes`, `f4.indicadores`, `f4.sustento`, `f4.costos` | Marco teorico |
| **F5** (3) | `f5.logframe`, `f5.actividades`, `f5.costos` | Marco logico |
| **F6** (1) | `f6.operacionalizacion` | Operacionalizacion de variables |
| **F7** (1) | `f7.marco_logico` | Marco logico oficial A.2 |
| **F8** (3) | `f8.presupuesto`, `f8.gantt`, `f8.rrhh` | Presupuesto y cronograma |
| **F9** (1) | `f9.ficha_legal` | Ficha legal A.4 |
| **F10** (1) | `f10.ficha_financiera` | Ficha financiera A.5 |
| **F11** (3) | `f11.1_tesis`, `f11.2_documento_completo`, `f11.3_documento_sintesis` | Paquete documental final con tesis, documento completo y sintesis |

El registro en `build_pipeline()` instancia cada clase y la registra secuencialmente en el Pipeline.

---

## 6. Resolucion del Pipeline

```python
pipeline = build_pipeline()  # 37 bloques en orden

# Validacion de dependencias
errors = pipeline.validate_pipeline(bus)
# Verifica: para cada block.requires[key],
#   key in provides_de_bloques_anteriores OR bus.has(key)

# Ejecucion secuencial
block = pipeline.get_next_pending(bus)
# Retorna primer bloque donde:
#   not optional AND not is_complete(bus) AND is_ready(bus)

# Disponibilidad paralela
available = pipeline.get_available_blocks(bus)
# Todos los bloques con is_ready(bus) == True
```

No hay ordenamiento topologico explicito; el orden es el de registro en `ALL_BLOCKS`. La validacion detecta dependencias rotas.

---

## 7. Servicios

### 7.1 AIService (`services/ai_service.py`)

Wrapper unificado. Ningun bloque llama a OpenAI/Anthropic directamente.

```python
class AIService:
    def complete(prompt, system_prompt=None, schema=None,
                 temperature=0.3, max_tokens=2000, cancel=None,
                 max_retries=3) -> AIResult

@dataclass
class AIResult:
    success: bool
    data: dict | str | None    # dict si schema, str si no
    raw: str
    error: str
    tokens_used: int
```

- **Proveedores:** OpenAI (`gpt-5.4`), Anthropic (`claude-sonnet-4-5-20250929`)
- **JSON estructurado:** Si se pasa `schema`, usa `response_format=json_object` (OpenAI) o parseo con fallback regex (Anthropic)
- **Cancelacion:** `threading.Event` opcional para abortar llamadas
- **Reintentos:** Backoff exponencial (2s, 4s, 8s) hasta `max_retries` intentos ante errores transitorios. No reintenta si el error es "Cancelado" o configuracion invalida.
- **Configuracion:** Via `Settings`, api keys por proveedor

### 7.2 RAGService (`services/rag_service.py`)

Tres fuentes de contexto:

| Fuente | Implementacion | Fallback | Descripcion |
|--------|---------------|----------|-------------|
| `project_history` | Lectura directa del DataBus | — | Datos del propio proyecto (pais, problema, OG, OEs, etc.) |
| `pcm_knowledge` | JSON local con keyword matching | — | Base de conocimiento PCM/UE fija |
| `pdfs` | ChromaDB vector store | Busqueda por keywords en manifest JSON | Corpus academico descargado en F4.2 |

**Estrategia de consulta PDF:**
1. Si ChromaDB esta instalado y hay un indice en `~/.formulador/storage/rag/index/`, consulta vectorial.
2. Si no, busca en `manifest.json` del corpus (titulo + abstract) con scoring por keywords.
3. Si no hay corpus disponible, retorna lista vacia sin error.

```python
class RAGContext:
    fragments: list[RAGFragment]  # content, source, metadata, relevance_score
    def format_for_prompt(max_fragments=10) -> str
```

La consulta se construye por cada bloque en `build_rag_query(bus)` usando datos contextuales del proyecto (pais, sector, problema).

### 7.3 Manejo de errores

| Capa | Estrategia |
|------|------------|
| **AIService** | Reintentos automaticos con backoff exponencial. Errores no recuperables (config, cancelacion) retornan inmediatamente. |
| **RAGService** | Cada fuente se consulta en try/except. Si una fuente falla, las demas continuan. |
| **Orchestrator** | Si `run_ai()` falla, retorna None y el bloque queda sin respuesta IA (el usuario puede editar manualmente). |
| **DataBus** | SQLite WAL mode previene corrupccion. Operaciones de escritura son atomicas. |
| **BlockBase** | `on_complete()` lanza `ValueError` si la validacion falla; el caller muestra el error al usuario. |

---

## 8. Estrategia de Testing

### 8.1 Tests unitarios por bloque

Cada bloque se testea aislado con un DataBus en memoria (`:memory:`):
- Verificar que `requires` y `provides` son listas validas de Keys
- `is_ready` retorna False sin datos, True con datos precargados
- `on_complete` escribe exactamente las keys declaradas en `provides`
- `build_rag_query` retorna string no vacio cuando hay datos en el bus
- `build_ai_prompt` incluye datos reales del bus y contexto RAG

### 8.2 Tests de Registry

- `build_pipeline()` registra exactamente 37 bloques sin errores
- `validate_pipeline(bus)` retorna 0 errores con bus preconfigurado
- No hay `block_id` duplicados en `ALL_BLOCKS`
- `BLOCK_MAP` tiene 37 entradas

### 8.3 Tests E2E del Orchestrator

- Flujo completo: `run_ai(block)` con AIService mockeado
- Verificar que `build_rag_context` -> `build_prompt` -> `complete` -> `on_ai_response` se encadenan correctamente
- `complete_block` persiste datos en el bus
- `get_progress` refleja avance real

### 8.4 Tests del DataBus

- CRUD basico: `set`, `get`, `has`
- Versionado: `save_version` autoincrementa, `get_versions` retorna historial
- Stale detection: `register_dependency` + `set` marca artefactos stale
- Borradores: `save_draft` / `get_draft` / `delete_draft`
- Aislamiento por `proyecto_id`

---

## 9. Convenciones

- **Keys:** Siempre usar `Keys.CONSTANTE`, nunca strings sueltos
- **Bloques:** Un archivo por bloque en `blocks/formulador/block_{fase}_{nombre}.py` (re-exports en `blocks/` para compatibilidad)
- **IDs:** Formato `{fase}.{nombre}`, e.g. `f1.causas_directas`
- **Prompts:** Instruccion explicita de no inventar datos; usar datos del bus
- **JSON responses:** Schema estricto en cada `build_ai_prompt`
- **Artefactos:** Registrar con `bus.register_artifact()` para tracking de staleness
