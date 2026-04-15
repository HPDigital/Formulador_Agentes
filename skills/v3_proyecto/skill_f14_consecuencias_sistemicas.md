---
name: skill-f14-consecuencias-sistemicas
description: >
  Genera 5 consecuencias sistemicas (largo plazo), una por cada consecuencia directa, via IA.
  Usa PROMPT_CONSECUENCIAS_SISTEMICAS con SYSTEM_PROMPT anti-solucion y max 15 palabras.
interaction_type: autonomous
---

# Skill F1.4 — Consecuencias Sistemicas

## 1. Proposito
Para cada una de las 5 consecuencias directas identificadas en F1.3, identificar una consecuencia sistemica (efecto de mediano y largo plazo sobre el sistema social, economico o ambiental). Las consecuencias sistemicas son efectos que se propagan mas alla del impacto inmediato, impactando la sociedad, la economia, el ambiente o las instituciones. Responden a: "Si esta consecuencia directa persiste, que pasa a mediano plazo con el sistema en su conjunto?" Output: lista `CONSECUENCIAS_SISTEMICAS` almacenada en el DataBus.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CONSECUENCIAS_DIRECTAS` (`"datos.f1.consecuencias_directas"`) | `list[str]` | Las 5 consecuencias directas generadas en F1.3 |
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Ubicacion geografica del proyecto |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Poblacion objetivo |
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central |
| `Keys.PROBLEMA_AMPLIADO` (`"datos.f0.problema_ampliado"`) | `str` | Version ampliada del problema |
| `Keys.VDP` (`"datos.f0.variable_dependiente_principal"`) | `str` | Variable dependiente principal |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU formateadas (opcional) |

```python
requires = [Keys.CONSECUENCIAS_DIRECTAS]
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CONSECUENCIAS_SISTEMICAS` (`"datos.f1.consecuencias_sistemicas"`) | `list[str]` | Lista de 5 consecuencias sistemicas, una por cada consecuencia directa |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"consecuencias sistemicas efectos largo plazo PCM {problema}"
```

## 4. Prompt de IA

```
Eres experto en formulacion de proyectos y analisis sistemico.

Datos del caso:
- DONDE: {donde}
- POBLACION: {quien_que}
- PROBLEMA CENTRAL: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VARIABLE DEPENDIENTE PRINCIPAL (VDP): {variable_dependiente_principal}
- CONSECUENCIAS DIRECTAS: {consecuencias_directas}

TAREA: Para CADA consecuencia directa, identifica UNA consecuencia sistemica
(efectos de mediano y largo plazo sobre el sistema social, economico o ambiental).

Las consecuencias sistemicas son:
- Efectos que se propagan mas alla del impacto inmediato
- Impactos sobre la sociedad, la economia, el ambiente o las instituciones
- Responden a: "Si esta consecuencia directa persiste, que pasa a mediano plazo
  con el sistema en su conjunto?"
- Deben ser coherentes con el hecho de que la VDP '{variable_dependiente_principal}'
  esta en niveles problematicos de forma sostenida

ALINEAMIENTO EU:
Si se proporcionan condiciones EU abajo, las consecuencias sistemicas deben evidenciar
impactos de largo plazo relevantes para los SECTORES TEMATICOS PRIORITARIOS y las
prioridades transversales de la convocatoria (ej: equidad de genero, sostenibilidad
ambiental, gobernanza), reforzando la justificacion de por que el financiador deberia
invertir en resolver este problema.

{condiciones_eu}
Devuelve SOLO JSON con exactamente 5 elementos:
{
    "Consecuencias_Sistemicas": [
        {"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "efecto sistemico de mediano plazo"},
        {"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."},
        {"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."},
        {"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."},
        {"Consecuencia_Directa": "...", "Consecuencia_Sistemica": "..."}
    ]
}
```

Placeholders del prompt:
- `{donde}` <- `bus.get(Keys.DONDE)`
- `{quien_que}` <- `bus.get(Keys.QUIEN_QUE)`
- `{problema}` <- `bus.get(Keys.PROBLEMA)`
- `{problema_ampliado}` <- `bus.get(Keys.PROBLEMA_AMPLIADO)`
- `{variable_dependiente_principal}` <- `bus.get(Keys.VDP)`
- `{consecuencias_directas}` <- `json.dumps(bus.get(Keys.CONSECUENCIAS_DIRECTAS), ensure_ascii=False)`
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
Aplica a CADA consecuencia sistemica generada. Detecta palabras/frases prohibidas de la lista `PALABRAS_SOLUCION`:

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
1. Extrae `response["Consecuencias_Sistemicas"]` (lista de dicts).
2. Para cada item, extrae `item["Consecuencia_Sistemica"]` si es dict, o convierte a str.
3. Popula los campos de texto de la UI.
4. Retorna `{"consec_s": consec_s}`.

### `on_complete()`
1. Obtiene datos desde `final_data` o `self.get_data()`.
2. Filtra consecuencias no vacias: `filled = [c for c in consec_s if c.strip()]`.
3. **Validacion critica**: Si `len(filled) < 3`, lanza `ValueError("Se requieren al menos 3 consecuencias sistemicas.")`.
4. Guarda en bus: `bus.set(Keys.CONSECUENCIAS_SISTEMICAS, filled)`.
5. Guarda version: `bus.save_version("f1.consecuencias_sistemicas", data)`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- **14 palabras prohibidas** (anti-solucion): "implementar", "construir", "falta de", "crear", "desarrollar", "disenar", "establecer", "fortalecer", "generar", "instalar", "introducir", "mejorar", "promover", "proponer".
- **Minimo 5 items** requeridos por el esquema (`ITEMS_REQUERIDOS["consecuencias_sistemicas"] = 5`), pero `on_complete` acepta minimo 3 consecuencias no vacias.
- **Maximo 15 palabras** por consecuencia sistemica.
- Relacion 1:1 con consecuencias directas: cada consecuencia sistemica corresponde a exactamente una consecuencia directa.
- Las consecuencias sistemicas son efectos de MEDIANO Y LARGO PLAZO: impactos sobre sociedad, economia, ambiente o instituciones.
- No son soluciones ni causas.
- Deben ser coherentes con la VDP en niveles problematicos de forma sostenida.
- Si hay condiciones EU, deben evidenciar impactos relevantes para sectores tematicos prioritarios y prioridades transversales (equidad de genero, sostenibilidad ambiental, gobernanza).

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
    "Consecuencias_Sistemicas": [
        {
            "Consecuencia_Directa": "texto de la consecuencia directa 1",
            "Consecuencia_Sistemica": "efecto sistemico de mediano plazo (max 15 palabras)"
        },
        {
            "Consecuencia_Directa": "texto de la consecuencia directa 2",
            "Consecuencia_Sistemica": "efecto sistemico (max 15 palabras)"
        },
        {
            "Consecuencia_Directa": "texto de la consecuencia directa 3",
            "Consecuencia_Sistemica": "efecto sistemico (max 15 palabras)"
        },
        {
            "Consecuencia_Directa": "texto de la consecuencia directa 4",
            "Consecuencia_Sistemica": "efecto sistemico (max 15 palabras)"
        },
        {
            "Consecuencia_Directa": "texto de la consecuencia directa 5",
            "Consecuencia_Sistemica": "efecto sistemico (max 15 palabras)"
        }
    ]
}
```

Dato interno almacenado:
```json
{
    "consec_s": ["consecuencia sistemica 1", "consecuencia sistemica 2", "consecuencia sistemica 3", "consecuencia sistemica 4", "consecuencia sistemica 5"]
}
```

## 9. Interaccion con Usuario
**Tipo**: `form`

El bloque presenta un formulario dinamico basado en las consecuencias directas de F1.3:
- Para cada consecuencia directa se muestra su texto como encabezado (`CD1: {consecuencia directa}`).
- Debajo, un campo de texto (`CTkTextbox`, alto 50px, wrap="word") para la consecuencia sistemica correspondiente.
- Los campos se pre-llenan con datos existentes del DataBus o del draft.
- El usuario puede editar manualmente cada consecuencia sistemica despues de la generacion IA.

Flujo:
1. Se cargan las consecuencias directas del DataBus y se muestran como etiquetas.
2. Se muestran los campos de consecuencia sistemica (vacios o pre-llenados).
3. El usuario pulsa "Generar con IA" para invocar el prompt.
4. La IA llena los campos automaticamente con pares Consecuencia_Directa/Consecuencia_Sistemica.
5. El usuario revisa y ajusta.
6. Al confirmar, se ejecuta `on_complete()` con validacion.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Invocado por el `Orchestrator` para generar las 5 consecuencias sistemicas via LLM |
| `RAGService` | Consulta fuente `pcm_knowledge` para contextualizar |
| `DataBus` | Lee `CONSECUENCIAS_DIRECTAS` de F1.3 y datos de F0, escribe `CONSECUENCIAS_SISTEMICAS` |
| `validators.validar_no_soluciones` | Validacion anti-solucion por cada consecuencia |
| `validators.validar_campos_completos` | Verifica que los 5 campos esten llenos |
