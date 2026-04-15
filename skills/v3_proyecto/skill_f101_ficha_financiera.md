---
name: skill-f101-ficha-financiera
description: >
  Subfase F10.1 - Ficha de Capacidad Financiera formato A.5. Genera el formulario
  de capacidad financiera de la ONG solicitante, incluyendo cofinanciacion UE vs ONG,
  gestion financiera, controles internos y auditoria. Pre-rellena valores plausibles.
  Type: input_requerido.
interaction_type: confirmation_required
---

# Skill F10.1 — Ficha de Capacidad Financiera A.5

## 1. Proposito

Generar el formulario de capacidad financiera de la ONG solicitante en formato A.5 de la
Union Europea. El bloque pre-rellena valores plausibles para la capacidad financiera,
cofinanciacion (porcentaje UE vs ONG), gestion financiera con controles internos, y
auditoria/rendicion de cuentas. Los datos financieros especificos no disponibles se marcan
como `"(pendiente)"`. El usuario debe revisar y ajustar todos los valores antes de la
presentacion oficial. Este es un bloque de tipo `input_requerido`.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.ONG_DATOS` (`datos.ong.datos`) | `dict` | Datos generales de la ONG |
| `Keys.F8_PRESUPUESTO` (`datos.f8.presupuesto`) | `dict` | Presupuesto A.3 aprobado de F8.1 |

Tambien lee del bus (sin ser dependencias formales):
- `Keys.PAIS` — para la consulta RAG.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F10_FICHA_FINANCIERA` (`datos.f10.ficha_financiera`) | `dict` | Ficha financiera A.5 completa |

Estructura del dict guardado:
```json
{
  "ficha_financiera": {
    "capacidad_financiera": {...},
    "aporte_proyecto": {...},
    "gestion_financiera": {...},
    "auditoria": {...},
    "notas": [...]
  }
}
```

## 3. Fuentes RAG

- `rag_sources = []` (sin fuentes RAG)
- Query RAG: `"capacidad financiera ONG cofinanciacion auditoria rendicion cuentas UE {pais}"`

Nota: Aunque se genera una query RAG, no se declaran fuentes RAG formales.

## 4. Prompt de IA

Constante: `PROMPT_FICHA_FINANCIERA` de `formulador.prompts.fase7_11`.

```
Eres experto en formulacion de proyectos UE. Genera la FICHA DE CAPACIDAD FINANCIERA formato A.5.

=== DATOS ===
Datos ONG: {ong_datos}
Presupuesto del proyecto A3: {presupuesto}

=== CAMPOS REQUERIDOS EN A.5 ===
- Capacidad financiera de la organizacion
- Balance y estados financieros (referencias)
- Cofinanciacion aportada por la ONG
- Gestion financiera y controles internos
- Auditoria y transparencia

=== REGLAS ===
1. Datos financieros especificos marcados como "(pendiente)" si no disponibles
2. Calcular porcentaje de cofinanciacion respecto al total del proyecto
3. Describir mecanismos de control financiero interno
4. Incluir politica de auditoria y rendicion de cuentas

Devuelve SOLO JSON:
{{
  "ficha_financiera": {{
    "capacidad_financiera": {{
      "presupuesto_anual_org": "(pendiente)",
      "fuentes_financiamiento": ["donantes internacionales", "fondos propios"],
      "reservas_operativas": "(pendiente)",
      "deudas_pasivos": "(pendiente)"
    }},
    "aporte_proyecto": {{
      "total_proyecto_eur": 0.0,
      "aporte_ue_eur": 0.0,
      "cofinanciacion_ong_eur": 0.0,
      "porcentaje_cofinanciacion": 0.0,
      "forma_cofinanciacion": "Recursos propios / Voluntariado / Especie"
    }},
    "gestion_financiera": {{
      "sistema_contable": "...",
      "responsable_financiero": "...",
      "politica_adquisiciones": "...",
      "controles_internos": ["control 1", "control 2"]
    }},
    "auditoria": {{
      "ultimo_ejercicio_auditado": "(pendiente)",
      "firma_auditora": "(pendiente)",
      "resultado_auditoria": "(pendiente)",
      "disponible_para_revision": true
    }},
    "notas": ["nota 1"]
  }}
}}
```

Placeholders inyectados por `build_ai_prompt()`:
- `{ong_datos}` — JSON serializado de `Keys.ONG_DATOS`
- `{presupuesto}` — JSON serializado de `Keys.F8_PRESUPUESTO`

## 5. System Prompt

El V1 config (`_fase7_11.py`) contiene `FASE10_FICHA_FINANCIERA_PROMPT` con enfoque de pre-relleno:

- Pre-rellena la ficha financiera con valores plausibles que la entidad debe revisar y ajustar.
- Campos generados:
  - `presupuesto_anual`: importe estimado anual de la organizacion en EUR.
  - `financiacion_publica`: porcentaje y fuentes de financiacion publica habituales.
  - `financiacion_privada`: porcentaje y fuentes de financiacion privada.
  - `financiacion_propia`: porcentaje de fondos propios.
  - `personal_remunerado`: numero estimado de contratados.
  - `personal_voluntario`: numero estimado de voluntarios activos.
  - `experiencia_internacional`: anos de experiencia en cooperacion.
  - `paises_experiencia`: lista de paises con presencia confirmada.
  - `auditoria_externa`: si, auditada por firma independiente.
  - `fuentes_financiacion_desc`: descripcion de fuentes habituales.
  - `solidez_financiera`: valoracion narrativa de la capacidad financiera.
- Contexto adicional: RRHH del proyecto (F8.3) y condiciones EU.

## 6. Logica de Validacion

En `on_complete()`:

1. **aporte_proyecto requerido**: Si `ficha.get("aporte_proyecto")` esta vacio, lanza `ValueError("Se requiere el aporte al proyecto (cofinanciacion) en la Ficha Financiera A.5.")`.
2. **gestion_financiera requerida**: Si `ficha.get("gestion_financiera")` esta vacio, lanza `ValueError("Se requiere la descripcion de la gestion financiera en la Ficha Financiera A.5.")`.
3. **Guardado**: `bus.set(Keys.F10_FICHA_FINANCIERA, ff_data)`, versionado y marca completo.

## 7. Reglas de Negocio

- Datos financieros no disponibles se marcan como `"(pendiente)"`.
- El porcentaje de cofinanciacion se calcula respecto al total del proyecto del presupuesto A.3.
- Se describen mecanismos de control financiero interno (sistema contable, responsable, politica de adquisiciones, controles).
- Se incluye politica de auditoria y rendicion de cuentas.
- Los valores pre-rellenados son **plausibles pero estimados** — el usuario DEBE revisarlos.
- El bloque es **no opcional** (`optional = False`).
- Secciones editables: Capacidad Financiera, Aporte al Proyecto, Gestion Financiera, Auditoria.

## 8. Esquema JSON de Respuesta

```json
{
  "ficha_financiera": {
    "capacidad_financiera": {
      "presupuesto_anual_org": "string ((pendiente) o monto)",
      "fuentes_financiamiento": ["string"],
      "reservas_operativas": "string ((pendiente) o monto)",
      "deudas_pasivos": "string ((pendiente) o descripcion)"
    },
    "aporte_proyecto": {
      "total_proyecto_eur": "number (requerido)",
      "aporte_ue_eur": "number",
      "cofinanciacion_ong_eur": "number",
      "porcentaje_cofinanciacion": "number (0-100)",
      "forma_cofinanciacion": "string"
    },
    "gestion_financiera": {
      "sistema_contable": "string (requerido)",
      "responsable_financiero": "string",
      "politica_adquisiciones": "string",
      "controles_internos": ["string"]
    },
    "auditoria": {
      "ultimo_ejercicio_auditado": "string ((pendiente) o anio)",
      "firma_auditora": "string ((pendiente) o nombre)",
      "resultado_auditoria": "string ((pendiente) o resultado)",
      "disponible_para_revision": "boolean"
    },
    "notas": ["string"]
  }
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario con textboxes JSON editables)
- **Titulo mostrado**: "Ficha de Capacidad Financiera -- Formato A.5 UE"
- **Subtitulo**: "Capacidad financiera, cofinanciacion, gestion interna y auditoria"
- **Campos presentados**:

| Campo | Label | Tipo | Altura |
|---|---|---|---|
| `_tb_capacidad` | Capacidad Financiera de la Organizacion | textbox JSON | 120px |
| `_tb_aporte` | Aporte al Proyecto (cofinanciacion UE vs ONG) | textbox JSON | 120px |
| `_tb_gestion` | Gestion Financiera y Controles Internos | textbox JSON | 120px |
| `_tb_auditoria` | Auditoria y Rendicion de Cuentas | textbox JSON | 100px |

- **Pre-llenado**: Se carga desde `Keys.F10_FICHA_FINANCIERA` o desde draft guardado.
- **Boton IA**: Pre-rellena la ficha con valores plausibles basados en datos de la ONG y presupuesto A.3.
- **Accion requerida del usuario**: Debe revisar y ajustar todos los valores estimados, especialmente montos financieros y datos de auditoria.

## 10. Dependencias de Servicios

- **AIService**: Para pre-rellenar la ficha financiera via LLM.
- Sin dependencia formal de RAGService (rag_sources vacio).

Archivos fuente:
- Bloque: `src/formulador/blocks/formulador/block_f10_ficha_financiera.py`
- Prompt V2: `src/formulador/prompts/fase7_11.py` (`PROMPT_FICHA_FINANCIERA`)
- Prompt V1: `src/formulador/config/prompts/_fase7_11.py` (`FASE10_FICHA_FINANCIERA_PROMPT`)
- Schema key: `Keys.F10_FICHA_FINANCIERA` = `"datos.f10.ficha_financiera"`
