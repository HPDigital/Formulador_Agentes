# Agente A05: Arbol de Objetivos

## Descripcion
Invierte el arbol de problemas (A04) en un arbol de objetivos, analiza alternativas
de intervencion y formula OG/OEs siguiendo la metodologia PCM/LFA de la UE.

Arquitectura de **3 pasos LLM secuenciales**:
1. **Paso 1** — Inversion del arbol (medios, fines, objetivo central, validacion medios-fines)
2. **Paso 2** — Analisis de alternativas y seleccion de estrategia
3. **Paso 3** — Formulacion OG/OEs + supuestos + exclusiones + temas transversales

Este agente NO requiere input del usuario; todo se deriva de A04 + contexto de convocatoria.

## Uso

```bash
# Importar datos de A04 y ejecutar los 3 pasos
python run.py --import-from ../A04_arbol_problemas/data/project_X/canonical.json --project-id mi_proyecto
python run.py --project-id mi_proyecto

# Ejecutar un paso individual (debug)
python run.py --project-id mi_proyecto --paso 1   # Solo inversion
python run.py --project-id mi_proyecto --paso 2   # Solo alternativas (requiere paso 1 guardado)
python run.py --project-id mi_proyecto --paso 3   # Solo OG/OEs (requiere pasos 1+2 guardados)

# Validar / exportar
python run.py --project-id mi_proyecto --validate-only
python run.py --project-id mi_proyecto --export
```

## Archivos

| Archivo | Descripcion |
|---------|-------------|
| agent.py | 3 pasos LLM secuenciales con retry (max 2 intentos por paso) |
| validate.py | Validacion por paso: validate_paso1/2/3 + validate_full |
| canonical_keys.py | ~50 keys organizadas en PASO1/PASO2/PASO3 |
| ai_service.py | Cliente LLM unificado — NO TOCAR |
| data_store.py | Persistencia JSON — NO TOCAR |
| run.py | CLI con --paso N para ejecucion individual |
| skills/skill_a05_arbol_objetivos.md | Skill unificado (inversion + alternativas + OG/OEs) |

## Claves Canonicas

### Paso 1 — Inversion (23 keys)
| Clave | Descripcion |
|-------|-------------|
| OBJ_001 | Objetivo central (inversion de PROB_PC) |
| OBJ_MD_01..05 | Medios directos (inversion de CD_01..05) |
| OBJ_MI_01..05 | Medios indirectos (inversion de CE_01..05) |
| OBJ_FD_01..05 | Fines directos (inversion de CSD_01..05) |
| OBJ_FI_01..05 | Fines indirectos (inversion de CSI_01..05) |
| OBJ_VALIDACION_MF | Evaluacion coherencia medios-fines |
| OBJ_SUFICIENCIA_EVAL | Evaluacion suficiencia del conjunto |

### Paso 2 — Alternativas (5 keys)
| Clave | Descripcion |
|-------|-------------|
| OBJ_ESTRATEGIA_01..03 | Estrategias alternativas con evaluacion 5 criterios |
| OBJ_ESTRATEGIA_SEL | Estrategia seleccionada + medios incluidos/excluidos |
| OBJ_ESTRATEGIA_JUST | Justificacion de la seleccion |

### Paso 3 — OG/OEs (22 keys)
| Clave | Descripcion |
|-------|-------------|
| OBJ_OG | Objetivo General ("Contribuir a...", max 25 palabras) |
| OBJ_OE_01..05 | Objetivos Especificos (verbos de cambio, max 25 palabras) |
| OBJ_TRAZA_OE_01..05 | Trazabilidad OE → MD |
| OBJ_SUPUESTO_01..05 | Supuestos (condiciones externas positivas) |
| OBJ_EXCLUIDO_01..03 | Medios excluidos con justificacion |
| OBJ_TRANSV_GENERO | Evaluacion transversal genero |
| OBJ_TRANSV_AMBIENTE | Evaluacion transversal ambiente |
| OBJ_TRANSV_INCLUSION | Evaluacion transversal inclusion |

## Validacion

**Errores bloqueantes** (no se guarda):
- Paso 1: OBJ_001 vacio, ningun MD, ningun FD
- Paso 2: menos de 2 estrategias, sin seleccion, sin justificacion
- Paso 3: OG vacio, OG sin "Contribuir a", OG >25 palabras, OE >25 palabras, verbos de actividad en OEs, menos de 2 OEs

**Warnings** (se guarda pero se reporta):
- Paso 1: <5 MDs, validacion MF vacia, suficiencia vacia
- Paso 3: OG/OE cerca del limite de palabras, trazabilidad faltante, pocos supuestos, transversales vacios

## Dependencias Upstream
- PROB_PC, PROB_PC_AMPLIADO, PROB_CD_01..05, PROB_CE_01..05, PROB_CSD_01..05, PROB_CSI_01..05 (desde A04)
- CONV_013, CONV_016, DEL_005, DEL_007, DEL_008, PROY_005 — OPCIONALES, enriquecen contexto

## Downstream
- A06 (Matriz Consistencia): OBJ_OG, OBJ_OE_01..05
- A07 (Operacionalizacion): OBJ_OE_01..05
- A09 (Marco Logico): OBJ_OG, OBJ_OE_01..05, OBJ_SUPUESTO_01..05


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
