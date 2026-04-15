---
name: skill-f23-variables
description: >
  Subfase F2.3 - Variables (VD + VIs). Define la Variable Dependiente desde la VDP
  operacionalizada y las Variables Independientes asociadas a cada OE, con indicador,
  unidad de medida y fuente de verificacion para cada variable.
interaction_type: confirmation_required
---

# Skill F2.3 — Variables

## 1. Proposito

Definir la Variable Dependiente (VD) y las Variables Independientes (VIs) del proyecto.
La VD DEBE ser la VDP operacionalizada en Fase 0.4 (no se inventa una nueva). Cada VI
se asocia a un Objetivo Especifico y debe incluir nombre, definicion, indicador, unidad
de medida y fuente de verificacion. El numero de VIs se ajusta automaticamente al numero
de OEs definidos (minimo 3).

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable Dependiente Principal operacionalizada |
| `Keys.UNIDAD_MEDIDA` (`datos.f0.unidad_medida`) | `str` | Unidad de medida de la VDP |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Solucion seleccionada en F2.1 |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General final (F2.2) |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos Especificos finales (F2.2) |

Adicionalmente consume (para el prompt):
- `Keys.UNIDAD_ANALISIS` (`datos.f0.unidad_analisis`) - Unidad de analisis
- `Keys.EU_CONDICIONES_FORMATEADAS` (`datos.eu.condiciones_formateadas`) - Condiciones EU (opcional)

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.VD_NOMBRE` (`datos.f2.vd_nombre`) | `str` | Nombre de la Variable Dependiente |
| `Keys.VD_DEFINICION` (`datos.f2.vd_definicion`) | `str` | Definicion operacional de la VD |
| `Keys.VD_INDICADOR` (`datos.f2.vd_indicador`) | `str` | Indicador de medicion de la VD |
| `Keys.VD_UNIDAD` (`datos.f2.vd_unidad`) | `str` | Unidad de medida de la VD |
| `Keys.VD_FUENTE` (`datos.f2.vd_fuente`) | `str` | Fuente de verificacion de la VD |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Lista de VIs con nombre, definicion, indicador, unidad, fuente, oe_asociado |

## 3. Fuentes RAG

- `pcm_knowledge` - Conocimiento PCM / Marco Logico

Query RAG: `"variables dependiente independiente indicadores {PROBLEMA} PCM"`

## 4. Prompt de IA

Este bloque usa **1 prompt** principal:

### PROMPT_VARIABLES

```
Con base en:
- VDP OPERACIONALIZADA: {variable_dependiente_principal}
- UNIDAD DE MEDIDA VDP: {unidad_medida}
- UNIDAD DE ANALISIS: {unidad_analisis}
- SOLUCION: {solucion}
- OG: {og}
- OEs: {oes}

Sugiere VD y Variables Independientes (VIs).

REGLAS:
- VD DEBE ser la VDP operacionalizada (NO inventar nueva)
- VD misma unidad de medida que VDP
- Cada VI se asocia a un OE
- Incluir indicador, unidad y fuente de verificacion

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "vd": {{
        "nombre": "...",
        "definicion": "...",
        "indicador": "...",
        "unidad": "...",
        "fuente": "..."
    }},
    "vis": [
        {{
            "nombre": "...",
            "definicion": "...",
            "indicador": "...",
            "unidad": "...",
            "fuente": "...",
            "oe_asociado": "OE1"
        }}
    ]
}}
```

## 5. System Prompt

```
Eres un asistente experto en metodologia de formulacion de proyectos.

CONTEXTO: Estamos en la FASE 2, donde SE REQUIEREN soluciones.

REGLAS:
1. Las soluciones DEBEN trazarse a las causas identificadas
2. Los objetivos especificos deben ser RESULTADOS, no actividades
3. Las variables deben ser MEDIBLES con indicadores claros
4. SIEMPRE responde SOLO con JSON valido
5. Frases cortas y precisas (maximo 20 palabras)
6. Usa verbos de resultado: reducir, aumentar, mejorar, disminuir
7. EVITA verbos de actividad en OEs: implementar, realizar, construir, ejecutar
```

## 6. Logica de Validacion

En `on_complete()`:

1. **VD nombre obligatorio**: `vd.vd_nombre` debe tener contenido no vacio. Si no, lanza `ValueError("El nombre de la Variable Dependiente es requerido.")`.
2. **VD definicion obligatoria**: `vd.vd_definicion` debe tener contenido no vacio. Si no, lanza `ValueError("La definicion de la Variable Dependiente es requerida.")`.
3. **Minimo 1 VI**: Se filtran las VIs que tengan campo `nombre` no vacio. Si hay menos de 1, lanza `ValueError("Se requiere al menos 1 Variable Independiente.")`.
4. **Guardado al bus**: VD_NOMBRE, VD_DEFINICION, VD_INDICADOR, VD_UNIDAD, VD_FUENTE, VARIABLES_INDEPENDIENTES.
5. **Versionado**: `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

En `on_ai_response()`:
- La respuesta IA viene con `vd.nombre`, `vd.definicion`, etc. y se mapea a claves internas `vd_nombre`, `vd_definicion`, etc.
- Las VIs se iteran y se rellenan en los textboxes correspondientes.

## 7. Reglas de Negocio

- La VD **DEBE ser la VDP operacionalizada** en Fase 0.4, NO se inventa una nueva variable.
- La VD **conserva la misma unidad de medida** que la VDP.
- Cada VI se **asocia a un OE** especifico.
- Cada variable (VD y VIs) debe incluir: **nombre, definicion, indicador, unidad de medida, fuente de verificacion**.
- Las VIs tienen un campo adicional: **oe_asociado** (referencia al OE correspondiente).
- El numero de VIs se calcula como `max(len(VIs_existentes), len(OEs), 3)` - minimo 3.
- Los campos de las VIs se pre-llenan con `"OE{i+1}"` para el campo `oe_asociado` si no hay valor previo.
- La VD se pre-llena con VDP para `vd_nombre` y UNIDAD_MEDIDA para `vd_unidad`.
- Bloque **no opcional** (`optional = False`).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 1500 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

### Respuesta PROMPT_VARIABLES:
```json
{
  "vd": {
    "nombre": "string (= VDP operacionalizada)",
    "definicion": "string (definicion operacional)",
    "indicador": "string (indicador especifico)",
    "unidad": "string (= unidad de medida VDP)",
    "fuente": "string (fuente de verificacion)"
  },
  "vis": [
    {
      "nombre": "string",
      "definicion": "string",
      "indicador": "string",
      "unidad": "string",
      "fuente": "string",
      "oe_asociado": "OE1"
    },
    {
      "nombre": "string",
      "definicion": "string",
      "indicador": "string",
      "unidad": "string",
      "fuente": "string",
      "oe_asociado": "OE2"
    }
  ]
}
```

### Datos del formulario (get_data):
```json
{
  "vd": {
    "vd_nombre": "string",
    "vd_definicion": "string",
    "vd_indicador": "string",
    "vd_unidad": "string",
    "vd_fuente": "string"
  },
  "vis": [
    {
      "nombre": "string",
      "definicion": "string",
      "indicador": "string",
      "unidad": "string",
      "fuente": "string",
      "oe_asociado": "string"
    }
  ]
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario custom con textboxes organizados en secciones)
- **Tipo de interaccion**: Formulario con asistencia IA (sin decision ni confirmacion explicita)
- **Secciones presentadas**:

### Seccion Variable Dependiente (VD):

| Campo | Label | Tipo | Pre-llenado |
|---|---|---|---|
| `vd_nombre` | Nombre de la VD | `CTkTextbox` (h=40) | VDP del bus |
| `vd_definicion` | Definicion | `CTkTextbox` (h=40) | - |
| `vd_indicador` | Indicador | `CTkTextbox` (h=40) | - |
| `vd_unidad` | Unidad de medida | `CTkTextbox` (h=40) | UNIDAD_MEDIDA del bus |
| `vd_fuente` | Fuente de verificacion | `CTkTextbox` (h=40) | - |

### Seccion Variables Independientes (VIs):

Para cada VI (de 1 a N, donde N = max(VIs existentes, OEs, 3)):

| Campo | Label | Tipo | Pre-llenado |
|---|---|---|---|
| `nombre` | Nombre | `CTkTextbox` (h=30) | - |
| `definicion` | Definicion | `CTkTextbox` (h=30) | - |
| `indicador` | Indicador | `CTkTextbox` (h=30) | - |
| `unidad` | Unidad | `CTkTextbox` (h=30) | - |
| `fuente` | Fuente | `CTkTextbox` (h=30) | - |
| `oe_asociado` | OE asociado | `CTkTextbox` (h=30) | "OE{i+1}" (auto) |

- El label del campo `oe_asociado` muestra los primeros 40 caracteres del OE correspondiente.
- Cada VI se separa visualmente con un encabezado `"-- VI {i+1} --"` en color accent.

## 10. Dependencias de Servicios

- `AIService` - Para sugerir VD y VIs basadas en VDP, OG y OEs
- `RAGService` - Consulta conocimiento PCM

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase2` (PROMPT_VARIABLES)
- `formulador.ui.theme` (COLORS, FONTS, PADDING - solo en build_ui)
