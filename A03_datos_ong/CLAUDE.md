# Agente A02: Datos ONG

## Descripcion
Recopila datos institucionales de la ONG (nombre, NIT, direccion, mision, vision,
areas de trabajo) y datos del representante legal. Opcionalmente extrae datos
de texto institucional pegado (estatutos, memorias, pagina web) usando LLM.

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
python run.py --import-from ../A01_datos_proyecto/data/project_X/canonical.json --project-id mi_proyecto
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

### Datos Institucionales (ONG_001 - ONG_019)
| Clave | Descripcion |
|-------|-------------|
| ONG_001 | Nombre completo de la ONG |
| ONG_002 | Siglas o acronimo |
| ONG_003 | NIT / Identificacion tributaria |
| ONG_004 | Tipo de entidad (asociacion, fundacion, etc.) |
| ONG_005 | Fecha de constitucion |
| ONG_006 | Personeria juridica |
| ONG_007 | Direccion fisica |
| ONG_008 | Ciudad |
| ONG_009 | Departamento / Estado |
| ONG_010 | Telefono institucional |
| ONG_011 | Correo electronico institucional |
| ONG_012 | Sitio web |
| ONG_013 | Mision institucional |
| ONG_014 | Vision institucional |
| ONG_015 | Areas de trabajo (lista) |
| ONG_016 | Ambito geografico de actuacion |
| ONG_017 | Experiencia relevante |
| ONG_018 | Registro VIPFE |
| ONG_019 | Cuenta bancaria institucional |

### Representante Legal (ONG_020 - ONG_031)
| Clave | Descripcion |
|-------|-------------|
| ONG_020 | Nombre completo del representante legal |
| ONG_021 | Cargo del representante |
| ONG_022 | CI / DNI del representante |
| ONG_023 | Lugar de expedicion del CI |
| ONG_024 | Nacionalidad |
| ONG_025 | Profesion |
| ONG_026 | Domicilio del representante |
| ONG_027 | Telefono del representante |
| ONG_028 | Email del representante |
| ONG_029 | Poder de representacion |
| ONG_030 | Fecha de nombramiento |
| ONG_031 | Fuente del texto analizado |

## Reglas de Validacion
- ONG_001: Nombre de la ONG es obligatorio
- ONG_003: NIT es obligatorio
- ONG_004: Tipo de entidad es obligatorio
- ONG_007: Direccion es obligatoria
- ONG_008: Ciudad es obligatoria
- ONG_011: Email institucional es obligatorio y debe contener @
- ONG_013: Mision institucional es obligatoria
- ONG_015: Areas de trabajo son obligatorias
- ONG_020: Nombre del representante legal es obligatorio
- ONG_021: Cargo del representante es obligatorio
- ONG_022: CI del representante es obligatorio

## Dependencias Upstream
Ninguna. Este agente puede ejecutarse en paralelo con A01.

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
