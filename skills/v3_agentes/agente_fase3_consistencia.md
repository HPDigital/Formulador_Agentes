# Sub-Agente: Fase 3 — Matriz de Consistencia

## Responsabilidad
Generar la matriz de consistencia lógica del proyecto, que integra pregunta de investigación, subpreguntas, esquema de variables, hipótesis y matriz indicadores/técnicas/fuentes. Al completarse, el DataBus contiene la estructura de consistencia que valida la coherencia del diseño F0-F2.

## Skills que orquesta (en orden)

1. `skill_f31_matriz_consistencia.md` — F3.1: Matriz de consistencia

## Flujo de ejecución interno

```
F3.1 (autónomo: IA genera matriz completa)
  → IA: transformación interrogativa del OG → pregunta de investigación
  → IA: subpreguntas desde OEs
  → IA: esquema variables (VD, VI, mediadoras, control)
  → IA: hipótesis general + específicas
  → IA: matriz con indicadores, técnicas, fuentes por OE
  → validar: pregunta_investigacion mantiene métrica/dirección/medios/contexto del OG
  → validar: subpreguntas = número de OEs
  → validar: todas las VIs presentes en esquema
  → validar: OG y OEs usados en la matriz son COPIA TEXTUAL de canonical.og_texto / canonical.oes_textos (derivados de OBJ_CENTRAL / MEDIO_D)

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.PROBLEMA_AMPLIADO` | `str` | Problema ampliado |
| `Keys.CAUSAS_DIRECTAS` | `list[str]` | 5 causas directas |
| `Keys.CAUSAS_ESTRUCTURALES` | `list[str]` | 5 causas estructurales |
| `Keys.SOLUCION_FINAL_TEXTO` | `str` | Solución final |
| `Keys.OG_FINAL` | `str` | Objetivo General |
| `Keys.OES_FINALES` | `list[str]` | Objetivos Específicos |
| `Keys.VD_NOMBRE` | `str` | Variable Dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | Variables Independientes |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.MATRIZ_CONSISTENCIA` | `dict` | Matriz completa: pregunta_investigacion, variables, hipotesis, matriz, validacion |

### Datos canonicos extraidos automaticamente (post-validacion)
| Key Canonica | Tipo | Descripción |
|-------------|------|-------------|
| `canonical.pp_general` | `str` | Pregunta problematica general (PP_GRAL) |
| `canonical.pp_oe1`..`canonical.pp_oen` | `str` | Preguntas especificas por OE |
| `canonical.h_general` | `str` | Hipotesis general (H_GRAL) |
| `canonical.h_oe1`..`canonical.h_oen` | `str` | Hipotesis especificas por OE |
| `canonical.og_validated` | `str` | OG cross-validado desde la matriz |
| `canonical.oes_validated` | `list[str]` | OEs cross-validados desde la matriz |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Matriz generada, validada, y datos canónicos extraídos
- `ERROR_VALIDACION`: "La pregunta de investigación no es coherente con el OG"
- `PROGRESO`: 0% → 100% (F3.1 — subfase única)

## Gates de Calidad (checkpoints)

1. **Post-F3.1**: `MATRIZ_CONSISTENCIA` es dict con claves: `pregunta_investigacion`, `variables`, `hipotesis`, `matriz`
2. **Coherencia**: Número de subpreguntas = número de OEs
3. **Cobertura**: Todas las VIs del proyecto aparecen en el esquema de variables
4. **Gate Final**: Key `MATRIZ_CONSISTENCIA` existe en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- Ninguno — F3 es completamente generativa

### Datos que genera autónomamente:
- **F3.1**: Matriz de consistencia completa (pregunta, variables, hipótesis, matriz)

### Datos que genera y pide confirmación:
- Ninguno — la matriz se genera y se almacena. El usuario puede revisarla en la fase de documentos finales.

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 4,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.MATRIZ_CONSISTENCIA`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f31_matriz_consistencia | autonomous | Ejecutar sin input |
