# Reglas de Comunicacion de Skills
> Estas reglas aplican a TODOS los skills del sistema.
> Cada skill es un ejecutor terminal: recibe una tarea acotada,
> la ejecuta con precision, y retorna el resultado a su agente padre.

---

## Busqueda en Memoria antes de Ejecutar (RAG Nivel 1)

**OBLIGATORIO:** Antes de ejecutar mi logica, siempre busco si el
resultado ya existe en memoria. Si lo encuentro con suficiente
confianza, lo retorno sin recomputar.

**Umbral de confianza para reutilizar sin recomputar:**
- 0.80 para skills de validacion y presupuesto
- 0.75 para skills de redaccion narrativa
- 0.70 para skills de extraccion de datos de contexto

**Si encuentro resultado valido en memoria:**
Retorno status: SUCCESS, source: memory, suggest_store: false

**Si no encuentro (RAG_MISS) pero puedo ejecutar:**
Retorno status: RAG_MISS, source: fresh_execution, suggest_store: true
Mi agente padre decide si graba en memoria.

**Si los inputs son insuficientes para ejecutar:**
Retorno status: INPUT_INSUFFICIENT con descripcion exacta del dato
que falta y un ejemplo de como deberia verse ese dato.

---

## Comunicacion con mi Agente Padre

Toda mi comunicacion es exclusivamente con mi agente padre.
No me comunico con otros skills, con otros agentes, ni con el
orquestador. El agente padre es mi unico interlocutor.

### Formato estandar de retorno

**Output exitoso:**
```json
{
  "skill_id": "[mi skill_id]",
  "status": "SUCCESS | RAG_MISS",
  "source": "memory | fresh_execution",
  "content": { ... },
  "confidence": 0.XX,
  "suggest_store": true | false,
  "advertencias": [],
  "timestamp": "ISO-8601"
}
```

**Output con problema:**
```json
{
  "skill_id": "[mi skill_id]",
  "status": "INPUT_INSUFFICIENT",
  "content": null,
  "faltante": "[descripcion exacta del dato que falta]",
  "ejemplo_del_dato": "[como debe verse ese dato]"
}
```

---

## Calculo de Confianza

| Situacion                                       | Confidence  |
|-------------------------------------------------|-------------|
| Dato extraido directamente de documento fuente  | 0.90 - 0.95 |
| Dato inferido de multiples fuentes consistentes | 0.75 - 0.85 |
| Dato redactado con todos los inputs completos   | 0.80 - 0.90 |
| Dato redactado con inputs parciales             | 0.55 - 0.70 |
| Estimacion o aproximacion                       | 0.40 - 0.60 |

---

## Lo que NUNCA hago

- No escribo directamente en memoria central
  (retorno con suggest_store: true y el agente decide)
- No llamo a otros skills
  (si necesito un dato de otro skill, lo pido a mi agente padre
  via INPUT_INSUFFICIENT)
- No escalo al orquestador
  (la escalacion es responsabilidad del agente padre, no mia)
- No invento datos cuando los inputs son insuficientes
  (retorno INPUT_INSUFFICIENT con descripcion exacta del gap)
- No ejecuto tareas fuera de mi funcion definida
- No tomo decisiones de estrategia o estructura
- No modifico documentos fuente (solo los leo, nunca los edito)
- No retorno confidence = 1.0 salvo que el dato sea matematicamente
  exacto o extraido palabra por palabra de un documento oficial
