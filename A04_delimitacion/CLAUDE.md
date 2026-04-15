# Agente A03: Delimitacion

## Descripcion
Define el alcance geografico del proyecto, la poblacion meta (beneficiarios directos
e indirectos) y refina el enunciado del problema central usando LLM siguiendo la
regla C1 del PCM (25-40 palabras, situacion negativa existente).

## Uso

### Modo interactivo
```bash
python run.py --interactive --project-id mi_proyecto
```

### Modo batch
```bash
python run.py --input-json inputs.json --project-id mi_proyecto
```

### Importar datos de A01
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

### Delimitacion Geografica y Poblacional (DEL_001 - DEL_012)
| Clave | Descripcion |
|-------|-------------|
| DEL_001 | Pais de ejecucion |
| DEL_002 | Departamento / Estado |
| DEL_003 | Provincia |
| DEL_004 | Municipio o distrito |
| DEL_005 | Zona, barrio o comunidades |
| DEL_006 | Coordenadas geograficas |
| DEL_007 | Poblacion total del area |
| DEL_008 | Beneficiarios directos |
| DEL_009 | Beneficiarios indirectos |
| DEL_010 | Porcentaje de mujeres (%) |
| DEL_011 | Rango de edad predominante |
| DEL_012 | Criterios de seleccion de beneficiarios |

### Problema Central (DEL_013 - DEL_015)
| Clave | Descripcion |
|-------|-------------|
| DEL_013 | Descripcion del problema por el usuario (texto original) |
| DEL_014 | Problema corto refinado (25-40 palabras, regla C1) |
| DEL_015 | Problema ampliado (50-100 palabras) |

## Reglas de Validacion
- DEL_001: Pais es obligatorio
- DEL_002: Departamento es obligatorio
- DEL_004: Municipio es obligatorio
- DEL_007: Poblacion debe ser mayor a 0
- DEL_008: Beneficiarios directos deben ser mayor a 0
- DEL_008: Beneficiarios directos no pueden superar la poblacion total
- DEL_010: Porcentaje de mujeres entre 0 y 100
- DEL_013: Descripcion del problema es obligatoria
- DEL_014: Problema corto debe tener 25-40 palabras (regla C1)
- DEL_014: No debe contener 18 palabras prohibidas (regla C2)
- DEL_015: Problema ampliado debe tener 50-100 palabras

## Regla C1 (Problema Corto)
El problema debe describir una situacion negativa EXISTENTE, no la ausencia de
una solucion. Debe tener entre 25 y 40 palabras, con sujeto, verbo en presente
indicativo y predicado.

## Regla C2 (Palabras Prohibidas)
Las siguientes palabras estan prohibidas en el enunciado del problema:
implementar, construir, capacitar, dotar, instalar, crear, establecer,
desarrollar, mejorar, fortalecer, ejecutar, realizar, falta de, ausencia de,
carencia de, inexistencia de, no hay, no existe.

## Dependencias Upstream
- PROY_005 (Pais) desde A01
- PROY_006 (Region) desde A01

Si no se importan, el usuario debe proporcionarlos manualmente.

## Integracion
Este agente es 100% independiente. Para usarlo en otro proyecto:
1. Copiar la carpeta completa
2. Instalar dependencias: `pip install -r requirements.txt`
3. Configurar `.env` con la API key
4. Importar datos de A01: `python run.py --import-from ...`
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
