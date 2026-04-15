---
name: skill-f01-donde
description: >
  Subfase F0.1 - Delimitacion Geografica. Formulario con 5 campos geograficos
  (Pais, Departamento, Provincia, Canton, Delimitaciones Espaciales) para definir
  el ambito territorial del proyecto. Sin IA.
interaction_type: input_required
---

# Skill F0.1 — Donde

## 1. Proposito

Delimitar el ambito geografico del proyecto mediante un formulario estructurado de 5 campos.
Este paso establece la base territorial sobre la cual se construye todo el diagnostico.
Es el primer paso obligatorio de la Fase 0 (Delimitacion del Problema) y no requiere
intervencion de IA.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

Ninguno. Este bloque no tiene dependencias previas (`requires = []`).

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F0_DEPARTAMENTO` (`datos.f0.departamento`) | `str` | Departamento o region administrativa |
| `Keys.F0_PROVINCIA` (`datos.f0.provincia`) | `str` | Provincia dentro del departamento |
| `Keys.F0_CANTON` (`datos.f0.canton`) | `str` | Canton o municipio especifico |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Texto libre con delimitaciones espaciales detalladas |

Nota: Tambien escribe `Keys.PAIS` (`proyecto.pais`) al bus via `_FIELD_MAP`.

## 3. Fuentes RAG

Ninguna. `rag_sources = []` y `build_rag_query()` retorna cadena vacia.

## 4. Prompt de IA

No aplica. `build_ai_prompt()` retorna cadena vacia. Este bloque es puramente formulario.

## 5. System Prompt

No aplica. No hay interaccion con IA en este bloque.

## 6. Logica de Validacion

En `on_complete()`:

1. **Campos obligatorios**: Itera sobre cada campo definido en `DONDE_FIELDS`. Si algun campo tiene valor vacio o solo espacios, lanza `ValueError` con el mensaje `"Campo requerido: {label}"`.
2. **Guardado al bus**: Cada campo se mapea a su clave de bus correspondiente mediante `_FIELD_MAP` y se guarda con `.strip()`.
3. **Versionado**: Se ejecuta `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

No hay validacion de longitud minima ni validacion anti-soluciones.

## 7. Reglas de Negocio

- Los 5 campos son **obligatorios** (todos marcados `"required": True`).
- El campo `donde` (Delimitaciones Espaciales) es de tipo `textarea` con altura 100px.
- Los demas campos son de tipo `text`.
- El bloque es **no opcional** (`optional = False`).
- Si algun campo falta, el bloque **no puede completarse**.

## 8. Esquema JSON de Respuesta

No aplica (sin IA). Los datos provienen directamente del formulario `SmartForm` como diccionario:

```json
{
  "f0_pais": "string (requerido)",
  "f0_departamento": "string (requerido)",
  "f0_provincia": "string (requerido)",
  "f0_canton": "string (requerido)",
  "donde": "string (requerido, textarea)"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario SmartForm)
- **Titulo mostrado**: "Paso 1 de 4 -- Delimitacion Geografica"
- **Campos presentados**:

| Campo | Label | Tipo | Placeholder |
|---|---|---|---|
| `f0_pais` | Pais | text | "Ej: Bolivia" |
| `f0_departamento` | Departamento | text | "Ej: Cochabamba" |
| `f0_provincia` | Provincia | text | "Ej: Quillacollo" |
| `f0_canton` | Canton / Municipio | text | "Ej: Tiquipaya" |
| `donde` | Delimitaciones Espaciales | textarea | "Describa el ambito geografico especifico del proyecto" |

- **Pre-llenado**: Se carga desde el bus (valores previos) o desde draft guardado.
- **Sin boton de IA**: El usuario completa todo manualmente.

## 10. Dependencias de Servicios

Ninguna. No usa `AIService`, `RAGService`, ni `LLMService`.

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase0.DONDE_FIELDS` (configuracion del formulario)
- `formulador.ui.widgets.smart_form.SmartForm` (widget de formulario, solo en build_ui)
