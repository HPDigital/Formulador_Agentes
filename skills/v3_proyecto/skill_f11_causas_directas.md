---
name: skill-f11-causas-directas
description: >
  Genera 5 causas directas (inmediatas) del problema central via IA, validando que no contengan
  soluciones disfrazadas. Usa PROMPT_CAUSAS_DIRECTAS con SYSTEM_PROMPT anti-solucion y max 15 palabras.
interaction_type: autonomous
---

# Skill F1.1 — Causas Directas

## 1. Proposito
Identificar exactamente 5 causas directas (inmediatas) que explican por que la Variable Dependiente Principal (VDP) se encuentra en niveles problematicos. Las causas responden: "Por que la VDP esta en niveles bajos/negativos?" Cada causa debe ser un factor concreto, observable y previo al problema, sin incluir soluciones ni verbos de accion. Output: lista `CAUSAS_DIRECTAS` almacenada en el DataBus.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central formulado en F0 |
| `Keys.PROBLEMA_AMPLIADO` (`"datos.f0.problema_ampliado"`) | `str` | Version ampliada del problema |
| `Keys.VDP` (`"datos.f0.variable_dependiente_principal"`) | `str` | Variable dependiente principal |
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Ubicacion geografica del proyecto |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Poblacion objetivo |
| `Keys.UNIDAD_MEDIDA` (`"datos.f0.unidad_medida"`) | `str` | Unidad de medida de la VDP |
| `Keys.FENOMENO_OBSERVABLE` (`"datos.f0.fenomeno_observable"`) | `str` | Fenomeno observable asociado a la VDP |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU formateadas (opcional) |

```python
requires = [Keys.PROBLEMA, Keys.PROBLEMA_AMPLIADO, Keys.VDP]
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CAUSAS_DIRECTAS` (`"datos.f1.causas_directas"`) | `list[str]` | Lista de 5 causas directas del problema central |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge", "project_history"]
```

Query RAG construida por `build_rag_query()`:
```
"causas directas problema {problema} {donde} arbol problemas PCM"
```

## 4. Prompt de IA

```
Eres experto en formulacion de proyectos y metodologia del Marco Logico.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VARIABLE DEPENDIENTE PRINCIPAL (VDP): {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- FENOMENO OBSERVABLE: {fenomeno_observable}

TAREA: Lista EXACTAMENTE 5 CAUSAS DIRECTAS (inmediatas) que explican por que la VDP
se encuentra en niveles problematicos.

ENFOQUE CRITICO:
- Las causas deben responder: "Por que la VDP '{variable_dependiente_principal}'
  esta en niveles bajos/negativos?"
- Cada causa debe ser un factor inmediato, concreto y observable que impacta
  directamente el nivel de la VDP
- Las causas PRECEDEN al problema y a la VDP: son las razones de que la VDP
  este en ese estado negativo
- NO incluyas soluciones, no uses verbos de accion (implementar, construir, capacitar)
- Frases cortas, observables, maximo 15 palabras

ALINEAMIENTO EU:
Si se proporcionan condiciones EU abajo, las causas directas deben ser coherentes con los
SECTORES TEMATICOS PRIORITARIOS de la convocatoria. Esto significa que las causas deben
reflejar problematicas que sean abordables dentro del marco tematico de la convocatoria,
de modo que las soluciones derivadas (en Fase 2) puedan alinearse naturalmente con las
acciones elegibles y prioridades del financiador.

EJEMPLO (VDP: "Tasa de acceso efectivo al servicio priorizado"):
- "Cobertura territorial insuficiente del servicio"
- "Tiempos de atencion superiores al estandar"
- "Baja capacidad operativa institucional"

{condiciones_eu}
Devuelve SOLO JSON:
{
    "Causas_Directas": ["causa 1", "causa 2", "causa 3", "causa 4", "causa 5"]
}
```

Placeholders del prompt:
- `{donde}` <- `bus.get(Keys.DONDE)`
- `{quien_que}` <- `bus.get(Keys.QUIEN_QUE)`
- `{problema}` <- `bus.get(Keys.PROBLEMA)`
- `{problema_ampliado}` <- `bus.get(Keys.PROBLEMA_AMPLIADO)`
- `{variable_dependiente_principal}` <- `bus.get(Keys.VDP)`
- `{unidad_medida}` <- `bus.get(Keys.UNIDAD_MEDIDA)`
- `{fenomeno_observable}` <- `bus.get(Keys.FENOMENO_OBSERVABLE)`
- `{condiciones_eu}` <- `bus.get(Keys.EU_CONDICIONES_FORMATEADAS)`

## 5. System Prompt

```
Eres un asistente experto en metodologia de formulacion de proyectos.

REGLAS:
1. NUNCA incluyas soluciones
2. Las causas PRECEDEN al problema
3. Las consecuencias SIGUEN al problema
4. Enunciados observables/medibles
5. SIEMPRE responde SOLO con JSON valido
6. Frases cortas (maximo 15 palabras)

EVITA: implementar, construir, capacitar, dotar, "falta de", "ausencia de"
```

## 6. Logica de Validacion

### `validar_no_soluciones(texto)` (de `core/validators.py`)
Aplica a CADA causa generada. Detecta palabras/frases prohibidas de la lista `PALABRAS_SOLUCION`:

```python
PALABRAS_SOLUCION = [
    "implementar", "construir", "capacitar", "dotar", "instalar",
    "crear", "establecer", "desarrollar", "mejorar", "fortalecer",
    "falta de", "ausencia de", "carencia de", "inexistencia de",
    "no hay", "no existe", "no tienen", "no cuentan con",
]
```

- Si 0 palabras encontradas: `valid=True, severity="none"`
- Si 1-2 palabras encontradas: `valid=True, severity="warning"` (alerta pero permite continuar)
- Si 3+ palabras encontradas: `valid=False, severity="error"` (bloquea avance)

### `validar_campos_completos(items, "causas_directas")`
- Requiere 5 items no vacios.
- Si hay campos vacios: `valid=False, severity="error"`.

### `on_ai_response()`
1. Extrae `response["Causas_Directas"]` (lista de strings).
2. Popula los 5 campos de texto de la UI con las causas generadas.
3. Retorna `{"causas": causas}`.

### `on_complete()`
1. Obtiene datos desde `final_data` o `self.get_data()`.
2. Filtra causas no vacias: `filled = [c for c in causas if c.strip()]`.
3. **Validacion critica**: Si `len(filled) < 3`, lanza `ValueError("Se requieren al menos 3 causas directas.")`.
4. Guarda en bus: `bus.set(Keys.CAUSAS_DIRECTAS, filled)`.
5. Guarda version: `bus.save_version("f1.causas_directas", data)`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- **14 palabras prohibidas** (anti-solucion): "implementar", "construir", "falta de", "crear", "desarrollar", "disenar", "establecer", "fortalecer", "generar", "instalar", "introducir", "mejorar", "promover", "proponer".
- **Minimo 5 items** requeridos por el esquema (`ITEMS_REQUERIDOS["causas_directas"] = 5`), pero `on_complete` acepta minimo 3 causas no vacias.
- **Maximo 15 palabras** por causa directa.
- Las causas PRECEDEN al problema: son factores que explican el estado negativo de la VDP.
- Las causas NO son consecuencias ni soluciones.
- Cada causa debe ser un enunciado observable y medible.
- Si hay condiciones EU, las causas deben alinearse con los sectores tematicos prioritarios de la convocatoria.

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 250 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

```json
{
    "Causas_Directas": [
        "causa directa 1 (max 15 palabras)",
        "causa directa 2 (max 15 palabras)",
        "causa directa 3 (max 15 palabras)",
        "causa directa 4 (max 15 palabras)",
        "causa directa 5 (max 15 palabras)"
    ]
}
```

Dato interno almacenado:
```json
{
    "causas": ["causa 1", "causa 2", "causa 3", "causa 4", "causa 5"]
}
```

## 9. Interaccion con Usuario
**Tipo**: `form`

El bloque presenta un formulario con 5 campos de texto (`CTkTextbox`, alto 50px, wrap="word"):
- Cada campo tiene etiqueta "Causa Directa N:".
- Los campos se pre-llenan con datos existentes del DataBus o del draft.
- El usuario puede editar manualmente cada causa despues de la generacion IA.
- Se requiere al menos 3 causas no vacias para completar el bloque.

Flujo:
1. Se muestran los 5 campos (vacios o pre-llenados).
2. El usuario puede pulsar "Generar con IA" para invocar el prompt.
3. La IA llena los 5 campos automaticamente.
4. El usuario revisa y ajusta las causas.
5. Al confirmar, se ejecuta `on_complete()` con validacion.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Invocado por el `Orchestrator` para generar las 5 causas via LLM |
| `RAGService` | Consulta fuentes `pcm_knowledge` y `project_history` para contextualizar |
| `DataBus` | Lee inputs de F0, escribe `CAUSAS_DIRECTAS` |
| `validators.validar_no_soluciones` | Validacion anti-solucion por cada causa |
| `validators.validar_campos_completos` | Verifica que los 5 campos esten llenos |
