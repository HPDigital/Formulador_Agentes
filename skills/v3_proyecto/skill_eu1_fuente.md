---
name: skill-eu1-fuente
description: >
  Carga de documentos fuente de la convocatoria EU (.txt, .pdf, .docx) o texto pegado.
  Entrada pura sin IA ni RAG. Serializa documentos para consumo de EU.2 y EU.3.
interaction_type: input_required
---

# Skill EU.1 — Fuente de Datos EU

## 1. Proposito
Cargar o pegar texto de convocatoria y documentos del proyecto EU para scraping con IA.
Output: texto fuente serializado en `EU_FUENTE_TEXTO`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
Ninguno. Este bloque no tiene dependencias.

```python
requires: list[str] = []
```

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.EU_FUENTE_TEXTO` (`"datos.eu.fuente_texto"`) | `str` | Texto serializado de todos los documentos cargados, con separadores `====...====` entre documentos. Formato: `--- DOC: {name} ---` seguido del contenido. |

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
2. Serializa con `serialize_docs(docs)` usando separadores `====...====`.
3. **Validacion critica**: Si el texto serializado esta vacio (`not texto.strip()`), lanza `ValueError("Debe cargar al menos un documento fuente.")`.
4. Guarda en bus: `bus.set(Keys.EU_FUENTE_TEXTO, texto)`.
5. Guarda version: `bus.save_version("eu.fuente", {"texto": texto, "num_docs": len(docs)})`.
6. Marca completo: `self.mark_complete(bus)`.

## 7. Reglas de Negocio
- Se requiere al menos 1 documento cargado o pegado para completar el bloque.
- Formatos soportados: `.txt`, `.pdf`, `.docx`.
- PDF: usa `pdfplumber` con fallback a `PyPDF2`.
- DOCX: usa `python-docx`.
- El texto serializado usa separador de 60 caracteres `=` para delimitar documentos.
- Formato de serializacion: `\n{SEP}\n--- DOC: {name} ---\n{SEP}\n\n{content}`.
- La funcion `parse_docs()` puede reconstruir la lista `[{name, content}]` desde el texto serializado.

## 8. Esquema JSON de Respuesta
No aplica (no hay respuesta de IA). El dato interno es:

```json
{
  "docs": [
    {"name": "nombre_archivo.pdf", "content": "texto extraido..."},
    {"name": "Texto pegado 1", "content": "texto pegado por usuario..."}
  ]
}
```

## 9. Interaccion con Usuario
**Tipo**: `input_requerido`

El usuario debe realizar al menos una de estas acciones:
- **Cargar Archivo(s)**: Seleccionar archivos `.txt`, `.pdf` o `.docx` mediante dialogo de archivos.
- **Pegar Texto**: Abrir dialogo modal para ingresar nombre del documento y pegar texto directamente.
- **Eliminar**: Remover un documento seleccionado de la lista.

UI: Barra de acciones + 2 columnas (lista de documentos | vista previa del documento seleccionado).

## 10. Dependencias de Servicios
Ninguna. Este bloque no consume AIService ni RAGService.

Dependencias de librerias para extraccion de texto:
- `pdfplumber` (preferido) o `PyPDF2` (fallback) para PDF
- `python-docx` para DOCX
- `os`, `tkinter.filedialog` para carga de archivos
