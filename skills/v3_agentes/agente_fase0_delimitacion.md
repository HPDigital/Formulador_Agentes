# Sub-Agente: Fase 0 — Delimitación del Problema

## Responsabilidad
Delimitar el problema de investigación/intervención en todas sus dimensiones: geográfica (dónde), poblacional (con quién/qué), conceptual (problema central y ampliado) y metodológica (operacionalización en Variable Dependiente Principal medible). Al completarse, el DataBus contiene toda la base para construir el árbol de problemas en F1.

## Skills que orquesta (en orden)

1. `skill_f01_donde.md` — F0.1: Ámbito geográfico
2. `skill_f02_quien.md` — F0.2: Población/beneficiarios
3. `skill_f03_problema.md` — F0.3: Problema central
4. `skill_f04_operacionalizacion.md` — F0.4: Operacionalización VDP en 6 pasos

## Flujo de ejecución interno

```
F0.1 (input usuario: país, departamento, provincia, cantón)
  → validar: DONDE compuesto no vacío
  → F0.2 (input usuario: población objetivo, enfoque temático)
    → validar: QUIEN_QUE no vacío
    → F0.3 (input usuario: problema central 1 línea)
      → IA: refinar problema (10-20 palabras medibles)
      → IA: ampliar problema (50-100 palabras con contexto)
      → validar: validar_no_soluciones(PROBLEMA)
      → validar: PROBLEMA_AMPLIADO longitud 50-100 palabras
      → F0.4 (6 pasos secuenciales IA-asistidos)
        → Paso 1: Fenómeno observable
        → Paso 2: VDP (nombre técnico)
        → Paso 3: Unidad de medida
        → Paso 4: Unidad de análisis
        → Paso 5: Opciones de medición (2-4 métodos)
        → Paso 6: Justificación de la VDP
        → validar: 6 campos completos

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.EU_DATOS` | `dict` | Zonas geográficas elegibles de la convocatoria |
| `Keys.EU_LINEAMIENTOS` | `dict` | Criterios sectoriales para adecuación EU |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU para inyectar en prompts |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.PAIS` | `str` | País del proyecto |
| `Keys.F0_DEPARTAMENTO` | `str` | Departamento de intervención |
| `Keys.F0_PROVINCIA` | `str` | Provincia de intervención |
| `Keys.F0_CANTON` | `str` | Cantón de intervención |
| `Keys.DONDE` | `str` | Ubicación completa (texto compuesto) |
| `Keys.QUIEN_QUE` | `str` | Población objetivo y enfoque temático |
| `Keys.PROBLEMA` | `str` | Problema central (10-20 palabras) |
| `Keys.PROBLEMA_AMPLIADO` | `str` | Problema ampliado con contexto (50-100 palabras) |
| `Keys.FENOMENO_OBSERVABLE` | `str` | Fenómeno observable del problema |
| `Keys.VDP` | `str` | Variable Dependiente Principal |
| `Keys.UNIDAD_MEDIDA` | `str` | Unidad de medida de la VDP |
| `Keys.UNIDAD_ANALISIS` | `str` | Unidad de análisis |
| `Keys.OPCIONES_MEDICION` | `str` | Opciones de medición (JSON list) |
| `Keys.JUSTIFICACION_VARIABLE` | `str` | Justificación de la VDP |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Los 4 skills completados, validaciones pasadas
- `NECESITA_INPUT`: "Indique país y ubicación" / "Describa la población objetivo" / "Enuncie el problema central"
- `ERROR_VALIDACION`: "El problema contiene palabras de solución prohibidas: [lista]"
- `PROGRESO`: 0% → 25% (F0.1) → 50% (F0.2) → 75% (F0.3) → 100% (F0.4)

## Gates de Calidad (checkpoints)

1. **Post-F0.1**: `DONDE` es string no vacío que incluye al menos país y departamento
2. **Post-F0.2**: `QUIEN_QUE` describe población y enfoque (longitud > 20 caracteres)
3. **Post-F0.3**: `PROBLEMA` pasa `validar_no_soluciones()` (0 de las 14 palabras prohibidas); `PROBLEMA_AMPLIADO` tiene 50-100 palabras
4. **Post-F0.4**: Los 6 campos de operacionalización están completos y no vacíos
5. **Gate Final**: Todas las 14 keys existen en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- **F0.1**: País, departamento, provincia, cantón (selección/texto)
- **F0.2**: Descripción de población objetivo y enfoque temático (texto libre)
- **F0.3**: Problema central en 1 línea (texto libre)

### Datos que genera autónomamente:
- **F0.3**: Refinamiento del problema a 10-20 palabras medibles (IA)
- **F0.3**: Ampliación del problema a 50-100 palabras con contexto geográfico e histórico (IA)
- **F0.4**: Los 6 pasos de operacionalización se generan con IA, cada uno basado en el anterior

### Datos que genera y pide confirmación:
- **F0.3**: El problema refinado por IA — el usuario puede editar antes de confirmar
- **F0.4**: Cada paso de operacionalización — el usuario puede editar la sugerencia IA

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 3,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.PAIS`
  - `Keys.F0_DEPARTAMENTO`
  - `Keys.F0_PROVINCIA`
  - `Keys.F0_CANTON`
  - `Keys.DONDE`
  - `Keys.QUIEN_QUE`
  - `Keys.PROBLEMA`
  - `Keys.PROBLEMA_AMPLIADO`
  - `Keys.FENOMENO_OBSERVABLE`
  - `Keys.VDP`
  - `Keys.UNIDAD_MEDIDA`
  - `Keys.UNIDAD_ANALISIS`
  - `Keys.OPCIONES_MEDICION`
  - `Keys.JUSTIFICACION_VARIABLE`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f01_donde | input_required | Solicitar pais, departamento, provincia, canton al usuario |
| skill_f02_quien | input_required | Solicitar descripcion de poblacion objetivo al usuario |
| skill_f03_problema | confirmation_required | Presentar problema refinado por IA, esperar aprobacion |
| skill_f04_operacionalizacion | confirmation_required | Presentar cada paso de operacionalizacion, esperar aprobacion |
