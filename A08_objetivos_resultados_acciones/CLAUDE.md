# Agente A05c: Objetivos, Resultados y Actividades

## Descripcion
Formula la logica de intervencion completa del proyecto a partir de la
estrategia seleccionada (A05b): OG/OE con IOV y FdV, Resultados con
indicadores/metas/hitos, Actividades detalladas con RRHH/recursos/cronograma/presupuesto,
y verificacion de coherencia logica IF-THEN-AND.

No requiere input del usuario; todo se deriva de A05b + A05 + contexto.

## Uso

```bash
# Importar datos de A05b y ejecutar
python run.py --import-from ../A05b_estrategia_seleccionada/data/project_X/canonical.json --project-id mi_proyecto
python run.py --project-id mi_proyecto --interactive

# Validar / exportar
python run.py --project-id mi_proyecto --validate-only
python run.py --project-id mi_proyecto --export
```

## Archivos

| Archivo | Descripcion |
|---------|-------------|
| agent.py | Logica principal con retry (max 2), max_tokens=8000 |
| validate.py | Blocking errors (B1-B8) vs warnings (W1-W7) |
| canonical_keys.py | Keys organizadas en OG, OE, R1-R5, actividades, operativo |
| skills/skill_objetivos_resultados_actividades.md | Skill academico completo PCM/EML |

## Claves Canonicas

### OG (3 keys): ORA_OG, ORA_OG_IOV, ORA_OG_FDV
### OE (5 keys): ORA_OE, ORA_OE_IOV, ORA_OE_FDV, ORA_OE_LINEA_BASE, ORA_OE_META
### Resultados R1-R5 (30 keys): Cada uno con IOV, FdV, linea base, meta, hitos
### Actividades (16 keys): A1.1-A1.4, A2.1-A2.4, A3.1-A3.4, A4.1-A4.2, A5.1-A5.2
### Operativo (9 keys): RRHH estructura/consultores, cronograma, presupuesto por R y total, supuestos OE/R, condiciones previas, test IF-THEN

## Validacion

**Bloqueantes**: OG vacio, OE vacio, <2 resultados, resultado sin IOV, <2 actividades por resultado, IOV de OG/OE vacios, test IF-THEN vacio.

**Warnings**: FdV faltantes, linea base no definida, RRHH/cronograma/presupuesto vacios, supuestos vacios.

## Dependencias
- **Upstream obligatorio**: EST_SELECCIONADA_NOMBRE/JUST, EST_LOGICA_OG/OE/R1, EST_SCOPE_DENTRO, OBJ_001, OBJ_MD_01..03 (desde A05b y A05)
- **Opcionales**: OBJ_MD_04..05, OBJ_FD_*, EST_LOGICA_R2..R5, CONV_*, PROY_*, DEL_*, PROB_PC
- **Downstream**: A06 (Matriz Consistencia), A09 (Marco Logico), A10 (Presupuesto)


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
