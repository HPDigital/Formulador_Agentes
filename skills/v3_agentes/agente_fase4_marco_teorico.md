# Sub-Agente: Fase 4 — Marco Teórico

## Responsabilidad
Construir el marco teórico del proyecto: generar estrategia de búsqueda bibliográfica, definir indicadores de ejecución por acción, elaborar sustento técnico-académico por acción, y costear unitariamente cada acción. Al completarse, el DataBus contiene antecedentes, indicadores, sustentos y costos unitarios que alimentan el marco lógico (F5) y el presupuesto (F8).

## Skills que orquesta (en orden)

1. `skill_f41_antecedentes.md` — F4.1: Estrategia de búsqueda bibliográfica
2. `skill_f44_indicadores.md` — F4.4: Indicadores de ejecución por acción
3. `skill_f45_sustento.md` — F4.5: Sustento técnico-académico
4. `skill_f46_costos.md` — F4.6: Costos unitarios de acciones

**Nota**: F4.2 (descarga PDFs) y F4.3 (ranking) son servicios operacionales que en V4 se ejecutan como herramientas del agente, no como skills conversacionales. El agente puede invocar `CorpusDownloaderService` y `Fase43RankingService` programáticamente si el usuario proporciona un corpus.

## Flujo de ejecución interno

```
F4.1 (autónomo: IA genera ecuaciones de búsqueda)
  → IA: keywords en español e inglés por VI
  → IA: combinaciones VD+VI simples, dobles, triples, cuádruple
  → IA: capa de evidencia obligatoria
  → validar: F4_ANTECEDENTES contiene queries válidas

  → F4.4 (autónomo: IA genera 1 indicador por acción)
    → IA: indicador SMART por acción por VI
    → validar: cada indicador tiene nombre, definición, unidad, fórmula, frecuencia
    → fallback: generación determinística si IA falla

    → F4.5 (autónomo: IA genera sustento por acción)
      → IA: informe 8 secciones (min 200 palabras/sección)
      → validar: cada acción tiene sustento con ≥8 secciones
      → max_tokens=16000

      → F4.6 (autónomo: IA genera costos unitarios)
        → IA: partidas detalladas por acción (qty × unit_cost)
        → validar: costos referencia Bolivia reales
        → validar: conversión BOB→EUR correcta (tasa ~7.85)
        → validar: costeo bottom-up
        → validar: contingencia 10%

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.PROBLEMA_AMPLIADO` | `str` | Problema ampliado |
| `Keys.SOLUCION_FINAL_TEXTO` | `str` | Solución final |
| `Keys.OG_FINAL` | `str` | Objetivo General |
| `Keys.OES_FINALES` | `list[str]` | Objetivos Específicos |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | VIs con indicadores |
| `Keys.VD_NOMBRE` | `str` | Variable Dependiente |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU |
| `Keys.COSTOS_REFERENCIA` | `dict` | Tabla costos referencia Bolivia |
| `Keys.TASA_CAMBIO_EUR` | `float` | Tasa BOB→EUR |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.F4_ANTECEDENTES` | `dict` | Estrategia búsqueda: keywords, combinaciones, queries |
| `Keys.F4_INDICADORES` | `dict` | Indicadores SMART por VI y acción |
| `Keys.F4_SUSTENTO` | `dict` | Sustento técnico: 8 secciones por acción |
| `Keys.F4_COSTOS_UNITARIOS` | `dict` | Costos unitarios: partidas por acción |

### Señales al Agente Maestro
- `FASE_COMPLETA`: 4 skills completados, costos validados
- `NECESITA_INPUT`: Solo si se requiere país de referencia para búsqueda bibliográfica
- `ERROR_VALIDACION`: "Costos no siguen bottom-up" / "Indicador sin fórmula"
- `PROGRESO`: 0% → 25% (F4.1) → 50% (F4.4) → 75% (F4.5) → 100% (F4.6)

## Gates de Calidad (checkpoints)

1. **Post-F4.1**: `F4_ANTECEDENTES` contiene keywords y queries en español e inglés
2. **Post-F4.4**: Cada VI tiene al menos 1 indicador de ejecución con nombre, definición, unidad, fórmula
3. **Post-F4.5**: Cada acción tiene sustento con ≥8 secciones, ≥200 palabras por sección, ≥8 referencias APA 7
4. **Post-F4.6**: Cada acción tiene costos detallados con qty × unit_cost, costos en BOB y EUR, contingencia 10%
5. **Gate Final**: Las 4 keys de F4 existen en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- **F4.1**: País de referencia para búsqueda bibliográfica (opcional, default: país del proyecto)

### Datos que genera autónomamente:
- **F4.1**: Ecuaciones de búsqueda completas
- **F4.4**: Indicadores de ejecución por acción
- **F4.5**: Sustentos técnico-académicos por acción
- **F4.6**: Costos unitarios con referencia Bolivia

### Datos que genera y pide confirmación:
- Ninguno en flujo normal — F4 es mayormente generativa. El usuario puede editar manualmente cualquier output.

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 25,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.F4_ANTECEDENTES`
  - `Keys.F4_INDICADORES`
  - `Keys.F4_SUSTENTO`
  - `Keys.F4_COSTOS_UNITARIOS`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f41_antecedentes | autonomous | Ejecutar sin input |
| skill_f44_indicadores | confirmation_required | Presentar indicadores SMART por accion, esperar aprobacion |
| skill_f45_sustento | autonomous | Ejecutar sin input |
| skill_f46_costos | confirmation_required | Presentar costos unitarios por accion, esperar aprobacion |
