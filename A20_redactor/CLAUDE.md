# Agente A13: Redactor v2

## Descripcion
Genera el documento Word final del proyecto a partir de una plantilla .docx
con metadatos embebidos. Busca datos en la memoria compartida via RAG de 2
capas, genera contenido por 3 canales (tabla/narrativa+datos/narrativa libre),
valida cada seccion, y escribe el .docx con formato APA 7ma edicion.

Regla C18: copiar datos canonicos TEXTUALMENTE. No produce datos canonicos;
produce un documento Word completo.

## Principios Obligatorios

**P1 — RAG de 2 capas:** Toda busqueda de datos pasa por Nivel 1 (Agent
Discovery: discover_agents) y Nivel 2 (Data Retrieval: retrieve_data).
Los terminos vienen de [BUSCAR_EN_MEMORIA] de cada placeholder.

**P2 — Plantilla del orquestador:** El redactor NO decide que plantilla usar.
La recibe del orquestador via --template o template_path. Si no la recibe,
escala con RAG_FAIL_TOTAL.

**P3 — Formato APA 7:** Times New Roman 12pt, interlineado doble, margenes
2.54cm, 5 niveles de titulo APA, tablas con 3 lineas horizontales.

**P4 — Respetar estructura:** NO modifica titulos de la plantilla. Solo
reemplaza parrafos [META:...] con contenido generado.

## Arquitectura de Modulos

| Modulo | Responsabilidad |
|--------|-----------------|
| template_parser.py | Lee .docx, extrae 87 placeholders con metadatos |
| content_generator.py | 3 canales de generacion (tabla/narr+datos/narr libre) |
| docx_writer.py | Motor Word APA 7 (estilos, tablas, parrafos) |
| validator.py | Valida antes de escribir + coherencia global |
| agent.py | Coordinador: RAG -> generar -> validar -> escribir |

## 3 Canales de Generacion

| Canal | Tipo | LLM | Secciones |
|-------|------|-----|-----------|
| Canal 1 | tabla_estructurada | NO (Python puro) | 47 |
| Canal 2 | narrativa_con_datos | SI (C18 textual) | 16 |
| Canal 3 | narrativa_generada | SI (libre) | 24 |

## Uso

### Generar documento completo
```bash
python run.py --project-id mi_proyecto \
  --import-from ../A12_Riesgos/data/project_X/canonical.json \
  --template ../PLANTILLAS_ONG/Indice_Por_DEFECTO.docx \
  --output ../test_run/documento.docx
```

### Generar secciones especificas
```bash
python run.py --project-id mi_proyecto \
  --template ../PLANTILLAS_ONG/Indice_Por_DEFECTO.docx \
  --sections-filter "Resumen ejecutivo,problema central,Objetivo General"
```

## Protocolo de Comunicacion

### Entrega al orquestador (SECTION_COMPLETE)
```
SECTION_COMPLETE {
  agent_id: "A13",
  seccion: "documento_completo",
  status: "COMPLETE | PARTIAL",
  confidence: 0.XX,
  advertencias: [...],
  timestamp: "ISO-8601"
}
```

### Escalacion (RAG_FAIL_TOTAL)
Si no recibe plantilla o no encuentra datos criticos:
```
RAG_FAIL_TOTAL {
  agent_id: "A13",
  dato_buscado: "descripcion del dato faltante",
  accion_sugerida: "solicitar al orquestador"
}
```

## Dependencias Upstream
Busca datos via RAG 2 capas en la memoria de TODOS los agentes.
No depende de codigos de clave especificos.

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
secciones y los campos obligatorios viven en la plantilla .docx,
no en memoria dinamica.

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
- No decido que plantilla usar — la recibo del orquestador
