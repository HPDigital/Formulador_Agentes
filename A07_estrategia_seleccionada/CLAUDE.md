# Agente A05b: Estrategia Seleccionada

## Descripcion
Ejecuta el paso de Analisis y Seleccion de Estrategias del EML/LFA.
Toma el arbol de objetivos (A05) y produce la estrategia de intervencion
seleccionada con clustering, evaluacion multicriterio, justificacion,
scope y borrador de logica de intervencion.

Este agente NO requiere input del usuario; todo se deriva de A05 + contexto.

## Uso

```bash
# Importar datos de A05 y ejecutar
python run.py --import-from ../A05_arbol_objetivos/data/project_X/canonical.json --project-id mi_proyecto
python run.py --project-id mi_proyecto --interactive

# Validar / exportar
python run.py --project-id mi_proyecto --validate-only
python run.py --project-id mi_proyecto --export
```

## Archivos

| Archivo | Descripcion |
|---------|-------------|
| agent.py | Logica principal con retry (max 2 intentos) |
| validate.py | Blocking errors vs warnings |
| canonical_keys.py | 34 keys organizadas en 6 grupos |
| ai_service.py | Cliente LLM unificado — NO TOCAR |
| data_store.py | Persistencia JSON — NO TOCAR |
| run.py | CLI entry point |
| skills/skill_estrategia_seleccionada.md | Skill metodologico completo EML/LFA |

## Claves Canonicas (34 keys)

### Clusters (5 keys)
| Clave | Descripcion |
|-------|-------------|
| EST_CLUSTER_01..05 | Clusters de objetivos identificados |

### Alternativas (3 keys)
| Clave | Descripcion |
|-------|-------------|
| EST_ALTERNATIVA_01..03 | Estrategias alternativas con evaluacion |

### Matriz Multicriterio (4 keys)
| Clave | Descripcion |
|-------|-------------|
| EST_MATRIZ_CRITERIOS | Criterios y pesos (pertinencia, factibilidad, eficacia, sostenibilidad) |
| EST_MATRIZ_EVALUACION | Puntuaciones por estrategia con justificacion |
| EST_MATRIZ_RANKING | Ranking final |
| EST_SENSIBILIDAD | Analisis de robustez |

### Seleccion (6 keys)
| Clave | Descripcion |
|-------|-------------|
| EST_SELECCIONADA_ID | ID de la estrategia elegida |
| EST_SELECCIONADA_NOMBRE | Nombre descriptivo |
| EST_SELECCIONADA_RESUMEN | Resumen en 2-3 oraciones |
| EST_SELECCIONADA_JUST | Justificacion detallada (min 30 palabras) |
| EST_RIESGOS | Riesgos con probabilidad/impacto/mitigacion |
| EST_SUPUESTOS | Supuestos de la estrategia |

### Scope y Exclusiones (5 keys)
| Clave | Descripcion |
|-------|-------------|
| EST_SCOPE_DENTRO | Objetivos dentro del proyecto |
| EST_SCOPE_FUERA | Objetivos fuera del proyecto |
| EST_SCOPE_SUPUESTOS | Objetivos convertidos en supuestos |
| EST_EXCLUIDA_01..02 | Estrategias no seleccionadas con razon |

### Logica de Intervencion (8 keys)
| Clave | Descripcion |
|-------|-------------|
| EST_LOGICA_OG | Objetivo General (borrador para logframe) |
| EST_LOGICA_OE | Objetivo Especifico |
| EST_LOGICA_R1..R5 | Resultados esperados con actividades indicativas |
| EST_LOGICA_SUPUESTOS | Supuestos iniciales para el logframe |

## Validacion

**Errores bloqueantes**: <2 clusters, <2 alternativas, matriz vacia, sin seleccion,
sin justificacion (<30 palabras), sin OG/OE, sin resultados.

**Warnings**: sin sensibilidad, sin supuestos, sin riesgos, scope no definido,
exclusiones sin documentar, pocos resultados, sin supuestos de logica.

## Dependencias
- **Upstream**: OBJ_001, OBJ_MD_01..05, OBJ_MI_01..05, OBJ_FD_01..05, OBJ_FI_01..05 (desde A05)
- **Opcionales**: CONV_013, CONV_016, PROY_005, DEL_005..008, ONG_*, PROB_PC
- **Downstream**: A06 (Matriz Consistencia), A09 (Marco Logico)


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
