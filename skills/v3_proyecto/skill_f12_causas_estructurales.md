---
name: skill-f12-causas-estructurales
description: >
  Genera 5 causas estructurales (de fondo), una por cada causa directa, via IA.
  Usa PROMPT_CAUSAS_ESTRUCTURALES con SYSTEM_PROMPT anti-solucion y max 15 palabras.
interaction_type: autonomous
---

# Skill F1.2 — Causas Estructurales

## 1. Proposito
Para cada una de las 5 causas directas identificadas en F1.1, identificar una causa estructural (de fondo) que la origina. Las causas estructurales son factores de largo plazo: problemas de gobernanza, politicas, capacidades institucionales, normas sociales y condiciones estructurales del territorio. Explican por que persisten las causas directas que mantienen la VDP en niveles problematicos. Output: lista `CAUSAS_ESTRUCTURALES` almacenada en el DataBus.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CAUSAS_DIRECTAS` (`"datos.f1.causas_directas"`) | `list[str]` | Las 5 causas directas generadas en F1.1 |
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Ubicacion geografica del proyecto |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Poblacion objetivo |
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central |
| `Keys.PROBLEMA_AMPLIADO` (`"datos.f0.problema_ampliado"`) | `str` | Version ampliada del problema |
| `Keys.VDP` (`"datos.f0.variable_dependiente_principal"`) | `str` | Variable dependiente principal |
| `Keys.UNIDAD_MEDIDA` (`"datos.f0.unidad_medida"`) | `str` | Unidad de medida de la VDP |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU formateadas (opcional) |

```python
requires = [Keys.CAUSAS_DIRECTAS]
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CAUSAS_ESTRUCTURALES` (`"datos.f1.causas_estructurales"`) | `list[str]` | Lista de 5 causas estructurales, una por cada causa directa |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"causas estructurales arbol problemas PCM {problema}"
```

## 4. Prompt de IA

```
Eres experto en formulacion de proyectos y analisis causal.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VARIABLE DEPENDIENTE PRINCIPAL (VDP): {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- CAUSAS DIRECTAS: {causas_directas}

TAREA: Para CADA causa directa, identifica UNA causa estructural (de fondo) que la origina.

Las causas estructurales son:
- Factores de largo plazo que generan y perpetuan las causas directas
- Problemas de gobernanza, politicas, capacidades institucionales, normas sociales,
  condiciones estructurales del territorio
- Explican POR QUE persisten las causas directas que mantienen la VDP en niveles problematicos
- Sin soluciones. Sin verbos de accion.

ALINEAMIENTO EU:
Si se proporcionan condiciones EU abajo, las causas estructurales deben reflejar barreras
de fondo que sean coherentes con los SECTORES TEMATICOS PRIORITARIOS y las prioridades
transversales de la convocatoria, de modo que la intervencion propuesta pueda justificarse
dentro del marco tematico del financiador.

{condiciones_eu}
Devuelve SOLO JSON con exactamente 5 elementos (uno por causa directa):
{
    "Causas_Estructurales": [
        {"Causa_Directa": "...", "Causa_Estructural": "factor estructural que origina esta causa"},
        {"Causa_Directa": "...", "Causa_Estructural": "..."},
        {"Causa_Directa": "...", "Causa_Estructural": "..."},
        {"Causa_Directa": "...", "Causa_Estructural": "..."},
        {"Causa_Directa": "...", "Causa_Estructural": "..."}
    ]
}
```

Placeholders del prompt:
- `{donde}` <- `bus.get(Keys.DONDE)`
- `{quien_que}` <- `bus.get(Keys.QUIEN_QUE)`
- `{problema}` <- `bus.get(Keys.PROBLEMA)`
- `{problema_ampliado}` <- `bus.get(Keys.PROBLEMA_AMPLIADO)`
- `{variable_dependiente_principal}` <- `bus.get(Keys.VDP)`
- `{unidad_medida}` <- `bus.get(Keys.UNIDAD_MEDIDA)`
- `{causas_directas}` <- `json.dumps(bus.get(Keys.CAUSAS_DIRECTAS), ensure_ascii=False)`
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
Aplica a CADA causa estructural generada. Detecta palabras/frases prohibidas de la lista `PALABRAS_SOLUCION`:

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
1. Extrae `response["Causas_Estructurales"]` (lista de dicts).
2. Para cada item, extrae `item["Causa_Estructural"]` si es dict, o convierte a str.
3. Popula los campos de texto de la UI.
4. Retorna `{"causas_e": causas_e}`.

### `on_complete()`
1. Obtiene datos desde `final_data` o `self.get_data()`.
2. Filtra causas no vacias: `filled = [c for c in causas_e if c.strip()]`.
3. **Validacion critica**: Si `len(filled) < 3`, lanza `ValueError("Se requieren al menos 3 causas estructurales.")`.
4. Guarda en bus: `bus.set(Keys.CAUSAS_ESTRUCTURALES, filled)`.
5. Guarda version: `bus.save_version("f1.causas_estructurales", data)`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- **14 palabras prohibidas** (anti-solucion): "implementar", "construir", "falta de", "crear", "desarrollar", "disenar", "establecer", "fortalecer", "generar", "instalar", "introducir", "mejorar", "promover", "proponer".
- **Minimo 5 items** requeridos por el esquema (`ITEMS_REQUERIDOS["causas_estructurales"] = 5`), pero `on_complete` acepta minimo 3 causas no vacias.
- **Maximo 15 palabras** por causa estructural.
- Relacion 1:1 con causas directas: cada causa estructural corresponde a exactamente una causa directa.
- Las causas estructurales son factores de LARGO PLAZO: gobernanza, politicas, capacidades institucionales, normas sociales.
- No son soluciones ni consecuencias.
- Si hay condiciones EU, deben reflejar barreras de fondo coherentes con sectores tematicos prioritarios.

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
    "Causas_Estructurales": [
        {
            "Causa_Directa": "texto de la causa directa 1",
            "Causa_Estructural": "factor estructural que origina esta causa (max 15 palabras)"
        },
        {
            "Causa_Directa": "texto de la causa directa 2",
            "Causa_Estructural": "factor estructural (max 15 palabras)"
        },
        {
            "Causa_Directa": "texto de la causa directa 3",
            "Causa_Estructural": "factor estructural (max 15 palabras)"
        },
        {
            "Causa_Directa": "texto de la causa directa 4",
            "Causa_Estructural": "factor estructural (max 15 palabras)"
        },
        {
            "Causa_Directa": "texto de la causa directa 5",
            "Causa_Estructural": "factor estructural (max 15 palabras)"
        }
    ]
}
```

Dato interno almacenado:
```json
{
    "causas_e": ["causa estructural 1", "causa estructural 2", "causa estructural 3", "causa estructural 4", "causa estructural 5"]
}
```

## 9. Interaccion con Usuario
**Tipo**: `form`

El bloque presenta un formulario dinamico basado en las causas directas de F1.1:
- Para cada causa directa se muestra su texto como encabezado (`CD1: {causa directa}`).
- Debajo, un campo de texto (`CTkTextbox`, alto 50px, wrap="word") para la causa estructural correspondiente.
- Los campos se pre-llenan con datos existentes del DataBus o del draft.
- El usuario puede editar manualmente cada causa estructural despues de la generacion IA.

Flujo:
1. Se cargan las causas directas del DataBus y se muestran como etiquetas.
2. Se muestran los campos de causa estructural (vacios o pre-llenados).
3. El usuario pulsa "Generar con IA" para invocar el prompt.
4. La IA llena los campos automaticamente con pares Causa_Directa/Causa_Estructural.
5. El usuario revisa y ajusta.
6. Al confirmar, se ejecuta `on_complete()` con validacion.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Invocado por el `Orchestrator` para generar las 5 causas estructurales via LLM |
| `RAGService` | Consulta fuente `pcm_knowledge` para contextualizar |
| `DataBus` | Lee `CAUSAS_DIRECTAS` de F1.1 y datos de F0, escribe `CAUSAS_ESTRUCTURALES` |
| `validators.validar_no_soluciones` | Validacion anti-solucion por cada causa |
| `validators.validar_campos_completos` | Verifica que los 5 campos esten llenos |
