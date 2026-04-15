---
name: skill-creator-rag2stages
description: >
  Crea skills especializados para el sistema multi-agente con RAG de 2 capas.
  Usa este skill cuando necesites crear un nuevo skill para un agente, disenar
  las busquedas semanticas que el skill usara, definir sus inputs/outputs con
  status y confidence, o estructurar la relacion vertical skill-agente-orquestador.
  Tambien activa cuando se pida "crear skill", "nuevo skill", "skill para X",
  o cualquier referencia a definir ejecutores terminales del sistema.
---

# Skill Creator RAG 2 Stages

Crea skills especializados que operan dentro del sistema multi-agente con
busqueda semantica de 2 capas. Cada skill es un ejecutor terminal: recibe
una tarea acotada, la ejecuta, y retorna el resultado a su agente padre.

---

## Proceso de Creacion

### Fase 1 — Captura de Intento

Responde estas preguntas antes de escribir:
1. Que debe hacer este skill? (funcion core en 1-3 oraciones)
2. A que agente padre pertenece?
3. Que tipo de skill es? (Extractor / Redactor / Validador / Calculador / Buscador)
4. Que inputs necesita y de donde vienen?
5. Que output produce y con que formato?

### Fase 2 — Disenar la Busqueda RAG

TODO skill debe buscar en memoria ANTES de ejecutar. Disenar:

**Queries semanticos:** Que terminos usara para buscar en la memoria
compartida. Los queries deben ser descriptivos, nunca codigos:
```
CORRECTO: "objetivo general del proyecto formulado como impacto"
CORRECTO: "actividades por objetivo especifico con costos"
INCORRECTO: "OBJ_OG"
INCORRECTO: "MT_ACT_OE_01"
```

**Umbral de confianza:** Segun el tipo de skill:
- 0.80 para validacion y presupuesto
- 0.75 para redaccion narrativa
- 0.70 para extraccion de datos

**Comportamiento cuando NO encuentra:**
- Si puede ejecutar sin el dato: status=RAG_MISS, ejecutar fresco
- Si NO puede: status=INPUT_INSUFFICIENT, describir que falta

### Fase 3 — Escribir el SKILL.md

Usar esta estructura EXACTA:

```markdown
---
name: [skill-id]
description: >
  [Descripcion optimizada para activacion. Incluir que hace, cuando usarlo,
  y palabras clave que activen el skill. Ser "pushy" para evitar sub-activacion.]
---

# [Nombre del Skill]

## 1. IDENTIDAD

skill_id:          [nombre-descriptivo]
nombre_display:    [Nombre para Humanos]
agente_padre:      [ID del agente padre]
tipo:              [Extractor | Redactor | Validador | Calculador | Buscador]
herramientas:      [Read, Grep, Glob, Bash, etc.]
modelo_sugerido:   [haiku | sonnet | opus]

## 2. FUNCION EXACTA

[1-3 oraciones describiendo QUE hace, no COMO lo hace]

## 3. BUSQUEDA RAG NIVEL 1 (antes de ejecutar)

Antes de ejecutar mi logica, busco en memoria:

**Queries semanticos:**
- "[query 1 descriptivo]"
- "[query 2 descriptivo]"

**Umbral:** confidence >= [0.70|0.75|0.80]

**Si encuentro:** Retorno status=SUCCESS, source=memory
**Si no encuentro pero puedo ejecutar:** Ejecuto fresco, status=RAG_MISS
**Si no puedo ejecutar:** Retorno status=INPUT_INSUFFICIENT

## 4. INPUTS Y OUTPUTS

**Inputs:**
| Input | Tipo | Obligatorio | Fuente |
|-------|------|-------------|--------|
| [input1] | [tipo] | Si/No | [RAG / usuario / agente padre] |

**Output:**
| Campo | Tipo | Descripcion |
|-------|------|-------------|
| content | [tipo] | [que contiene] |
| status | enum | SUCCESS / RAG_MISS / INPUT_INSUFFICIENT |
| confidence | float | 0.0-1.0 |
| suggest_store | bool | Si el agente padre debe grabar en memoria |

## 5. LOGICA DE EJECUCION

[Pasos numerados del algoritmo]

## 6. REGLAS ESPECIFICAS

[Formato, idioma, palabras prohibidas, limites]

## 7. COMUNICACION CON AGENTE PADRE

Solo me comunico con mi agente padre. Nunca con otros skills,
agentes, ni el orquestador.

**Formato de retorno:**
```json
{
  "skill_id": "[mi id]",
  "status": "SUCCESS | RAG_MISS | INPUT_INSUFFICIENT",
  "source": "memory | fresh_execution",
  "content": { ... },
  "confidence": 0.XX,
  "suggest_store": true | false,
  "timestamp": "ISO-8601"
}
```

## 8. LO QUE NUNCA HAGO

- No escribo en memoria (retorno con suggest_store: true)
- No llamo a otros skills
- No escalo al orquestador (eso lo hace mi agente padre)
- No invento datos cuando inputs son insuficientes
- No retorno confidence=1.0 salvo dato exacto de fuente oficial
```

### Fase 4 — Validar el Skill

Checklist de validacion antes de entregar:

- [ ] Tiene queries semanticos (no codigos de clave)
- [ ] Define umbral de confidence segun tipo
- [ ] Los 3 estados de retorno estan definidos (SUCCESS/RAG_MISS/INPUT_INSUFFICIENT)
- [ ] No escribe en memoria (solo suggest_store)
- [ ] No llama a otros skills ni agentes
- [ ] La descripcion es lo suficientemente "pushy" para activacion
- [ ] El skill es autocontenido (no depende de archivos externos no declarados)

---

## Tipos de Skill y Patrones

### Tipo A — Extractor
- Lee sin modificar documentos fuente
- Retorna exactamente lo que esta en la fuente
- Confidence: 0.85+ extraccion directa, 0.65 inferencia

### Tipo B — Redactor
- Transforma datos validados en texto narrativo
- Solo redacta si tiene todos los datos
- Confidence: 0.80-0.90 con inputs completos, 0.55-0.70 parciales

### Tipo C — Validador
- Verifica contra un checklist explicito
- Retorna aprobado/rechazado + observaciones especificas
- No corrige — reporta

### Tipo D — Calculador
- Produce valores numericos trazables
- Nunca redondea sin indicarlo
- Confidence: 1.0 solo con datos duros confirmados

### Tipo E — Buscador
- Busca en fuentes autorizadas
- Retorna siempre la fuente de cada dato
- Indica obsolescencia si dato es antiguo

---

## Relacion Vertical: Skill → Agente → Orquestador

```
ORQUESTADOR
  │  Asigna tarea + ubicacion de memoria
  │  Recibe SECTION_COMPLETE con confidence
  ▼
AGENTE PADRE
  │  Busca en memoria RAG Nivel 1 y 2
  │  Invoca skills en orden definido
  │  Graba en memoria lo que el skill retorna
  │  Escala al orquestador si RAG_FAIL_TOTAL
  ▼
SKILL (yo)
  │  Busco en memoria RAG Nivel 1 (solo mi dominio)
  │  Ejecuto mi logica acotada
  │  Retorno resultado con status + confidence
  │  suggest_store: true si es dato nuevo
  ▲
  NO subo mas alla de mi agente padre
```

**Reglas de la relacion vertical:**
- R3: Skills no escriben en memoria. Retornan al agente padre.
- R4: Skills no llaman a otros skills ni agentes.
- El agente padre decide que graba, que descarta, y cuando escalar.
- Si el skill necesita un dato de otro dominio, retorna INPUT_INSUFFICIENT
  y el agente padre lo resuelve (buscando en otro skill o escalando).
