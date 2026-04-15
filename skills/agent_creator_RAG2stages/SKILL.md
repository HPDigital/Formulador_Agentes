---
name: agent-creator-rag2stages
description: >
  Crea agentes Python portables e independientes para el sistema multi-agente
  con RAG de 2 capas. Usa este skill cuando necesites crear un nuevo agente,
  disenar su estructura de archivos, definir como busca inputs semanticamente
  y como escribe outputs para ser encontrado por otros agentes. Activa cuando
  se pida "crear agente", "nuevo agente", "agente para X", o cuando se necesite
  un modulo autonomo que procese datos del proyecto via LLM.
---

# Agent Creator RAG 2 Stages

Crea agentes Python portables que operan de forma independiente dentro
del sistema multi-agente. Cada agente es un paquete autonomo que:
- Busca sus inputs en la memoria compartida via RAG de 2 capas
- Escribe sus outputs con metadatos semanticos para ser encontrado
- Se comunica con el orquestador via protocolos estandar
- Es portable: funciona en cualquier proyecto sin modificaciones

---

## Estructura Obligatoria de un Agente

```
AXX_nombre_agente/
  agent.py              — Logica principal + coordinacion de skills
  ai_service.py         — Cliente LLM (Anthropic/OpenAI) — COPIA ESTANDAR
  canonical_keys.py     — Define claves que produce + METADATA semantico
  data_store.py         — Persistencia JSON + RAG 2 capas — COPIA ESTANDAR
  run.py                — CLI (--project-id, --import-from, --input-json, etc.)
  requirements.txt      — Solo: requests, python-dotenv, [extras si necesita]
  .env.example          — Template de configuracion
  CLAUDE.md             — Contrato del agente + reglas de comunicacion
  __init__.py           — Exporta clase del agente y K
  skills/               — Skills .md inyectados al system prompt
    REGLAS_SKILL.md     — Reglas de comunicacion de skills — COPIA ESTANDAR
    [skill1].md
    [skill2].md
```

**Archivos copiados sin cambios entre agentes:**
- `ai_service.py` — Cliente LLM unificado
- `data_store.py` — Persistencia + RAG 2 capas + busqueda cross-agente
- `REGLAS_SKILL.md` — Protocolo de comunicacion de skills

---

## Proceso de Creacion

### Fase 1 — Definicion del Agente

Responder:
1. Que produce este agente? (output principal)
2. Que datos necesita? (describir semanticamente, NUNCA por codigo)
3. Usa LLM? (Si/No — A10_presupuesto es deterministico)
4. De que agentes upstream depende? (describir por significado)
5. Que agentes downstream lo consumiran? (describir por significado)

### Fase 2 — Disenar canonical_keys.py

```python
class K:
    # Claves que PRODUCE este agente
    CLAVE_01 = 'PREFIJO_001'
    CLAVE_02 = 'PREFIJO_002'

    ALL_KEYS = [CLAVE_01, CLAVE_02]

    # REQUIRES siempre vacio — busqueda semantica, no hardcoded
    REQUIRES = []

    # Busqueda semantica de inputs
    REQUIRES_SEMANTIC = [
        {
            'necesita': 'Descripcion en lenguaje natural del dato',
            'descripcion': 'Para que lo necesito y como lo usare',
            'tipo': 'texto_largo',
            'obligatorio': True,  # o False
            'codigo_preferido': ['CLAVE_XXX'],  # hint opcional, no obligatorio
        },
    ]

    # METADATA semantico para que otros agentes encuentren mis datos
    METADATA = {
        'PREFIJO_001': {
            'descripcion': 'Oracion completa describiendo este dato en lenguaje natural',
            'tipo': 'dato_directo|texto_corto|texto_largo|lista_textos|tabla_json|numero|porcentaje|moneda',
            'inmutable': True,
            'alias': ['sinonimo1', 'sinonimo2', 'english term', 'termino alternativo'],
        },
    }
```

**Reglas criticas de METADATA:**
- `descripcion`: Oracion completa. Alguien que no conoce el agente debe
  entender QUE es este dato leyendo solo la descripcion.
- `alias`: 4-8 sinonimos en espanol e ingles. Esto es lo que permite que
  busquedas como "project budget" encuentren PRES_001 cuya descripcion
  dice "presupuesto del proyecto".
- `REQUIRES = []` SIEMPRE. Nunca hardcodear dependencias.

### Fase 3 — Disenar agent.py

Estructura obligatoria de la clase del agente:

```python
class AgentNombre:
    AGENT_ID = 'AXX'
    AGENT_NAME = 'Nombre Descriptivo'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES  # siempre []
    USES_LLM = True  # o False

    # RAG Discovery — para que otros agentes me encuentren
    AGENT_DESCRIPTION = "Texto de 3-5 oraciones optimizado para RAG.
        Responde: que construye, que datos contiene, para que sirven,
        cuando deberia alguien buscar este agente."
    AGENT_ROLE_TAGS = ["tag1", "tag2", "tag3"]  # 5-8 keywords semanticos
    NARRATIVE_PLACEHOLDER = "{{NOMBRE_DESCRIPTIVO}}"
    MEMORY_FILENAME = "nombre_descriptivo"  # sin .json

    def __init__(self, store):
        self.store = store
        self.ai = get_ai_service()

    def _resolve_inputs(self, project_id):
        """Busca inputs via REQUIRES_SEMANTIC (RAG 2 capas)."""
        return self.store.resolve_semantic(project_id, K.REQUIRES_SEMANTIC)

    def is_ready(self, project_id):
        """Verifica inputs via busqueda semantica, NO por codigo."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def execute(self, project_id, user_inputs=None, auto_save=False):
        """Ejecuta la logica del agente."""
        # 1. Resolver inputs via RAG semantico
        # 2. Ejecutar logica (LLM o deterministico)
        # 3. Validar output
        # 4. auto_save si se pide
        pass

    def save_results(self, project_id, result):
        """Guarda en formato v2 enriquecido con METADATA."""
        return self.store.save_enriched_batch(
            project_id, result['canonical_data'],
            K.METADATA, self.AGENT_ID, allowed_keys=K.ALL_KEYS)

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG de 2 niveles.

        CAPA 1 (Agent Discovery):
          agent_name, agent_description, agent_role_tags
        CAPA 2 (Data Retrieval):
          data (con tag + narrative_hint por elemento),
          for_narrative_agent (placeholder + content pre-digerido)
        """
        pass  # Ver template completo abajo
```

### Fase 4 — Disenar Escritura RAG de 2 Capas

Cada agente al terminar escribe su memoria para que otros lo encuentren:

```python
def build_memory_entry(self, project_id, result):
    canonical = result.get('canonical_data', {})

    # CAPA 2: data con tags y narrative_hints
    data_section = {}
    for key, value in canonical.items():
        meta = K.METADATA.get(key, {})
        data_section[key] = {
            'tag': meta.get('tipo', 'dato_directo'),
            'descripcion': meta.get('descripcion', key),
            'narrative_hint': f"Usar en formulacion. {meta.get('descripcion', '')}",
            'valor': value,
        }

    # CAPA 2: narrative summary pre-digerido
    summary_parts = []
    for key in list(canonical.keys())[:8]:
        meta = K.METADATA.get(key, {})
        val = canonical[key]
        if val is not None and val != '':
            desc = meta.get('descripcion', key)
            summary_parts.append(f"{desc}: {val}" if not isinstance(val, (list,dict))
                                 else f"{desc}: (datos estructurados)")
    narrative = '. '.join(summary_parts[:6]) + '.'

    return {
        'agent_name': self.AGENT_NAME,
        'agent_description': self.AGENT_DESCRIPTION,
        'agent_role_tags': self.AGENT_ROLE_TAGS,
        'data': data_section,
        'for_narrative_agent': {
            'placeholder': self.NARRATIVE_PLACEHOLDER,
            'content': narrative,
        },
        'trazabilidad': {
            'timestamp': datetime.now().isoformat(),
            'status': 'completed' if result.get('success') else 'error',
            'confianza': 'alta' if result.get('success') else 'media',
            'limitaciones': '; '.join(result.get('warnings', [])) or 'Ninguna',
            'fuentes': [{'descripcion': f"Datos de {self.AGENT_NAME}"}],
        },
    }
```

### Fase 5 — run.py y Memoria

```python
# En run.py, despues de guardar resultados:
if result['success']:
    agent.save_results(args.project_id, result)
    # Escribir memoria RAG 2 niveles
    memory = agent.build_memory_entry(args.project_id, result)
    store.write_agent_memory(args.project_id, memory, agent.MEMORY_FILENAME)
```

### Fase 6 — CLAUDE.md

Estructura obligatoria:
1. Descripcion del agente
2. Uso (CLI commands)
3. Claves canonicas (tabla)
4. Dependencias upstream (descripcion semantica, NO codigos)
5. REGLAS DE COMUNICACION Y GESTION (seccion estandar)
   - Protocolo RAG
   - Coordinacion de Skills
   - Protocolo de Escalacion
   - Formato SECTION_COMPLETE
   - Reglas Globales R1-R7
   - Lo que NUNCA hago

---

## Checklist de Portabilidad

Antes de entregar el agente, verificar:

- [ ] `REQUIRES = []` (nunca hardcoded)
- [ ] `REQUIRES_SEMANTIC` tiene queries descriptivos
- [ ] `METADATA` tiene `descripcion` + `alias` para cada clave
- [ ] `AGENT_DESCRIPTION` optimizado para RAG discovery
- [ ] `AGENT_ROLE_TAGS` con 5-8 keywords
- [ ] `build_memory_entry()` genera las 2 capas
- [ ] `run.py` llama `write_agent_memory()` despues de guardar
- [ ] `is_ready()` usa `_resolve_inputs()` (semantico)
- [ ] `requirements.txt` completo
- [ ] `.env.example` con template
- [ ] `CLAUDE.md` con reglas de comunicacion
- [ ] `skills/REGLAS_SKILL.md` presente
- [ ] Sin imports de modulos de otros agentes
- [ ] Sin rutas absolutas hardcoded
- [ ] `py -c "import ast; ast.parse(open('agent.py').read())"` OK

---

## Relacion Vertical: Agente en el Sistema

```
META-ORQUESTADOR
  │  Enruta al orquestador especializado
  ▼
ORQUESTADOR ESPECIALIZADO
  │  Define flujo de agentes
  │  Asigna tareas con descripcion semantica
  │  Verifica SECTION_COMPLETE de cada agente
  ▼
AGENTE (yo)
  │  Busco inputs via RAG 2 capas
  │  Coordino mis skills en orden
  │  Grabo en memoria lo que mis skills producen
  │  Escribo memoria RAG para que otros me encuentren
  │  Entrego SECTION_COMPLETE al orquestador
  ▼
MIS SKILLS
  │  Buscan en memoria RAG Nivel 1
  │  Ejecutan tarea acotada
  │  Retornan status + confidence
  ▲
  Solo se comunican conmigo
```
