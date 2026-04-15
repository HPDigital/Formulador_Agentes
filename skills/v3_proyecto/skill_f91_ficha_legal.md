---
name: skill-f91-ficha-legal
description: >
  Subfase F9.1 - Ficha Legal Institucional formato A.4. Genera el formulario de
  identificacion legal de la ONG para la solicitud UE. NUNCA inventa datos de
  identidad personal (DNI, NIF, cuentas bancarias = "(pendiente)"). Type: input_requerido.
interaction_type: input_required
---

# Skill F9.1 — Ficha Legal Institucional A.4

## 1. Proposito

Generar el formulario de identificacion legal de la ONG solicitante en formato A.4 de la
Union Europea. El bloque completa datos institucionales (razon social, tipo de organizacion,
registro legal, capacidad institucional) usando la informacion disponible del proyecto, pero
marca como `"(pendiente)"` todos los datos de identidad personal sensibles: DNI, NIF,
pasaporte, numeros de cuenta bancaria, telefono y fecha de registro. El usuario debe
completar manualmente estos campos antes de la presentacion oficial. Este es un bloque
de tipo `input_requerido` que requiere intervencion humana obligatoria.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.ONG_DATOS` (`datos.ong.datos`) | `dict` | Datos generales de la ONG (previamente capturados) |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Zona de intervencion del proyecto |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General definitivo del proyecto |

Tambien lee del bus (sin ser dependencias formales):
- `Keys.PAIS` — para la consulta RAG.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F9_FICHA_LEGAL` (`datos.f9.ficha_legal`) | `dict` | Ficha legal institucional A.4 completa |

Estructura del dict guardado:
```json
{
  "ficha_legal": {
    "razon_social": "string",
    "tipo_organizacion": "string",
    "registro_legal": {...},
    "representante_legal": {...},
    "direccion": {...},
    "contacto_proyecto": {...},
    "capacidad_institucional": {...},
    "cuenta_bancaria": {...}
  }
}
```

## 3. Fuentes RAG

- `rag_sources = []` (sin fuentes RAG)
- Query RAG: `"ficha legal institucional ONG registro juridico representante legal {pais}"`

Nota: Aunque se genera una query RAG, no se declaran fuentes RAG formales.

## 4. Prompt de IA

Constante: `PROMPT_FICHA_LEGAL` de `formulador.prompts.fase7_11`.

```
Eres experto en formulacion de proyectos UE. Genera la FICHA LEGAL INSTITUCIONAL formato A.4.
Los datos de identidad personal (DNI, pasaporte, NIF) se dejan como "(pendiente)".

=== DATOS DE LA ORGANIZACION ===
Datos ONG: {ong_datos}
Ambito de intervencion: {donde}
Objetivo General: {og_final}

=== CAMPOS REQUERIDOS EN A.4 ===
- Identificacion legal de la organizacion
- Forma juridica y registro
- Representante legal (nombre + cargo, datos sensibles = "(pendiente)")
- Datos de contacto oficiales
- Historial y capacidad organizacional
- Experiencia previa en proyectos similares

=== REGLAS ===
1. Datos de identificacion personal: siempre "(pendiente)"
2. Usar datos reales de la ONG para campos institucionales
3. Describir capacidad tecnica y administrativa de la organizacion
4. Incluir referencias a proyectos similares ejecutados

Devuelve SOLO JSON:
{{
  "ficha_legal": {{
    "razon_social": "...",
    "tipo_organizacion": "ONG / Asociacion Civil / Fundacion",
    "registro_legal": {{
      "numero": "(pendiente)",
      "entidad_registro": "...",
      "fecha_registro": "(pendiente)",
      "pais": "..."
    }},
    "representante_legal": {{
      "nombre": "...",
      "cargo": "...",
      "dni_nif": "(pendiente)",
      "email": "...",
      "telefono": "(pendiente)"
    }},
    "direccion": {{
      "calle": "...",
      "ciudad": "...",
      "pais": "...",
      "codigo_postal": "(pendiente)"
    }},
    "contacto_proyecto": {{
      "nombre": "...",
      "cargo": "...",
      "email": "...",
      "telefono": "(pendiente)"
    }},
    "capacidad_institucional": {{
      "anos_operacion": 0,
      "n_empleados": 0,
      "presupuesto_anual_ref": "(pendiente)",
      "areas_experiencia": ["..."],
      "proyectos_previos_ue": []
    }},
    "cuenta_bancaria": {{
      "banco": "(pendiente)",
      "iban": "(pendiente)",
      "swift": "(pendiente)"
    }}
  }}
}}
```

Placeholders inyectados por `build_ai_prompt()`:
- `{ong_datos}` — JSON serializado de `Keys.ONG_DATOS`
- `{donde}` — string de `Keys.DONDE`
- `{og_final}` — string de `Keys.OG_FINAL`

## 5. System Prompt

El V1 config (`_fase7_11.py`) contiene `FASE9_FICHA_LEGAL_PROMPT` con reglas adicionales:

- Solo genera valores para campos vacios listados en `{campos_vacios}`.
- Para campos de identidad (razon_social, nif_cif, representante_legal, fecha_constitucion, contacto_email, contacto_telefono, web): escribe EXACTAMENTE `"(pendiente -- completar manualmente)"` — NUNCA inventa nombres, numeros ni direcciones ficticias.
- Para campos narrativos/descriptivos (descripcion, sectores_actividad, paises_actuacion, forma_juridica, cargo_representante, domicilio_social): genera contenido coherente basado en el contexto del proyecto.
- "descripcion" sintetiza mision/vision de la organizacion en relacion al proyecto.
- "sectores_actividad" coherente con problema y objetivo.
- "paises_actuacion" incluye la zona de intervencion.
- Contexto adicional: RRHH del proyecto (F8.3) y condiciones EU.

## 6. Logica de Validacion

En `on_complete()`:

1. **razon_social requerida**: Si `ficha.get("razon_social")` esta vacio, lanza `ValueError("La razon social de la organizacion es requerida en la Ficha Legal A.4.")`.
2. **representante_legal requerido**: Si `ficha.get("representante_legal")` esta vacio, lanza `ValueError("Los datos del representante legal son requeridos en la Ficha Legal A.4.")`.
3. **Guardado**: `bus.set(Keys.F9_FICHA_LEGAL, fl_data)`, versionado y marca completo.

## 7. Reglas de Negocio

- **REGLA CRITICA**: NUNCA inventar datos de identidad personal. Los siguientes campos siempre se marcan como `"(pendiente)"`:
  - DNI, NIF, pasaporte
  - Numero de registro legal y fecha de registro
  - Telefono
  - Codigo postal
  - Datos bancarios (banco, IBAN, SWIFT)
- Los campos institucionales/narrativos se generan con datos reales del proyecto.
- El bloque es **no opcional** (`optional = False`).
- El tipo de UI es `form` — el usuario debe revisar y completar manualmente los campos pendientes.
- La IA genera contenido para: razon social, tipo de organizacion, direccion, capacidad institucional, areas de experiencia.
- La ficha se estructura en 4 secciones editables: Identificacion, Representante Legal, Direccion/Contacto, Capacidad Institucional.

## 8. Esquema JSON de Respuesta

```json
{
  "ficha_legal": {
    "razon_social": "string (requerido)",
    "tipo_organizacion": "string (ONG | Asociacion Civil | Fundacion)",
    "registro_legal": {
      "numero": "string ((pendiente))",
      "entidad_registro": "string",
      "fecha_registro": "string ((pendiente))",
      "pais": "string"
    },
    "representante_legal": {
      "nombre": "string (requerido)",
      "cargo": "string",
      "dni_nif": "string ((pendiente))",
      "email": "string",
      "telefono": "string ((pendiente))"
    },
    "direccion": {
      "calle": "string",
      "ciudad": "string",
      "pais": "string",
      "codigo_postal": "string ((pendiente))"
    },
    "contacto_proyecto": {
      "nombre": "string",
      "cargo": "string",
      "email": "string",
      "telefono": "string ((pendiente))"
    },
    "capacidad_institucional": {
      "anos_operacion": "integer",
      "n_empleados": "integer",
      "presupuesto_anual_ref": "string ((pendiente))",
      "areas_experiencia": ["string"],
      "proyectos_previos_ue": ["object"]
    },
    "cuenta_bancaria": {
      "banco": "string ((pendiente))",
      "iban": "string ((pendiente))",
      "swift": "string ((pendiente))"
    }
  }
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario con textboxes JSON editables)
- **Titulo mostrado**: "Ficha Legal Institucional -- Formato A.4 UE"
- **Subtitulo**: "Datos de identidad sensibles (DNI, cuentas bancarias) se marcan como (pendiente)"
- **Campos presentados**:

| Campo | Label | Tipo | Altura |
|---|---|---|---|
| `_tb_identificacion` | Identificacion Institucional (razon social, tipo, registro) | textbox JSON | 120px |
| `_tb_representante` | Representante Legal (nombre y cargo; datos sensibles = '(pendiente)') | textbox JSON | 100px |
| `_tb_contacto` | Direccion y Contacto del Proyecto | textbox JSON | 100px |
| `_tb_capacidad` | Capacidad Institucional y Experiencia | textbox JSON | 140px |

- **Pre-llenado**: Se carga desde `Keys.F9_FICHA_LEGAL` o desde draft guardado. Los campos de identidad siempre aparecen como `"(pendiente)"`.
- **Boton IA**: Genera contenido para campos institucionales, manteniendo pendientes los datos sensibles.
- **Accion requerida del usuario**: Debe completar manualmente los campos marcados como `"(pendiente)"` antes de la presentacion.

## 10. Dependencias de Servicios

- **AIService**: Para generar contenido institucional via LLM.
- Sin dependencia formal de RAGService (rag_sources vacio).

Archivos fuente:
- Bloque: `src/formulador/blocks/formulador/block_f9_ficha_legal.py`
- Prompt V2: `src/formulador/prompts/fase7_11.py` (`PROMPT_FICHA_LEGAL`)
- Prompt V1: `src/formulador/config/prompts/_fase7_11.py` (`FASE9_FICHA_LEGAL_PROMPT`)
- Schema key: `Keys.F9_FICHA_LEGAL` = `"datos.f9.ficha_legal"`
