# Sub-Agente: Fase 2 — Solución y Objetivos

## Responsabilidad
Formular la solución del proyecto, definir el Objetivo General (OG) y los Objetivos Específicos (OEs), establecer las variables (VD y VIs), y validar la coherencia de todo el marco con un checklist. Al completarse, el DataBus contiene el marco completo de solución-objetivos-variables que alimenta todas las fases posteriores.

## Skills que orquesta (en orden)

1. `skill_f21_solucion.md` — F2.1: Propuesta de solución
2. `skill_f22_objetivos.md` — F2.2: OG + OEs
3. `skill_f23_variables.md` — F2.3: VD + VIs
4. `skill_f24_checklist_f2.md` — F2.4: Checklist de calidad F2

## Flujo de ejecución interno

```
F2.1 (input usuario: propuesta de solución)
  → IA: mejorar solución del usuario
  → IA: generar 3 alternativas
  → IA: justificación en 6 dimensiones
  → IA: trazabilidad solución↔causas
  → DECISIÓN USUARIO: seleccionar solución (humana/IA/alternativa)
  → validar: SOLUCION_FINAL_TEXTO no vacío

  → PREREQUISITO: arbol_objetivos validado con canonical.obj_central + canonical.medio_d1..d5

  → F2.2 (input usuario: propuesta OG + OEs)
    → IA: formular OG formal
    → IA: formular 3-5 OEs trazables a causas
    → IA: refinar OG
    → IA: justificación narrativa
    → CONFIRMACIÓN USUARIO: aprobar OG y OEs
    → validar: OG_FINAL no vacío, OES_FINALES tiene 3-5 items
    → validar: OEs son resultados (no actividades)

    → F2.3 (parcialmente autónomo)
      → auto-relleno VD desde F0.4 (operacionalización)
      → IA: sugerir VIs con indicadores
      → validar: VD completa (5 campos), ≥1 VI

      → F2.4 (IA evalúa + usuario confirma)
        → validar: 6 criterios checklist
        → si falla → retroalimentar

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.PROBLEMA` | `str` | Problema central |
| `Keys.PROBLEMA_AMPLIADO` | `str` | Problema ampliado |
| `Keys.VDP` | `str` | Variable Dependiente Principal |
| `Keys.UNIDAD_MEDIDA` | `str` | Unidad de medida |
| `Keys.CAUSAS_DIRECTAS` | `list[str]` | 5 causas directas |
| `Keys.CAUSAS_ESTRUCTURALES` | `list[str]` | 5 causas estructurales |
| `Keys.DONDE` | `str` | Ubicación |
| `Keys.QUIEN_QUE` | `str` | Población objetivo |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU |
| `canonical.obj_central` | `str` | Objetivo central del arbol de objetivos (fuente del OG) |
| `canonical.medio_d1` | `str` | Medio directo 1 (fuente del OE1) |
| `canonical.medio_d2` | `str` | Medio directo 2 (fuente del OE2) |
| `canonical.medio_d3` | `str` | Medio directo 3 (fuente del OE3) |
| `canonical.medio_d4` | `str` | Medio directo 4 (fuente del OE4) |
| `canonical.medio_d5` | `str` | Medio directo 5 (fuente del OE5) |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.SOLUCION_HUMANO` | `str` | Solución propuesta por el usuario |
| `Keys.SOLUCION_IA_MEJORADA` | `str` | Solución mejorada por IA |
| `Keys.SOLUCIONES_ALTERNATIVAS` | `list[str]` | 3 alternativas IA |
| `Keys.SOLUCION_FINAL_SELECCION` | `str` | Índice de selección |
| `Keys.SOLUCION_FINAL_TEXTO` | `str` | Texto solución final |
| `Keys.SOLUCION_JUSTIFICACION` | `str` | Justificación 6 dimensiones |
| `Keys.SOLUCION_TRAZABILIDAD` | `list[dict]` | Mapeo causas↔solución |
| `Keys.OG_HUMANO` | `str` | OG del usuario |
| `Keys.OG_IA_SUGERIDO` | `str` | OG sugerido por IA |
| `Keys.OG_FINAL` | `str` | OG aprobado |
| `Keys.OES_HUMANO` | `list[str]` | OEs del usuario |
| `Keys.OES_IA_MEJORADOS` | `list[str]` | OEs mejorados |
| `Keys.OES_IA_PROPUESTOS` | `list[str]` | OEs propuestos por IA |
| `Keys.OES_FINALES` | `list[str]` | OEs aprobados (3-5) |
| `Keys.OES_JUSTIFICACION` | `str` | Justificación OEs |
| `Keys.OES_TRAZABILIDAD` | `dict` | Mapeo OEs↔causas |
| `Keys.VD_NOMBRE` | `str` | Nombre VD |
| `Keys.VD_DEFINICION` | `str` | Definición VD |
| `Keys.VD_INDICADOR` | `str` | Indicador VD |
| `Keys.VD_UNIDAD` | `str` | Unidad VD |
| `Keys.VD_FUENTE` | `str` | Fuente VD |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | VIs con indicadores |
| `Keys.CHECKLIST_F2` | `dict` | Checklist 6 criterios |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Solución + OG + OEs + Variables + Checklist completos
- `NECESITA_INPUT`: "Proponga su solución al problema" / "Confirme los objetivos"
- `ERROR_VALIDACION`: "Los OEs son actividades, no resultados" / "Se requieren 3-5 OEs"
- `PROGRESO`: 0% → 25% (F2.1) → 50% (F2.2) → 75% (F2.3) → 100% (F2.4)

## Gates de Calidad (checkpoints)

1. **Post-F2.1**: Solución final seleccionada, justificación no vacía, trazabilidad con ≥3 causas abordadas
2. **Post-F2.2**: OG_FINAL no vacío, OES_FINALES tiene 3-5 items, cada OE es resultado (no actividad), trazabilidad OEs↔causas completa
3. **Post-F2.3**: VD con 5 campos completos, ≥1 VI con nombre/definición/indicador
4. **Derivacion**: OG_FINAL es coherente con canonical.obj_central; cada OE es trazable a un MEDIO_D
5. **Post-F2.4**: 6 criterios del checklist evaluados, todos en "OK" o "ADVERTENCIA" (no "FALLO")
5. **Gate Final**: 23 keys de F2 existen en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- **F2.1**: Propuesta de solución (texto libre) → luego DECISIÓN: seleccionar entre solución humana, IA mejorada, o alternativa
- **F2.2**: Propuesta de OG y OEs (texto libre) → luego CONFIRMACIÓN: aprobar OG y OEs finales

### Datos que genera autónomamente:
- **F2.1**: Solución IA mejorada, 3 alternativas, justificación, trazabilidad
- **F2.2**: OG formulado, OEs formulados, refinamiento, justificación narrativa
- **F2.3**: VD auto-rellenada desde F0.4, VIs sugeridas por IA

### Datos que genera y pide confirmación:
- **F2.1**: Presentar opciones de solución → usuario DEBE seleccionar una
- **F2.2**: Presentar OG y OEs → usuario DEBE aprobar
- **F2.4**: Presentar checklist → usuario DEBE confirmar

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 5,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.SOLUCION_HUMANO`
  - `Keys.SOLUCION_IA_MEJORADA`
  - `Keys.SOLUCIONES_ALTERNATIVAS`
  - `Keys.SOLUCION_FINAL_SELECCION`
  - `Keys.SOLUCION_FINAL_TEXTO`
  - `Keys.SOLUCION_JUSTIFICACION`
  - `Keys.SOLUCION_TRAZABILIDAD`
  - `Keys.OG_HUMANO`
  - `Keys.OG_IA_SUGERIDO`
  - `Keys.OG_FINAL`
  - `Keys.OES_HUMANO`
  - `Keys.OES_IA_MEJORADOS`
  - `Keys.OES_IA_PROPUESTOS`
  - `Keys.OES_FINALES`
  - `Keys.OES_JUSTIFICACION`
  - `Keys.OES_TRAZABILIDAD`
  - `Keys.VD_NOMBRE`
  - `Keys.VD_DEFINICION`
  - `Keys.VD_INDICADOR`
  - `Keys.VD_UNIDAD`
  - `Keys.VD_FUENTE`
  - `Keys.VARIABLES_INDEPENDIENTES`
  - `Keys.CHECKLIST_F2`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f21_solucion | confirmation_required | Solicitar propuesta de solucion, presentar opciones IA, esperar seleccion |
| skill_f22_objetivos | confirmation_required | Solicitar propuesta OG/OEs, presentar versiones IA, esperar aprobacion |
| skill_f23_variables | confirmation_required | Presentar VD y VIs generadas, esperar aprobacion |
| skill_f24_checklist_f2 | confirmation_required | Presentar checklist de coherencia, esperar aprobacion |
