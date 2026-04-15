# Agente A01: Datos del Proyecto

## Descripcion
Recopila los datos basicos del proyecto (nombre, financiador, presupuesto, pais, sector)
y extrae parametros estructurados del texto de convocatoria usando LLM. Es el primer
agente en la cadena y no requiere datos de otros agentes.

## Uso

### Modo interactivo
```bash
python run.py --interactive --project-id mi_proyecto
```

### Modo batch
```bash
python run.py --input-json inputs.json --project-id mi_proyecto
```

### Importar datos de otro agente
```bash
python run.py --import-from ../otro_agente/data/project_X/canonical.json --project-id mi_proyecto
```

### Exportar datos
```bash
python run.py --export --project-id mi_proyecto
```

### Solo validar
```bash
python run.py --validate-only --project-id mi_proyecto
```

## Claves Canonicas

### Datos del Proyecto (PROY_001 - PROY_010)
| Clave | Descripcion |
|-------|-------------|
| PROY_001 | Nombre del proyecto |
| PROY_002 | Financiador principal |
| PROY_003 | Presupuesto maximo (EUR) |
| PROY_004 | Duracion estimada (meses) |
| PROY_005 | Pais de ejecucion |
| PROY_006 | Region o departamento |
| PROY_007 | Sector tematico |
| PROY_008 | ODS principal |
| PROY_009 | Moneda local |
| PROY_010 | Tipo de cambio EUR a moneda local |

### Datos de Convocatoria (CONV_001 - CONV_025)
| Clave | Descripcion |
|-------|-------------|
| CONV_001 | Referencia de la convocatoria |
| CONV_002 | Titulo completo de la convocatoria |
| CONV_003 | Nombre completo del financiador |
| CONV_004 | Programa o instrumento de financiacion |
| CONV_005 | Lote o componente especifico |
| CONV_006 | Fechas clave (apertura, cierre) |
| CONV_007 | Subvencion minima (EUR) |
| CONV_008 | Subvencion maxima (EUR) |
| CONV_009 | Cofinanciacion UE (%) |
| CONV_010 | Cofinanciacion local (%) |
| CONV_011 | Duracion minima (meses) |
| CONV_012 | Duracion maxima (meses) |
| CONV_013 | Sectores prioritarios |
| CONV_014 | Zona geografica elegible |
| CONV_015 | Criterios de elegibilidad |
| CONV_016 | Acciones elegibles |
| CONV_017 | Acciones NO elegibles |
| CONV_018 | Costes elegibles |
| CONV_019 | Costes NO elegibles |
| CONV_020 | Criterios de evaluacion |
| CONV_021 | Condiciones de ejecucion |
| CONV_022 | Prioridades transversales |
| CONV_023 | Requisitos de la propuesta |
| CONV_024 | Marco logico requerido (si/no) |
| CONV_025 | Fuente del texto de convocatoria |

## Reglas de Validacion
- PROY_001: Nombre del proyecto minimo 10 caracteres
- PROY_002: Financiador es obligatorio
- PROY_003: Presupuesto debe ser mayor a 0
- PROY_004: Duracion debe ser mayor a 0 meses
- PROY_005: Pais de ejecucion es obligatorio
- PROY_006: Region es obligatoria
- PROY_007: Sector tematico es obligatorio
- CONV_007/008: Subvencion minima no puede ser mayor que la maxima
- CONV_011/012: Duracion minima no puede ser mayor que la maxima

## Dependencias Upstream
Ninguna. Este es el primer agente en la cadena.

## Integracion
Este agente es 100% independiente. Para usarlo en otro proyecto:
1. Copiar la carpeta completa
2. Instalar dependencias: `pip install -r requirements.txt`
3. Configurar `.env` con la API key
4. Ejecutar con `python run.py`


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
