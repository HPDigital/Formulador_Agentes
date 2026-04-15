# Agente A04: Arbol de Problemas

## Descripcion
Construye el arbol de problemas completo a partir del problema central definido
en A03. Genera exactamente 5 causas directas, 5 causas estructurales,
5 consecuencias directas y 5 consecuencias indirectas usando LLM, siguiendo
las reglas C1, C2 y C8 del PCM.

Este agente NO requiere input del usuario; todo se deriva automaticamente
de los datos canonicos de A01 y A03.

## Uso

### Ejecutar (requiere datos de A01 y A03 importados)
```bash
python run.py --import-from ../A01_datos_proyecto/data/project_X/canonical.json --project-id mi_proyecto
python run.py --import-from ../A03_delimitacion/data/project_X/canonical.json --project-id mi_proyecto
python run.py --interactive --project-id mi_proyecto
```

### Modo batch
```bash
python run.py --project-id mi_proyecto
```

### Exportar datos
```bash
python run.py --export --project-id mi_proyecto
```

### Solo validar
```bash
python run.py --validate-only --project-id mi_proyecto
```

## Archivos

| Archivo | Descripcion |
|---------|-------------|
| agent.py | Logica principal, LLM con reintento (max 2 intentos) |
| validate.py | Validacion con separacion blocking_errors vs warnings |
| canonical_keys.py | Keys canonicas + regex anti-solucion |
| ai_service.py | Cliente LLM unificado (Anthropic/OpenAI) |
| data_store.py | Persistencia JSON con inmutabilidad C19 |
| run.py | CLI entry point |
| skills/skill_a04_arbol_problemas.md | Skill unificado inyectado al LLM |

## Claves Canonicas

Las claves usan nombres alineados con el prompt del LLM (passthrough directo):

| Clave | Descripcion |
|-------|-------------|
| PROB_PC | Problema central (25-40 palabras, copiado de DEL_014) |
| PROB_PC_AMPLIADO | Problema central ampliado (60-100 palabras, copiado de DEL_015) |
| PROB_CD_01..05 | 5 causas directas (max 15 palabras c/u) |
| PROB_CE_01..05 | 5 causas estructurales (CE_01 explica CD_01, etc.) |
| PROB_CSD_01..05 | 5 consecuencias directas (max 15 palabras c/u) |
| PROB_CSI_01..05 | 5 consecuencias indirectas (CSI_01 deriva de CSD_01, etc.) |

## Validacion

La validacion (validate.py) separa dos niveles:

**Errores bloqueantes** (no se guarda):
- B1: Faltan keys obligatorias
- B2: Keys vacias
- B3: PROB_PC fuera de rango extremo (<15 o >60 palabras)
- B4: Items con mas de 20 palabras (maximo absoluto)
- B5: No hay exactamente 5 de cada tipo

**Warnings** (se guarda pero se reporta):
- W1: PROB_PC fuera de rango ideal (25-40) pero dentro de tolerancia
- W2: Items entre 16-20 palabras (ideal <=15)
- W3: Solucion disfrazada detectada por regex
- W4: Verbos de actividad (implementar, construir, etc.)
- W5: Duplicados exactos

## Mecanismo de reintento

Si el LLM falla (JSON malformado o errores bloqueantes), el agente reintenta
hasta 2 veces, incluyendo feedback del error en el prompt para que el LLM
corrija solo lo necesario.

## Dependencias Upstream
- DEL_014 (Problema corto) desde A03
- DEL_015 (Problema ampliado) desde A03
- DEL_007 (Poblacion) desde A03
- DEL_008 (Beneficiarios directos) desde A03
- DEL_005 (Zona) desde A03
- PROY_005 (Pais) desde A01
- CONV_013 (Sectores prioritarios) desde A01 — OPCIONAL, enriquece contexto

## Integracion
Este agente es 100% independiente. Para usarlo en otro proyecto:
1. Copiar la carpeta completa
2. Instalar dependencias: `pip install -r requirements.txt`
3. Configurar `.env` con la API key
4. Importar datos de A01 y A03
5. Ejecutar con `python run.py`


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
