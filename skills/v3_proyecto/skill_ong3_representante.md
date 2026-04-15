---
name: skill-ong3-representante
description: >
  Extrae datos del representante legal de la ONG desde documentos fuente via IA.
  Formulario con 11 campos (nombre, cedula, cargo, email, telefono, poder notarial, etc.).
  Comparte prompt con ONG.2 pero procesa solo la seccion "representante".
interaction_type: confirmation_required
---

# Skill ONG.3 — Representante Legal

## 1. Proposito
Capturar datos del representante legal de la ONG (nombre, cedula, cargo, email, telefono).
Auto-relleno desde ONG.1 via LLM. Output: `ONG_REPRESENTANTE`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.ONG_FUENTE_TEXTO` (`"datos.ong.fuente_texto"`) | `str` | Texto serializado de documentos institucionales de la ONG (output de ONG.1). |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.ONG_REPRESENTANTE` (`"datos.ong.representante"`) | `dict` | Diccionario plano con 11 campos del representante legal de la ONG. |

## 3. Fuentes RAG
```python
rag_sources: list[str] = []
```

`build_rag_query()` retorna cadena vacia. Este bloque no usa RAG.

A diferencia de ONG.2, este bloque NO pasa rag_context al prompt (hardcodeado como `""`).

## 4. Prompt de IA
```
Se te proporciona un TEXTO fuente que contiene informacion sobre una ONG boliviana
y/o su representante legal. Tu tarea es EXTRAER toda la informacion relevante
y devolverla como JSON estructurado.

TEXTO FUENTE:
---
{texto_fuente}
---



Extrae la informacion y devuelve SOLO un JSON valido con esta estructura exacta.
Si un campo no se encuentra en el texto, pon "" (cadena vacia). NO inventes datos.

{
  "ong": {
    "razon_social": "",
    "siglas": "",
    "nit": "",
    "tipo_entidad": "",
    "fecha_constitucion": "",
    "personeria_juridica": "",
    "domicilio_legal": "",
    "ciudad": "",
    "departamento": "",
    "telefono": "",
    "email": "",
    "web": "",
    "mision": "",
    "vision": "",
    "sector_actividad": "",
    "ambito_geografico": "",
    "anio_inicio_actividades": "",
    "registro_ong_vipfe": "",
    "cuenta_bancaria_entidad": "",
    "experiencia_cooperacion": ""
  },
  "representante": {
    "nombre_completo": "",
    "cargo": "",
    "ci": "",
    "ci_expedido": "",
    "nacionalidad": "",
    "profesion": "",
    "domicilio": "",
    "telefono": "",
    "email": "",
    "poder_notarial": "",
    "fecha_nombramiento": ""
  }
}

Responde SOLO con JSON valido. Sin texto adicional.
```

**Nota**: Comparte el mismo prompt (`ONG_DATOS_PROMPT`) que ONG.2. La IA retorna ambas secciones, pero ONG.3 solo procesa la seccion `"representante"`. El `rag_context` se pasa como cadena vacia (sin contexto RAG).

Placeholders:
- `{texto_fuente}` — Contenido completo de `Keys.ONG_FUENTE_TEXTO`.
- `{rag_context}` — Siempre vacio (`""`) en este bloque.

## 5. System Prompt
```
Eres un asistente experto en cooperacion internacional (UE / EuropeAid).
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae seccion `"representante"` del response: `ai_rep = response.get("representante", response)` (si no tiene clave "representante", usa el response completo como fallback).
2. Obtiene datos existentes del bus (`Keys.ONG_REPRESENTANTE`), parseando JSON si es string.
3. Ejecuta `merge_ai_data(existing, ai_rep)` — solo rellena campos vacios (no sobreescribe).
4. Actualiza formulario UI si esta disponible.
5. Retorna el dict mergeado.

### `on_complete()`
1. Obtiene datos del formulario o `final_data`.
2. **Validacion critica**: Si `nombre_completo` esta vacio, lanza `ValueError("El nombre del representante legal es requerido.")`.
3. Guarda en bus: `bus.set(Keys.ONG_REPRESENTANTE, data)`.
4. Guarda version y marca completo.

## 7. Reglas de Negocio
- La IA solo rellena campos vacios; nunca sobreescribe datos ingresados por el usuario.
- Campo obligatorio: `nombre_completo` (unico campo requerido para completar el bloque).
- 11 campos del representante legal: nombre_completo, cargo, ci, ci_expedido, nacionalidad, profesion, domicilio, telefono, email, poder_notarial, fecha_nombramiento.
- El prompt compartido con ONG.2 solicita tanto datos ONG como representante legal; ONG.3 solo procesa la seccion "representante".
- El bloque soporta carga de drafts previos (detecta por presencia de clave `nombre_completo`).
- Todos los campos son de tipo `text` (no hay textareas).

## 8. Esquema JSON de Respuesta
La IA retorna el JSON completo (ong + representante), pero ONG.3 solo extrae la seccion `"representante"`:

```json
{
  "ong": {
    "...": "(ignorado por ONG.3, procesado por ONG.2)"
  },
  "representante": {
    "nombre_completo": "string (REQUERIDO)",
    "cargo": "string (Director/a Ejecutivo/a, Presidente/a...)",
    "ci": "string (Carnet de Identidad)",
    "ci_expedido": "string (departamento de expedicion)",
    "nacionalidad": "string (Ej: Boliviana)",
    "profesion": "string (titulo profesional)",
    "domicilio": "string (domicilio personal)",
    "telefono": "string (+591 ...)",
    "email": "string (correo@ejemplo.com)",
    "poder_notarial": "string (Ej: Testimonio 234/2023 de 15/03/2023)",
    "fecha_nombramiento": "string (DD/MM/AAAA)"
  }
}
```

## 9. Interaccion con Usuario
**Tipo**: `confirmacion`

- Formulario unico con 11 campos del representante legal renderizados via SmartForm.
- Header: "Representante Legal".
- La IA rellena campos vacios automaticamente desde los documentos fuente; el usuario revisa y edita.
- Campo `nombre_completo` marcado como requerido en la configuracion del formulario.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Extraccion de datos del representante legal desde texto fuente via LLM. |
| `SmartForm` (widget) | Renderizado de formulario editable con 11 campos. |
