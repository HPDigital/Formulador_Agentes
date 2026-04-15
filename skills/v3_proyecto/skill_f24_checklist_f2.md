---
name: skill-f24-checklist-f2
description: >
  Subfase F2.4 - Checklist de Calidad Fase 2. Valida coherencia entre solucion,
  objetivos y variables mediante 7 criterios Si/No evaluados por IA. Funciona como
  gate de acceso a Fase 3; todos los criterios deben pasar para avanzar.
interaction_type: confirmation_required
---

# Skill F2.4 — Checklist F2

## 1. Proposito

Validar la coherencia interna de toda la Fase 2 antes de permitir el avance a Fase 3.
Evalua 7 criterios de calidad sobre la relacion entre solucion, objetivos (OG/OEs),
variables (VD/VIs) y el diagnostico previo (VDP, causas). La IA ejecuta la evaluacion
y asigna Si/No a cada criterio. Este bloque funciona como **gate de acceso** a la Fase 3:
si la validacion no se ejecuta, el usuario no puede continuar.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Solucion seleccionada en F2.1 |
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General final (F2.2) |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos Especificos finales (F2.2) |
| `Keys.VD_NOMBRE` (`datos.f2.vd_nombre`) | `str` | Nombre de la Variable Dependiente (F2.3) |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables Independientes (F2.3) |

Adicionalmente consume (para el prompt):
- `Keys.VDP` (`datos.f0.variable_dependiente_principal`) - VDP operacionalizada
- `Keys.CAUSAS_DIRECTAS` (`datos.f1.causas_directas`) - Causas directas del arbol
- `Keys.VD_DEFINICION` (`datos.f2.vd_definicion`) - Definicion de la VD
- `Keys.EU_CONDICIONES_FORMATEADAS` (`datos.eu.condiciones_formateadas`) - Condiciones EU (opcional)

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.CHECKLIST_F2` (`datos.f2.checklist`) | `dict` | Diccionario con 7 criterios Si/No + observaciones |

## 3. Fuentes RAG

Ninguna. `rag_sources = []` y `build_rag_query()` retorna cadena vacia.

## 4. Prompt de IA

Este bloque usa **1 prompt**:

### PROMPT_CHECKLIST_F2

```
Valida coherencia de la Fase 2:
- VDP: {variable_dependiente_principal}
- CAUSAS DIRECTAS: {causas_directas}
- SOLUCION: {solucion}
- OG: {og}
- OEs: {oes}
- VD: {vd_nombre} - {vd_definicion}
- VIs: {vis}

VALIDACIONES:
- OG formulado desde VDP (no del problema original)
- VD consistente con VDP operacionalizada
- Solucion orienta a impactar VDP

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "Checklist_F2": {{
        "OG_formulado_desde_VDP": "Si/No",
        "Solucion_aborda_causas": "Si/No",
        "OEs_son_resultados": "Si/No",
        "OEs_cubren_causas": "Si/No",
        "VD_coherente_con_VDP": "Si/No",
        "VIs_coherentes": "Si/No",
        "Medibilidad_definida": "Si/No"
    }}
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

1. **Checklist ejecutado**: El diccionario `checklist` no debe estar vacio. Si lo esta, lanza `ValueError("Debe ejecutar la validacion del checklist antes de continuar.")`.
2. **Guardado al bus**: Se guarda el diccionario completo del checklist en `Keys.CHECKLIST_F2`.
3. **Versionado**: `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

Nota: El bloque NO valida programaticamente que todos los criterios sean "Si". La evaluacion
es responsabilidad de la IA y se muestra al usuario para su revision. El gate funciona
porque el bloque debe marcarse como completo para que los bloques dependientes de F3 puedan
ejecutarse.

En `on_ai_response()`:
- Extrae el diccionario `Checklist_F2` de la respuesta.
- Actualiza los `StringVar` de cada criterio en la UI con el valor Si/No devuelto.

## 7. Reglas de Negocio

### Los 7 criterios de validacion:

| Codigo | Criterio | Descripcion |
|---|---|---|
| `OG_formulado_desde_VDP` | OG formulado desde la VDP | El OG debe derivarse de la VDP operacionalizada, no del problema original |
| `Solucion_aborda_causas` | La solucion aborda las causas del problema | La solucion debe trazarse a las causas directas identificadas |
| `OEs_son_resultados` | Los OEs son resultados (no actividades) | Los OEs usan verbos de resultado, no de actividad |
| `OEs_cubren_causas` | Los OEs cubren las causas identificadas | Cada causa debe estar cubierta por al menos un OE |
| `VD_coherente_con_VDP` | La VD es coherente con la VDP operacionalizada | La VD debe ser la misma VDP de F0.4, no una variable nueva |
| `VIs_coherentes` | Las VIs son coherentes con los OEs | Cada VI debe asociarse a un OE y medir un aspecto relevante |
| `Medibilidad_definida` | La medibilidad esta definida para todas las variables | Todas las variables (VD y VIs) deben tener indicador, unidad y fuente |

### Validacion de cadena de derivacion canonica:
- OG derivado de OBJ_CENTRAL del arbol de objetivos (no formulado independientemente)
- Cada OE trazable a un MEDIO_D del arbol de objetivos
- Cadena completa verificada: Arbol Problemas → Arbol Objetivos → OG/OEs

### Funcion de gate:

- Este bloque es el **gate de acceso a Fase 3**. Si no se completa, los bloques de F3 no pueden ejecutarse.
- El usuario debe ejecutar la validacion (llamar a la IA) y confirmar antes de avanzar.
- Los criterios con "No" indican areas que deben corregirse en los bloques anteriores (F2.1, F2.2, F2.3).
- Bloque **no opcional** (`optional = False`).

## 8. Esquema JSON de Respuesta

### Respuesta PROMPT_CHECKLIST_F2:
```json
{
  "Checklist_F2": {
    "OG_formulado_desde_VDP": "Si | No",
    "Solucion_aborda_causas": "Si | No",
    "OEs_son_resultados": "Si | No",
    "OEs_cubren_causas": "Si | No",
    "VD_coherente_con_VDP": "Si | No",
    "VIs_coherentes": "Si | No",
    "Medibilidad_definida": "Si | No"
  }
}
```

### Datos del formulario (get_data):
```json
{
  "checklist": {
    "OG_formulado_desde_VDP": "Si | No",
    "Solucion_aborda_causas": "Si | No",
    "OEs_son_resultados": "Si | No",
    "OEs_cubren_causas": "Si | No",
    "VD_coherente_con_VDP": "Si | No",
    "VIs_coherentes": "Si | No",
    "Medibilidad_definida": "Si | No",
    "observaciones": "string (texto libre)"
  }
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario custom con labels y observaciones)
- **Tipo de interaccion**: **Confirmacion** - el usuario revisa los resultados de la validacion
- **Campos presentados**:

| Campo | Tipo | Descripcion |
|---|---|---|
| 7 criterios | `CTkLabel` (text) + `CTkLabel` (Si/No, bold, accent) | Cada criterio en una fila horizontal |
| Observaciones | `CTkTextbox` (h=80) | Campo de texto libre para notas adicionales |

- **Layout**: Cada criterio se muestra como una fila con:
  - Label izquierdo: descripcion del criterio (font body, text_primary)
  - Label derecho: valor Si/No (font body_bold, accent color)

- **Flujo de confirmacion**:
  1. El usuario ejecuta la validacion (boton "Generar con IA")
  2. La IA evalua los 7 criterios y devuelve Si/No para cada uno
  3. Los resultados se muestran en la UI
  4. El usuario puede agregar observaciones
  5. El usuario confirma para completar el bloque y desbloquear F3
  6. Si hay criterios con "No", el usuario debe volver a F2.1/F2.2/F2.3 para corregir

- **Pre-llenado**: Se carga desde CHECKLIST_F2 del bus o desde draft guardado.

## 10. Dependencias de Servicios

- `AIService` - Para ejecutar la validacion de coherencia

No usa `RAGService` (rag_sources = []).

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase2` (PROMPT_CHECKLIST_F2)
- `formulador.ui.theme` (COLORS, FONTS, PADDING - solo en build_ui)
