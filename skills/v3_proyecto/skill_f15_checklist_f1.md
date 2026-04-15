---
name: skill-f15-checklist-f1
description: >
  Valida coherencia del arbol de problemas completo (5 criterios Si/No) via IA.
  Gate de acceso a Fase 2. Usa PROMPT_CHECKLIST para verificar calidad del arbol.
interaction_type: confirmation_required
---

# Skill F1.5 — Checklist de Calidad F1

## 1. Proposito
Validar la coherencia integral del arbol de problemas construido en F1.1-F1.4 mediante 5 criterios de calidad evaluados como Si/No por la IA. Verifica que el problema no contenga soluciones implicitas, que las causas sean realmente causas, que las consecuencias sean efectos reales, que haya coherencia entre ubicacion y poblacion, y que los enunciados sean observables y medibles. Este bloque funciona como gate de acceso a Fase 2: solo si el checklist se completa satisfactoriamente se puede avanzar. Output: diccionario `CHECKLIST_F1` almacenado en el DataBus.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central formulado en F0 |
| `Keys.CAUSAS_DIRECTAS` (`"datos.f1.causas_directas"`) | `list[str]` | Las 5 causas directas de F1.1 |
| `Keys.CAUSAS_ESTRUCTURALES` (`"datos.f1.causas_estructurales"`) | `list[str]` | Las 5 causas estructurales de F1.2 |
| `Keys.CONSECUENCIAS_DIRECTAS` (`"datos.f1.consecuencias_directas"`) | `list[str]` | Las 5 consecuencias directas de F1.3 |
| `Keys.CONSECUENCIAS_SISTEMICAS` (`"datos.f1.consecuencias_sistemicas"`) | `list[str]` | Las 5 consecuencias sistemicas de F1.4 |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU formateadas (opcional) |

```python
requires = [
    Keys.PROBLEMA,
    Keys.CAUSAS_DIRECTAS,
    Keys.CAUSAS_ESTRUCTURALES,
    Keys.CONSECUENCIAS_DIRECTAS,
    Keys.CONSECUENCIAS_SISTEMICAS,
]
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.CHECKLIST_F1` (`"datos.f1.checklist"`) | `dict` | Diccionario con 5 criterios Si/No y observaciones |

## 3. Fuentes RAG
```python
rag_sources = []
```

`build_rag_query()` retorna cadena vacia. Este bloque no utiliza RAG.

## 4. Prompt de IA

```
Valida coherencia del arbol de problemas y su alineamiento con la convocatoria EU:
- PROBLEMA: {problema}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}
- CONSECUENCIAS DIRECTAS: {consecuencias_directas}
- CONSECUENCIAS SISTEMICAS: {consecuencias_sistemicas}

Verifica tambien si el arbol esta alineado con los sectores tematicos prioritarios
y prioridades transversales del financiador (si se proporcionan condiciones EU abajo).

{condiciones_eu}
Devuelve SOLO JSON:
{
    "Checklist_Arbol": {
        "Problema_sin_soluciones": "Si/No",
        "Causas_son_causas": "Si/No",
        "Consecuencias_son_consecuencias": "Si/No",
        "Consistencia_donde_poblacion": "Si/No",
        "Enunciados_observables_medibles": "Si/No"
    }
}
```

Placeholders del prompt:
- `{problema}` <- `bus.get(Keys.PROBLEMA)`
- `{causas_directas}` <- `json.dumps(bus.get(Keys.CAUSAS_DIRECTAS), ensure_ascii=False)`
- `{causas_estructurales}` <- `json.dumps(bus.get(Keys.CAUSAS_ESTRUCTURALES), ensure_ascii=False)`
- `{consecuencias_directas}` <- `json.dumps(bus.get(Keys.CONSECUENCIAS_DIRECTAS), ensure_ascii=False)`
- `{consecuencias_sistemicas}` <- `json.dumps(bus.get(Keys.CONSECUENCIAS_SISTEMICAS), ensure_ascii=False)`
- `{condiciones_eu}` <- `bus.get(Keys.EU_CONDICIONES_FORMATEADAS)`

Nota: Las listas se convierten a string JSON con `json.dumps(val, ensure_ascii=False)` via la funcion auxiliar `_to_str()`.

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

### 5 Criterios de Calidad
Definidos como constante `CRITERIA` en la clase:

| Key | Descripcion |
|-----|-------------|
| `Problema_sin_soluciones` | El problema no contiene soluciones implicitas |
| `Causas_son_causas` | Las causas son realmente causas (no soluciones ni consecuencias) |
| `Consecuencias_son_consecuencias` | Las consecuencias son efectos reales del problema |
| `Consistencia_donde_poblacion` | Coherencia entre ubicacion y poblacion objetivo |
| `Enunciados_observables_medibles` | Los enunciados son observables y medibles |

### `on_ai_response()`
1. Extrae `response["Checklist_Arbol"]` (diccionario).
2. Para cada criterio definido en `self._checks`, actualiza el `StringVar` con el valor recibido ("Si" o "No").
3. Retorna `{"checklist": checklist_data}`.

### `on_complete()`
1. Obtiene datos desde `final_data` o `self.get_data()`.
2. Extrae `checklist = data["checklist"]`.
3. **Validacion critica**: Si `not checklist` (diccionario vacio), lanza `ValueError("Debe ejecutar la validacion del checklist antes de continuar.")`.
4. Guarda en bus: `bus.set(Keys.CHECKLIST_F1, checklist)`.
5. Guarda version: `bus.save_version("f1.checklist", data)`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- **14 palabras prohibidas** (anti-solucion) usadas como criterio de evaluacion: "implementar", "construir", "falta de", "crear", "desarrollar", "disenar", "establecer", "fortalecer", "generar", "instalar", "introducir", "mejorar", "promover", "proponer".
- Los 5 criterios deben evaluarse como "Si" o "No".
- Este bloque es el **gate de acceso a Fase 2**: si el checklist no se completa, no se puede avanzar a la fase de soluciones.
- El checklist NO bloquea si hay criterios con "No": el usuario decide si corregir o continuar. La responsabilidad de correccion recae en el usuario.
- El checklist verifica alineamiento EU si se proporcionan condiciones de convocatoria.
- El bloque requiere que los 4 bloques anteriores (F1.1-F1.4) esten completados antes de ejecutarse.
- El campo "observaciones" permite texto libre adicional sobre la calidad del arbol.

## 8. Esquema JSON de Respuesta

```json
{
    "Checklist_Arbol": {
        "Problema_sin_soluciones": "Si",
        "Causas_son_causas": "Si",
        "Consecuencias_son_consecuencias": "Si",
        "Consistencia_donde_poblacion": "Si",
        "Enunciados_observables_medibles": "No"
    }
}
```

Dato interno almacenado:
```json
{
    "checklist": {
        "Problema_sin_soluciones": "Si",
        "Causas_son_causas": "Si",
        "Consecuencias_son_consecuencias": "Si",
        "Consistencia_donde_poblacion": "Si",
        "Enunciados_observables_medibles": "No",
        "observaciones": "texto libre del usuario o vacio"
    }
}
```

## 9. Interaccion con Usuario
**Tipo**: `form`

El bloque presenta un formulario de validacion con 5 criterios y un campo de observaciones:
- Para cada criterio se muestra su descripcion en texto y el resultado ("Si"/"No") con fuente en negrita y color accent.
- Cada criterio se presenta en una fila horizontal: etiqueta a la izquierda, resultado a la derecha.
- Al final, un campo de texto (`CTkTextbox`, alto 80px, wrap="word") para observaciones opcionales.
- Los valores se pre-llenan con datos existentes del DataBus o del draft.

Flujo:
1. Se muestran los 5 criterios (vacios o pre-llenados).
2. El usuario pulsa "Generar con IA" para ejecutar la validacion automatica.
3. La IA evalua cada criterio y asigna "Si" o "No".
4. El usuario revisa los resultados y puede agregar observaciones.
5. Si hay criterios con "No", el usuario decide si volver a corregir F1.1-F1.4 o continuar.
6. Al confirmar, se ejecuta `on_complete()` y se habilita el acceso a Fase 2.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Invocado por el `Orchestrator` para evaluar los 5 criterios via LLM |
| `RAGService` | No utilizado (rag_sources vacio) |
| `DataBus` | Lee todos los outputs de F1.1-F1.4 y el problema de F0, escribe `CHECKLIST_F1` |
| Bloques previos | Requiere completitud de F1.1 (causas directas), F1.2 (causas estructurales), F1.3 (consecuencias directas), F1.4 (consecuencias sistemicas) |
