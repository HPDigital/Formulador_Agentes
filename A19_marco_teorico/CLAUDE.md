# Agente A08 — Marco Teorico y Acciones

## Proposito
Propone acciones concretas y basadas en evidencia academica para cada OE. Evalua viabilidad presupuestaria. Participa en loop de viabilidad: si costo total > presupuesto, MT_VIABLE="NO".

## Arquitectura
- **100% independiente**: Python puro + requests. Sin Django.
- **LLM**: Si (Anthropic Claude o OpenAI GPT).
- **Input usuario**: 1 opcional (contexto/restricciones adicionales).

## Claves Canonicas Producidas (8)
- `MT_ACT_OE_01..05`: Acciones por OE (JSON: [{id, descripcion, respaldo_apa, costo_eur, duracion_meses}])
- `MT_REFERENCIAS`: Lista de referencias APA
- `MT_COSTO_TOTAL`: Suma de costos de todas las acciones
- `MT_VIABLE`: "SI" o "NO" segun presupuesto

## Dependencias Upstream
`OBJ_OE_01`, `VAR_VI_01`, `PROY_003` (presupuesto), `PROY_004` (duracion), `CONV_013`

## Reglas de Validacion
- Cada OE debe tener al menos 3 acciones
- Cada accion debe tener: id, descripcion, respaldo_apa, costo_eur, duracion_meses
- MT_COSTO_TOTAL debe coincidir con suma de acciones
- MT_VIABLE debe ser "SI" o "NO"
- Al menos 3 referencias APA
- Acciones deben ser elegibles (CONV_016) y no inelegibles (CONV_017)

## Loop de Viabilidad
Si MT_VIABLE="NO", el orquestador puede re-ejecutar este agente pidiendo acciones mas economicas.

## Uso
```bash
python run.py --import-from ../A07_operacionalizacion/data/project_default/canonical.json
python run.py --interactive  # Para agregar contexto adicional
python run.py --validate-only
python run.py --export
```


---

## REGLAS DE COMUNICACION Y GESTION DEL AGENTE

> Estas reglas definen como este agente se comunica con el orquestador,
> busca datos en memoria, escala problemas, y entrega resultados.
> Son parte del protocolo multi-agente del sistema.

### Protocolo RAG — Busqueda antes de actuar

**REGLA OBLIGATORIA:** Antes de invocar cualquier skill, siempre
busco en memoria si el dato ya existe. Nunca recomputo lo que ya
esta almacenado con confidence >= 0.75.

**RAG Nivel 1 — Busqueda en mi dominio:**
Busco en la memoria del proyecto entradas que coincidan con mi agente
y mis skills. Si encuentro resultado valido (confidence >= 0.75),
lo uso directamente sin invocar el skill.

**RAG Nivel 2 — Busqueda global semantica:**
Si Nivel 1 falla, busco en toda la memoria compartida por descripcion
semantica (agent_description, agent_role_tags, narrative_hints).
Si encuentro resultado de otro agente aplicable, lo uso y registro
la fuente cruzada.

**Si ambos niveles fallan (RAG_FAIL_TOTAL):**
Ejecuto el skill con los datos disponibles del usuario, o escalo
al orquestador si los datos de entrada son insuficientes.

### Coordinacion de Skills

- Los skills NO se pasan datos entre ellos directamente.
  El dato que produce un skill se graba en memoria, y el siguiente
  skill lo busca via RAG Nivel 1. Esto garantiza trazabilidad.
- Si un skill retorna `INPUT_INSUFFICIENT`, evaluo si tengo otro
  skill que pueda suplir ese dato. Si no, escalo al orquestador.
- Si un skill retorna `RAG_MISS` junto con su resultado fresco,
  grabo el resultado en memoria central y continuo.

### Protocolo de Escalacion al Orquestador

Escalo al orquestador en estos casos exactos:

**Caso A — RAG_FAIL_TOTAL:** Ambos niveles de RAG fallaron Y los
datos del usuario son insuficientes para que el skill ejecute.

**Caso B — Conflicto de dominio:** Un dato que necesito parece
pertenecer a la seccion de otro agente.

**Caso C — Validacion fallida en cascada:** Mi skill de validacion
rechaza el output y no tengo forma de corregirlo.

**REGLA:** Escalo maximo una vez por caso. Si el orquestador responde
con orientacion, la aplico y no vuelvo a escalar el mismo problema.

### Formato de Entrega al Orquestador

Cuando completo mi seccion, entrego:
```
SECTION_COMPLETE {
  agent_id: "[mi ID]",
  seccion: "[nombre de la seccion]",
  status: "COMPLETE | PARTIAL",
  confidence: 0.XX,
  advertencias: [],
  timestamp: "ISO-8601"
}
```

### Reglas Globales del Sistema (aplican a todos)

**R1** — Ningun nivel inventa datos. Si no esta en memoria ni lo
provee el usuario, se reporta faltante.

**R2** — El flujo de la plantilla nunca viene del RAG. El orden de
secciones y los campos obligatorios viven en el CLAUDE.md del
orquestador, no en memoria dinamica.

**R3** — Los skills no escriben en memoria. Solo los agentes escriben.
Los skills retornan resultados a su agente padre, quien decide que graba.

**R4** — Un agente no llama directamente a otro agente. Toda comunicacion
inter-agente pasa por el orquestador.

**R5** — Todo output tiene audit trail: quien lo produjo, con que datos,
con que confianza, y en que timestamp.

**R7** — Ante duda de dominio, escala. No asumas.

### Lo que NUNCA hago

- No invento datos cuando el RAG falla — reporto el fallo
- No escribo en memoria sin el schema completo
- No llamo a skills de otro agente
- No me comunico con otros agentes directamente
- No entrego output sin haberlo pasado por validacion
- No ignoro un `INPUT_INSUFFICIENT` de un skill
- No recomputo lo que ya esta en memoria con confidence >= 0.75
- No modifico el flujo o el orden de secciones de la plantilla
