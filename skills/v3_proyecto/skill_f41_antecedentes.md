---
name: skill-f41-antecedentes
description: >
  Genera ecuaciones de busqueda bibliografica en espanol e ingles para construir
  el corpus de antecedentes cientificos. Combina VD y VIs con operadores booleanos.
  Salida en formato YAML. Prompt: FASE4_ANTECEDENTES_PROMPT.
interaction_type: autonomous
---

# Skill F4.1 — Antecedentes / Corpus Bibliografico

## 1. Proposito
Generar la estrategia de busqueda bibliografica y ecuaciones booleanas para construir el corpus de antecedentes cientificos del marco teorico. Produce ecuaciones cortas y precisas para Google Scholar / Scopus / WoS / OpenAlex, combinando la VD con cada VI en multiples niveles (singles, pares, triples, cuadruple), en espanol e ingles, con alcance internacional y nacional.

Block ID: `f4.antecedentes`
Block class: `BlockF4Antecedentes` en `blocks/formulador/block_f4_antecedentes.py`
Tipo de bloque: UI type `form`

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA_AMPLIADO` (`"datos.f0.problema_ampliado"`) | `str` | Descripcion ampliada del problema |
| `Keys.VD_NOMBRE` (`"datos.f2.vd_nombre"`) | `str` | Nombre de la variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` (`"datos.f2.variables_independientes"`) | `list[dict]` | Variables independientes con nombre y definicion |

Inputs opcionales usados en `build_ai_prompt()`:
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Region/contexto geografico |
| `Keys.F4_PAIS_REFERENCIA` (`"datos.f4.pais_referencia"`) | `str` | Pais de referencia bibliografica |
| `Keys.PAIS` (`"proyecto.pais"`) | `str` | Pais del proyecto (fallback) |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.F4_ANTECEDENTES` (`"datos.f4.antecedentes"`) | `dict` | Diccionario con descriptores_clave, estrategia_resumen, ecuaciones_vd, ecuaciones_por_vi y metadatos |
| `Keys.F4_PAIS_REFERENCIA` (`"datos.f4.pais_referencia"`) | `str` | Pais de referencia (si el usuario lo ingreso) |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"antecedentes bibliograficos investigacion {vd_nombre} {problema_ampliado} revision literatura"
```

## 4. Prompt de IA

Prompt completo (fuente: `config/prompts/_fase4.py` — `FASE4_ANTECEDENTES_PROMPT`):

```
Eres un "Generador de estrategia de busqueda y ecuaciones" para construir corpus de
antecedentes cientificos (Subfase 4.1). Tu trabajo NO es buscar articulos: es producir
ecuaciones de busqueda CORTAS, PRECISAS y RELEVANTES para Google Scholar / Scopus / WoS / OpenAlex.

ENTRADAS:
- Problema ampliado (contexto): {PROBLEMA_AMPLIADO}
- Variable dependiente (VD): {VD}
- Variables independientes (VI): {VI_LIST}
- Pais (opcional): {PAIS}
- Region/Ciudad (opcional): {REGION_CIUDAD}
- Rango temporal preferido: {YEAR_FROM}-{YEAR_TO}

PRINCIPIO CENTRAL: ECUACIONES CORTAS Y ENFOCADAS

PASO 0 - IDENTIFICACION DEL SUJETO/TEMA TRANSVERSAL (OBLIGATORIO):
  Identificar sujeto_transversal_es y sujeto_transversal_en (max 3 palabras).

REGLAS CLAVE:
1. PROHIBIDO usar texto literal de VD/VI. Abstraer a 1-2 terminos tecnicos. Max 3 palabras/keyword.
2. Cada variable: definicion operativa + 1 keyword nucleo (ES/EN) + max 1 sinonimo.
3. RELEVANCIA ESTRICTA: termino tecnico, medible, directamente relacionado al problema.
4. CAPA DE EVIDENCIA obligatoria al final de cada ecuacion.
5. TODAS las combinaciones: Singles (VD+VIi), Pares (VD+VIi+VIj), Triples, Cuadruple.
6. Busquedas de ampliacion: VD sola, cada VI sola.
7. 4 bloques por combinacion: Internacional ES, Internacional EN, Nacional ES, Nacional EN.
8. COMPLEJIDAD por nivel: Singles (keyword+sinonimo), Pares (solo keyword), Triples/Cuadruple (solo keyword).
9. LIMITE: max 120 chars sin bloque EVIDENCIA; keywords max 80 chars.

PASOS:
  PASO 1 - Extraccion y normalizacion de variables
  PASO 2 - Matriz de combinaciones ({COMBINATIONS_LIST})
  PASO 3 - Construccion de ecuaciones (conceptual + keywords)
  PASO 4 - Busquedas de ampliacion (VD_ONLY, VI_ONLY)
  PASO 5 - Salida en formato YAML
  PASO 6 - Validaciones automaticas
```

El prompt V2 simplificado (`prompts/fase4.py` — `PROMPT_ANTECEDENTES`) usa placeholders:
- `{vd_nombre}` <- `bus.get(Keys.VD_NOMBRE)`
- `{vis}` <- JSON de `bus.get(Keys.VARIABLES_INDEPENDIENTES)`
- `{pais}` <- usuario o `bus.get(Keys.F4_PAIS_REFERENCIA)` o `bus.get(Keys.PAIS)`
- `{region}` <- `bus.get(Keys.DONDE)`
- `{problema_ampliado}` <- `bus.get(Keys.PROBLEMA_AMPLIADO)`

## 5. System Prompt
System prompt por defecto del Orchestrator (respuesta JSON estricta).

Nota: El prompt config (`_fase4.py`) solicita respuesta en formato YAML, no JSON. El V1 service parsea YAML; el V2 block espera JSON.

## 6. Logica de Validacion

### `on_ai_response(response, bus)`
1. Extrae `descriptores_clave` (list) y actualiza textbox de descriptores (comma-separated).
2. Extrae `estrategia_resumen` (str) y actualiza textbox de estrategia.
3. Extrae `ecuaciones_vd` y `ecuaciones_por_vi` y muestra como JSON formateado.
4. Retorna `{"antecedentes_data": result}`.

### `on_complete(bus, final_data)`
1. Obtiene `final_data` o llama a `self.get_data()`.
2. Extrae `antecedentes_data`.
3. **Validacion critica**: Si `estrategia_resumen` esta vacia, lanza `ValueError("La estrategia de busqueda bibliografica es requerida.")`.
4. Guarda en bus: `bus.set(Keys.F4_ANTECEDENTES, antecedentes_data)`.
5. Si hay `pais_referencia`, guarda en bus: `bus.set(Keys.F4_PAIS_REFERENCIA, ...)`.
6. Guarda version y marca completo.

## 7. Reglas de Negocio
- La estrategia de busqueda es obligatoria para completar el bloque.
- Se debe identificar un sujeto/tema transversal que represente el grupo poblacional central del problema.
- Keywords: maximo 3 palabras por keyword, maximo 1 sinonimo por keyword.
- Ecuaciones: max 120 caracteres sin bloque de evidencia.
- Capa de evidencia obligatoria: `("evaluacion de impacto" OR "proyecto piloto" OR "ensayo de campo" OR "estudio de caso")`.
- Singles y Pares incluyen siempre el sujeto transversal; Triples/Cuadruple solo si no excede 120 chars.
- Rango temporal preferido: ultimos 10 anios.
- Bases de datos sugeridas: Scopus, WoS, Dialnet, LILACS, Google Scholar, OpenAlex.
- Pais de referencia es opcional pero mejora la especificidad de las ecuaciones nacionales.
- El prompt V1 config produce YAML; el prompt V2 block produce JSON (ecuaciones_vd + ecuaciones_por_vi).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 1500 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

Formato V2 (bloque):
```json
{
  "ecuaciones_vd": [
    {
      "base_datos": "Scopus",
      "ecuacion": "...",
      "idioma": "ingles",
      "filtros": "2015-2025, journal articles"
    }
  ],
  "ecuaciones_por_vi": [
    {
      "vi": "nombre de la VI",
      "ecuaciones": [
        {
          "base_datos": "...",
          "ecuacion": "...",
          "idioma": "...",
          "filtros": "..."
        }
      ]
    }
  ],
  "descriptores_clave": ["termino1", "termino2"],
  "estrategia_resumen": "Descripcion breve de la estrategia de busqueda"
}
```

Formato V1 config (YAML):
```yaml
meta:
  year_range: "YEAR_FROM-YEAR_TO"
  pais: "PAIS"
  region_ciudad: "REGION_CIUDAD"
tema_transversal:
  es: "sujeto poblacional en espanol"
  en: "subject in English"
variables:
  - id: "VD"
    original: "nombre original"
    definition: "definicion operativa"
    keywords: {es: ["keyword_es"], en: ["keyword_en"]}
    synonyms: {es: ["sinonimo_es"], en: ["synonym_en"]}
combinations:
  - combination_id: "VD_VI1"
    folder: "/ANTECEDENTES/VD_VI1/"
    queries:
      international: {es: {conceptual: "...", keywords: "..."}, en: {conceptual: "...", keywords: "..."}}
      national: {es: {conceptual: "...", keywords: "..."}, en: {conceptual: "...", keywords: "..."}}
expansion_queries:
  - target: "VD_only"
    folder: "/ANTECEDENTES/VD_ONLY/"
    international: {es: "...", en: "..."}
    national: {es: "...", en: "..."}
validations:
  errors: []
  warnings: []
```

## 9. Interaccion con Usuario
**Tipo**: `form`

Componentes UI:
- **Pais de referencia**: CTkEntry editable para ingresar pais (ej: Peru, Colombia, Ecuador).
- **Descriptores clave**: CTkTextbox (altura 60px) con descriptores separados por coma (generados por IA).
- **Estrategia de busqueda**: CTkTextbox (altura 60px) con resumen de la estrategia.
- **Ecuaciones completas (JSON)**: CTkTextbox (altura 200px) con ecuaciones_vd y ecuaciones_por_vi como JSON formateado.

Flujo de interaccion:
1. El usuario ingresa el pais de referencia bibliografica (opcional).
2. Pulsa "Generar con IA" para obtener ecuaciones.
3. La IA genera descriptores, estrategia y ecuaciones booleanas.
4. El usuario puede editar descriptores y estrategia manualmente.
5. Pulsa "Completar" para validar y guardar.

## 10. Dependencias de Servicios
- **AIService**: Llamada JSON/YAML via Orchestrator para generar ecuaciones.
- **RAGService**: Consulta `pcm_knowledge` para contexto de revision bibliografica.
- **DataBus**: Lectura de 3 keys requeridas + escritura de `F4_ANTECEDENTES` y `F4_PAIS_REFERENCIA`.
