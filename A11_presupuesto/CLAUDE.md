# Agente A11: BudgetLogic v2

## Descripcion
Pipeline de presupuestacion en 4 etapas basado en Marco Logico.
3 agentes LLM + 1 deterministico. RAG de 2 capas en el input.
Human-In-The-Loop en 4 puntos. Exporta Excel auditable con 12 hojas.

## Uso

### Pipeline completo (con HITL)
```bash
# Importar datos upstream y ejecutar
python run.py --project-id X --import-from ../A09_matriz_actores/data/project_X/canonical.json
python run.py --project-id X --generate

# Revisar y aprobar cada etapa
python run.py --project-id X --review etapa1
python run.py --project-id X --approve etapa1
# (repite para etapa2, etapa3, etapa4)

# Generar Excel final
python run.py --project-id X --export
```

### Pipeline automatico (sin HITL)
```bash
python run.py --project-id X --generate --auto-approve
python run.py --project-id X --interactive   # alias
```

### Solo validar
```bash
python run.py --project-id X --validate
```

### Ejecutar desde una etapa especifica
```bash
python run.py --project-id X --stage 3   # desde etapa 3
```

## Arquitectura

### 4 Etapas del Pipeline
| Etapa | Agente | LLM | Descripcion |
|-------|--------|-----|-------------|
| 1 | ActionExtractor | Si | Extrae acciones por OE/RE via RAG 2 capas |
| 2 | ResourceEngineer | Si | Deriva recursos con regla de calculo |
| 3 | PriceResearcher | Si | Investiga precios por jerarquia de fuentes |
| 4 | FinancialModeler | No | Consolida presupuesto, Gantt, flujo, financieros |

### Archivos
| Archivo | Descripcion |
|---------|-------------|
| agent.py | Wrapper principal, interfaz multi-agente |
| orchestrator.py | Pipeline 4 etapas + HITL |
| agents/agent_action_extractor.py | Agente 1 (LLM) |
| agents/agent_resource_engineer.py | Agente 2 (LLM) |
| agents/agent_price_researcher.py | Agente 3 (LLM) |
| agents/agent_financial_modeler.py | Agente 4 (deterministico) |
| services/schemas.py | Schemas Pydantic v2 |
| services/excel_generator.py | Excel 12 hojas con formulas |
| services/validation_engine.py | Validacion cadena RN-01 a RN-10 |
| services/pricing_utils.py | Conversion monetaria, consolidacion |
| canonical_keys.py | 22 claves canonicas |
| data_store.py | DataStore con RAG 2 capas (reutilizado) |
| ai_service.py | Cliente LLM unificado (reutilizado) |

### Excel de 12 hojas
1. Marco Logico — OG, OEs, REs, Acciones
2. Recursos por Accion — Personal, materiales, equipos, servicios
3. Precios Unitarios — PU con fuente, confiabilidad, semaforo
4. Presupuesto Detallado — =Cantidad*PU, subtotales
5. Presupuesto Resumido — Por OE, categoria, trimestre
6. RRHH — Perfiles, dedicacion, =Meses*CostoMensual
7. Adquisiciones — Equipos, metodo de compra
8. Gantt — Barras con formato condicional
9. Flujo de Caja — Ingresos por desembolso, egresos, saldo
10. Estado de Resultados — Ingresos vs gastos
11. Balance Proyectado — Activos = Pasivos + Patrimonio
12. Validacion — Semaforo de errores/warnings

### HITL (Human-In-The-Loop)
| Punto | Despues de | Que aprueba |
|-------|-----------|-------------|
| HITL-1 | Etapa 1 | Acciones por OE/RE |
| HITL-2 | Etapa 2 | Recursos y cantidades |
| HITL-3 | Etapa 3 | Precios consolidados |
| HITL-4 | Etapa 4 | Presupuesto y cronograma final |

Archivos HITL en: `data/{project_id}/review/etapa{N}.json`
Aprobacion: `data/{project_id}/review/etapa{N}.approved`

## Claves Canonicas (22)

| Clave | Descripcion |
|-------|-------------|
| PRES_TOTAL_EUR | Presupuesto total en EUR |
| PRES_TOTAL_LOCAL | Total en moneda local |
| PRES_MONEDA_LOCAL | Codigo ISO moneda |
| PRES_TIPO_CAMBIO | Tipo de cambio |
| PRES_POR_RUBRO | Por categoria de costo |
| PRES_LINEAS | Lineas presupuestarias detalladas |
| PRES_CONTRAT | Contrataciones |
| PRES_ADQUIS | Adquisiciones |
| PRES_OVERHEAD | Costos indirectos |
| PRES_CONTING | Contingencia |
| PRES_VIABLE | Viable SI/NO |
| PRES_EXCESO | Exceso sobre maximo |
| PRES_GANTT | Cronograma Gantt |
| PRES_RRHH | Recursos humanos |
| PRES_FLUJO | Flujo de caja mensual |
| PRES_EST_RES | Estado de resultados |
| PRES_BALANCE | Balance proyectado |
| PRES_ACCIONES | Acciones extraidas |
| PRES_RECURSOS | Recursos derivados |
| PRES_ITEMS_COST | Items costeados |
| PRES_RESUMEN | Resumen consolidado |
| PRES_VALIDACION | Log de validacion |

## Cadena de Consistencia
```
OE > RE > Accion > Recurso > Cantidad > PU > Costo Total > Mes > Flujo de Caja
```
Si se rompe cualquier eslabon: error en hoja 12 de validacion.

## Dependencias Upstream
- ORA_OG, ORA_OE, ORA_R1-R5 (logica de intervencion)
- ORA_ACT_* (actividades)
- PROY_003 (presupuesto maximo)
- PROY_004 (duracion en meses)
- DEL_001, DEL_002 (pais, zona)
- CONV_008-010, CONV_019, CONV_021 (convocatoria)

## Requisitos
```bash
pip install requests python-dotenv pydantic openpyxl
```
Requiere API key de Anthropic o OpenAI configurada en `.env`.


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
  agent_id: "A11",
  seccion: "presupuesto",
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
