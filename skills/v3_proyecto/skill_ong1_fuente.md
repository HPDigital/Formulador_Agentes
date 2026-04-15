---
name: skill-ong1-fuente
description: >
  Carga de documentos institucionales de la ONG (estatutos, ficha VIPFE, etc.)
  en formato .txt, .pdf o .docx, o texto pegado. Entrada pura sin IA ni RAG.
  Serializa documentos para consumo de ONG.2 y ONG.3.
interaction_type: input_required
---

# Skill ONG.1 — Fuente de Datos ONG

## 1. Proposito
Cargar o pegar documentos institucionales de la ONG para scraping con IA.
Output: texto fuente serializado en `ONG_FUENTE_TEXTO`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
Ninguno. Este bloque no tiene dependencias.

```python
requires: list[str] = []
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.ONG_FUENTE_TEXTO` (`"datos.ong.fuente_texto"`) | `str` | Texto serializado de todos los documentos cargados de la ONG, con separadores `====...====` entre documentos. Formato: `--- DOC: {name} ---` seguido del contenido. |

## 3. Fuentes RAG
Ninguna. Este bloque no utiliza RAG.

```python
rag_sources: list[str] = []
```

`build_rag_query()` retorna cadena vacia.

## 4. Prompt de IA
No aplica. Este bloque no utiliza IA.

```python
def build_ai_prompt(self, bus: DataBus, rag_context: Any) -> str:
    return ""
```

## 5. System Prompt
System prompt por defecto (no utilizado).

## 6. Logica de Validacion

### `on_ai_response()`
No aplica (retorna dict vacio).

### `on_complete()`
1. Obtiene lista de documentos desde `final_data["docs"]` o `self._docs`.
2. Serializa con `serialize_docs(docs)` (reutiliza `BlockEuFuente.serialize_docs`).
3. **Validacion critica**: Si el texto serializado esta vacio (`not texto.strip()`), lanza `ValueError("Debe cargar al menos un documento de la ONG.")`.
4. Guarda en bus: `bus.set(Keys.ONG_FUENTE_TEXTO, texto)`.
5. Guarda version: `bus.save_version("ong.fuente", {"texto": texto, "num_docs": len(docs)})`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- Se requiere al menos 1 documento cargado o pegado para completar el bloque.
- Formatos soportados: `.txt`, `.pdf`, `.docx`.
- Reutiliza `serialize_docs`, `parse_docs` y `extract_text_from_file` de `BlockEuFuente` (patron identico a EU.1).
- PDF: usa `pdfplumber` con fallback a `PyPDF2`.
- DOCX: usa `python-docx`.
- El texto serializado usa separador de 60 caracteres `=` para delimitar documentos.
- Documentos tipicos esperados: estatutos de la ONG, ficha VIPFE, documentos institucionales.

## 8. Esquema JSON de Respuesta
No aplica (no hay respuesta de IA). El dato interno es:

```json
{
  "docs": [
    {"name": "Estatutos_ONG.pdf", "content": "texto extraido..."},
    {"name": "Ficha VIPFE", "content": "texto pegado por usuario..."}
  ]
}
```

## 9. Interaccion con Usuario
**Tipo**: `input_requerido`

El usuario debe realizar al menos una de estas acciones:
- **Cargar Archivo(s)**: Seleccionar archivos `.txt`, `.pdf` o `.docx` mediante dialogo de archivos.
- **Pegar Texto**: Abrir dialogo modal para ingresar nombre del documento (placeholder: "Ej: Estatutos ONG") y pegar texto directamente.
- **Eliminar**: Remover un documento seleccionado de la lista.

UI: Barra de acciones + 2 columnas (lista de documentos | vista previa del documento seleccionado).
Mensaje informativo: "Cargue estatutos, ficha VIPFE u otros documentos de la ONG (.txt, .pdf, .docx) o pegue texto directamente."

## 10. Dependencias de Servicios
Ninguna. Este bloque no consume AIService ni RAGService.

Dependencias de librerias para extraccion de texto:
- `pdfplumber` (preferido) o `PyPDF2` (fallback) para PDF
- `python-docx` para DOCX
- `os`, `tkinter.filedialog` para carga de archivos

Dependencia de codigo:
- `BlockEuFuente` — reutiliza metodos estaticos `serialize_docs`, `parse_docs`, `extract_text_from_file`.
