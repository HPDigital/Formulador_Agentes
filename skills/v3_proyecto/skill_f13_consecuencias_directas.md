---
name: skill-f13-consecuencias-directas
description: >
  Genera 5 consecuencias directas (efectos inmediatos) del problema central via IA.
  Usa PROMPT_CONSECUENCIAS_DIRECTAS con SYSTEM_PROMPT anti-solucion y max 15 palabras.
interaction_type: autonomous
---

# Skill F1.3 — Consecuencias Directas

## 1. Proposito
Identificar exactamente 5 consecuencias directas (efectos inmediatos) producidas porque la Variable Dependiente Principal (VDP) se encuentra en niveles problematicos. Las consecuencias responden: "Que ocurre en la vida de la poblacion porque la VDP esta en niveles negativos?" Cada consecuencia debe ser un efecto observable e inmediato sobre la poblacion o el territorio. Output: lista `CONSECUENCIAS_DIRECTAS` almacenada en el DataBus.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central formulado en F0 |
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Ubicacion geografica del proyecto |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Poblacion objetivo |
| `Keys.PROBLEMA_AMPLIADO` (`"datos.f0.problema_ampliado"`) | `str` | Version ampliada del problema |
| `Keys.VDP` (`"datos.f0.variable_dependiente_principal"`) | `str` | Variable dependiente principal |
| `Keys.UNIDAD_MEDIDA` (`"datos.f0.unidad_medida"`) | `str` | Unidad de medida de la VDP |
| `Keys.FENOMENO_OBSERVABLE` (`"datos.f0.fenomeno_observable"`) | `str` | Fenomeno observable asociado a la VDP |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU formateadas (opcional) |

```python
requires = [Keys.PROBLEMA]
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CONSECUENCIAS_DIRECTAS` (`"datos.f1.consecuencias_directas"`) | `list[str]` | Lista de 5 consecuencias directas del problema central |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"consecuencias efectos problema {problema} PCM"
```

## 4. Prompt de IA

```
Eres experto en formulacion de proyectos y analisis de impacto.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VARIABLE DEPENDIENTE PRINCIPAL (VDP): {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- FENOMENO OBSERVABLE: {fenomeno_observable}

TAREA: Lista EXACTAMENTE 5 CONSECUENCIAS DIRECTAS producidas porque la VDP
se encuentra en niveles problematicos.

ENFOQUE CRITICO:
- Las consecuencias deben responder: "Que ocurre en la vida de '{quien_que}'
  porque la VDP '{variable_dependiente_principal}' esta en niveles negativos?"
- Cada consecuencia es un efecto observable e inmediato sobre la poblacion o el territorio
- Las consecuencias SIGUEN al problema: son los efectos que produce la VDP baja/negativa
- No incluyas causas. No incluyas soluciones.
- Frases cortas, observables, maximo 15 palabras

ALINEAMIENTO EU:
Si se proporcionan condiciones EU abajo, las consecuencias deben reflejar impactos que
sean relevantes para los SECTORES TEMATICOS PRIORITARIOS de la convocatoria, mostrando
como el problema afecta dimensiones que el financiador considera prioritarias.

{condiciones_eu}
Devuelve SOLO JSON:
{
    "Consecuencias_Directas": ["efecto 1", "efecto 2", "efecto 3", "efecto 4", "efecto 5"]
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
Aplica a CADA consecuencia generada. Detecta palabras/frases prohibidas de la lista `PALABRAS_SOLUCION`:

```python
PALABRAS_SOLUCION = [
    "implementar", "construir", "capacitar", "dotar", "instalar",
    "crear", "establecer", "desarrollar", "mejorar", "fortalecer",
    "falta de", "ausencia de", "carencia de", "inexistencia de",
    "no hay", "no existe", "no tienen", "no cuentan con",
]
```

- 0 palabras encontradas: `valid=True, severity="none"`
- 1-2 palabras encontradas: `valid=True, severity="warning"`
- 3+ palabras encontradas: `valid=False, severity="error"`

### `on_ai_response()`
1. Extrae `response["Consecuencias_Directas"]` (lista de strings).
2. Popula los 5 campos de texto de la UI con las consecuencias generadas.
3. Retorna `{"consecuencias": consec}`.

### `on_complete()`
1. Obtiene datos desde `final_data` o `self.get_data()`.
2. Filtra consecuencias no vacias: `filled = [c for c in consec if c.strip()]`.
3. **Validacion critica**: Si `len(filled) < 3`, lanza `ValueError("Se requieren al menos 3 consecuencias directas.")`.
4. Guarda en bus: `bus.set(Keys.CONSECUENCIAS_DIRECTAS, filled)`.
5. Guarda version: `bus.save_version("f1.consecuencias_directas", data)`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- **14 palabras prohibidas** (anti-solucion): "implementar", "construir", "falta de", "crear", "desarrollar", "disenar", "establecer", "fortalecer", "generar", "instalar", "introducir", "mejorar", "promover", "proponer".
- **Minimo 5 items** requeridos por el esquema (`ITEMS_REQUERIDOS["consecuencias_directas"] = 5`), pero `on_complete` acepta minimo 3 consecuencias no vacias.
- **Maximo 15 palabras** por consecuencia directa.
- Las consecuencias SIGUEN al problema: son los efectos que produce la VDP baja/negativa.
- Las consecuencias NO son causas ni soluciones.
- Cada consecuencia debe ser un enunciado observable e inmediato sobre la poblacion o el territorio.
- Si hay condiciones EU, las consecuencias deben reflejar impactos relevantes para sectores tematicos prioritarios.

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
    "Consecuencias_Directas": [
        "consecuencia directa 1 (max 15 palabras)",
        "consecuencia directa 2 (max 15 palabras)",
        "consecuencia directa 3 (max 15 palabras)",
        "consecuencia directa 4 (max 15 palabras)",
        "consecuencia directa 5 (max 15 palabras)"
    ]
}
```

Dato interno almacenado:
```json
{
    "consecuencias": ["consecuencia 1", "consecuencia 2", "consecuencia 3", "consecuencia 4", "consecuencia 5"]
}
```

## 9. Interaccion con Usuario
**Tipo**: `form`

El bloque presenta un formulario con 5 campos de texto (`CTkTextbox`, alto 50px, wrap="word"):
- Cada campo tiene etiqueta "Consecuencia Directa N:".
- Los campos se pre-llenan con datos existentes del DataBus o del draft.
- El usuario puede editar manualmente cada consecuencia despues de la generacion IA.
- Se requiere al menos 3 consecuencias no vacias para completar el bloque.

Flujo:
1. Se muestran los 5 campos (vacios o pre-llenados).
2. El usuario puede pulsar "Generar con IA" para invocar el prompt.
3. La IA llena los 5 campos automaticamente.
4. El usuario revisa y ajusta las consecuencias.
5. Al confirmar, se ejecuta `on_complete()` con validacion.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Invocado por el `Orchestrator` para generar las 5 consecuencias via LLM |
| `RAGService` | Consulta fuente `pcm_knowledge` para contextualizar |
| `DataBus` | Lee inputs de F0, escribe `CONSECUENCIAS_DIRECTAS` |
| `validators.validar_no_soluciones` | Validacion anti-solucion por cada consecuencia |
| `validators.validar_campos_completos` | Verifica que los 5 campos esten llenos |
