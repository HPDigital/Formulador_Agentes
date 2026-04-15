---
name: skill-ong2-datos
description: >
  Extrae datos institucionales de la ONG boliviana desde documentos fuente via IA.
  Formulario con 19 campos (razon social, NIT, tipo, domicilio, mision, vision, etc.).
  Merge strategy: IA solo rellena campos vacios, no sobreescribe.
interaction_type: input_required
---

# Skill ONG.2 — Datos Institucionales de la ONG

## 1. Proposito
Capturar datos institucionales de la ONG (razon social, NIT, tipo, domicilio, mision, vision, etc.).
Auto-relleno desde ONG.1 via LLM. Output: `ONG_DATOS`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.ONG_FUENTE_TEXTO` (`"datos.ong.fuente_texto"`) | `str` | Texto serializado de documentos institucionales de la ONG (output de ONG.1). |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.ONG_DATOS` (`"datos.ong.datos"`) | `dict` | Diccionario plano con 19 campos institucionales de la ONG. |

## 3. Fuentes RAG
```python
rag_sources: list[str] = []
```

`build_rag_query()` retorna cadena vacia. Este bloque no usa RAG.

Sin embargo, si hay `rag_context` disponible (pasado desde el orquestador), se incluye como bloque `"CONTEXTO ADICIONAL:\n---\n{rag_text}\n---\n"` en el prompt.

## 4. Prompt de IA
```
Se te proporciona un TEXTO fuente que contiene informacion sobre una ONG boliviana
y/o su representante legal. Tu tarea es EXTRAER toda la informacion relevante
y devolverla como JSON estructurado.

TEXTO FUENTE:
---
{texto_fuente}
---

{rag_context}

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

**Nota**: El prompt es compartido con ONG.3 (`ONG_DATOS_PROMPT`). Ambos bloques reciben la respuesta completa con secciones "ong" y "representante", pero cada bloque extrae solo su seccion relevante.

Placeholders:
- `{texto_fuente}` — Contenido completo de `Keys.ONG_FUENTE_TEXTO`.
- `{rag_context}` — Bloque opcional `"CONTEXTO ADICIONAL:\n---\n{rag_text}\n---\n"` si hay contexto RAG.

## 5. System Prompt
```
Eres un asistente experto en cooperacion internacional (UE / EuropeAid).
```

## 6. Logica de Validacion

### `on_ai_response()`
1. Extrae seccion `"ong"` del response: `ai_ong = response.get("ong", response)` (si no tiene clave "ong", usa el response completo como fallback).
2. Obtiene datos existentes del bus (`Keys.ONG_DATOS`), parseando JSON si es string.
3. Ejecuta `merge_ai_data(existing, ai_ong)` — solo rellena campos vacios (no sobreescribe).
4. Actualiza formulario UI si esta disponible.
5. Retorna el dict mergeado.

### `on_complete()`
1. Obtiene datos del formulario o `final_data`.
2. **Validacion critica**: Si `razon_social` esta vacio, lanza `ValueError("La razon social de la ONG es requerida.")`.
3. Guarda en bus: `bus.set(Keys.ONG_DATOS, data)`.
4. Guarda version y marca completo.

## 7. Reglas de Negocio
- La IA solo rellena campos vacios; nunca sobreescribe datos ingresados por el usuario.
- Campo obligatorio: `razon_social` (unico campo requerido para completar el bloque).
- 19 campos institucionales: razon_social, siglas, nit, tipo_entidad, fecha_constitucion, personeria_juridica, domicilio_legal, ciudad, departamento, telefono, email, web, mision, vision, sector_actividad, ambito_geografico, anio_inicio_actividades, registro_ong_vipfe, cuenta_bancaria_entidad, experiencia_cooperacion.
- El prompt compartido con ONG.3 solicita tanto datos ONG como representante legal en una sola llamada; ONG.2 solo procesa la seccion "ong".
- El bloque soporta carga de drafts previos (detecta por presencia de clave `razon_social`).
- Tipos de campo: la mayoria son `text`, excepto `mision`, `vision` y `experiencia_cooperacion` que son `textarea`.

## 8. Esquema JSON de Respuesta
La IA retorna el JSON completo (ong + representante), pero ONG.2 solo extrae la seccion `"ong"`:

```json
{
  "ong": {
    "razon_social": "string (REQUERIDO)",
    "siglas": "string",
    "nit": "string",
    "tipo_entidad": "string (Asociacion | Fundacion | ONG | Cooperativa | IPDS)",
    "fecha_constitucion": "string (DD/MM/AAAA)",
    "personeria_juridica": "string",
    "domicilio_legal": "string",
    "ciudad": "string",
    "departamento": "string",
    "telefono": "string",
    "email": "string",
    "web": "string",
    "mision": "string",
    "vision": "string",
    "sector_actividad": "string",
    "ambito_geografico": "string",
    "anio_inicio_actividades": "string",
    "registro_ong_vipfe": "string",
    "cuenta_bancaria_entidad": "string",
    "experiencia_cooperacion": "string"
  },
  "representante": {
    "...": "(ignorado por ONG.2, procesado por ONG.3)"
  }
}
```

## 9. Interaccion con Usuario
**Tipo**: `confirmacion`

- Formulario unico con 19 campos institucionales renderizados via SmartForm.
- Header: "Datos Institucionales de la ONG".
- La IA rellena campos vacios automaticamente desde los documentos fuente; el usuario revisa y edita.
- Campo `razon_social` marcado como requerido en la configuracion del formulario.

## 10. Dependencias de Servicios
| Servicio | Uso |
|----------|-----|
| `AIService` | Extraccion de datos institucionales desde texto fuente via LLM. |
| `SmartForm` (widget) | Renderizado de formulario editable con 19 campos. |
