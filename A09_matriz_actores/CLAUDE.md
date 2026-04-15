# Agente A06: Analisis de Actores (Stakeholder Mapping)

## Descripcion

Realiza el mapeo sistematico de actores del proyecto con doble clasificacion
(naturaleza institucional + rol), problemas percibidos vinculados al Arbol de
Problemas, Matriz Poder-Interes (escala 1-5), relaciones inter-actores, riesgos
de conflicto y supuestos candidatos para el Marco Logico.

Produce doble salida: JSON canonico para el pipeline + narrativa markdown para
el documento del proyecto.

## Uso

### Modo interactivo (permite agregar actores adicionales)
```bash
python run.py --interactive --project-id mi_proyecto
```

### Modo batch (sin input del usuario)
```bash
python run.py --project-id mi_proyecto
```

### Importar datos upstream y ejecutar
```bash
python run.py --import-from ../A05_arbol_objetivos/data/project_mi_proyecto/canonical.json --project-id mi_proyecto
python run.py --project-id mi_proyecto
```

### Con actores adicionales via JSON
```bash
python run.py --input-json inputs.json --project-id mi_proyecto
```
Donde inputs.json contiene:
```json
{
    "actores_adicionales": "Alcaldia de Cochabamba - gobierno local\nUNICEF - cooperacion internacional"
}
```

### Solo validar datos existentes
```bash
python run.py --validate-only --project-id mi_proyecto
```

### Exportar datos canonicos
```bash
python run.py --export --project-id mi_proyecto
```

## Claves Canonicas de Salida (7 claves)

| Clave | Tipo | Descripcion |
|-------|------|-------------|
| ACT_LISTA | list[dict] | Lista de 10+ actores con 12 dimensiones: id, nombre, tipo_institucional, rol_proyecto, problemas_percibidos, intereses, recursos_capacidades, poder (1-5), interes (1-5), actitud, oe_vinculados, estrategia |
| ACT_MAPA_PI | dict | Mapa poder-interes con actores clasificados por cuadrante (gestionar_de_cerca, mantener_satisfecho, mantener_informado, monitorear) |
| ACT_RELACIONES | list[dict] | Relaciones inter-actores par-a-par (tipo, descripcion, intensidad). Minimo 5. |
| ACT_VINC_OE | dict | Mapeo de cada OE a sus actores vinculados |
| ACT_RIESGOS | list[dict] | Riesgos de conflicto derivados de tensiones entre actores (probabilidad, impacto, mitigacion) |
| ACT_SUPUESTOS | list[dict] | Supuestos candidatos para el Marco Logico derivados de actores (texto, nivel_ml, criticidad). Minimo 3. |
| ACT_NARRATIVA | str | Texto narrativo completo (2000+ palabras) con tablas y analisis para el documento del proyecto |

## Doble Salida

El LLM produce dos bloques:
1. **JSON canonico** (entre \`\`\`json...\`\`\`) — datos estructurados para el pipeline
2. **Narrativa markdown** (entre \`\`\`markdown...\`\`\`) — texto para el documento

## Clasificacion de Actores

### Naturaleza institucional
gobierno_nacional, gobierno_local, sociedad_civil, sector_privado, academia, cooperacion_internacional, organizacion_base

### Rol en el proyecto
beneficiario_directo, beneficiario_indirecto, ejecutor, co_ejecutor, financiador, facilitador, regulador, opositor_potencial, aliado_estrategico

### Poder/Interes (escala 1-5)
- Umbral de cuadrante: >= 3 = Alto, < 3 = Bajo
- poder >= 3 AND interes >= 3 → gestionar_de_cerca
- poder >= 3 AND interes < 3 → mantener_satisfecho
- poder < 3 AND interes >= 3 → mantener_informado
- poder < 3 AND interes < 3 → monitorear

### Actitud
favorable, neutral, resistente

## Dependencias Upstream

### Obligatorias (REQUIRES)
| Clave | Fuente | Descripcion |
|-------|--------|-------------|
| DEL_005 | A03 | Zona de intervencion |
| DEL_007 | A03 | Poblacion meta |
| PROB_PC | A04 | Problema central |
| OBJ_OG | A05 | Objetivo general |
| OBJ_OE_01 | A05 | Al menos OE1 |
| PROY_005 | A01 | Pais |

### Opcionales (enriquecen el analisis)
- DEL_008, DEL_014, DEL_015 (A03)
- PROY_006, PROY_007 (A01)
- PROB_CD_01..05, PROB_CE_01..05, PROB_CSD_01..05, PROB_CSI_01..05 (A04)
- OBJ_OE_02..05, OBJ_MD_01..05, OBJ_SUPUESTO_01..05, OBJ_TRAZA_OE_01..05 (A05)
- ONG_001, ONG_002 (A02)
- PROY_001 (A01)

## Validaciones

El agente ejecuta dos niveles de validacion:

### Validacion estructural
- Minimo 10 actores
- Al menos 1 actor por tipo institucional
- Al menos 1 opositor potencial
- Poder y interes en rango 1-5
- Coherencia estrategia ↔ cuadrante poder-interes
- Minimo 5 relaciones inter-actores
- Minimo 3 supuestos candidatos (al menos 1 de criticidad alta)
- Narrativa minimo 1500 palabras

### Validacion de coherencia upstream
- Todos los OEs deben tener al menos 1 actor vinculado
- Todas las causas directas (PROB_CD_xx) deben tener al menos 1 actor que las percibe
- Los problemas percibidos deben referenciar claves reales del arbol
- Los OEs vinculados deben referenciar claves reales del arbol

## Downstream (quien consume estos datos)
- A07 (Operacionalizacion) — actividades vinculadas a actores
- A09 (Marco Logico) — supuestos derivados de actores (ACT_SUPUESTOS)
- A10 (Presupuesto) — contrapartidas de actores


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
