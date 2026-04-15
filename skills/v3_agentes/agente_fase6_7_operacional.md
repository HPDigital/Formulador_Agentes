# Sub-Agente: Fases 6 y 7 — Operacionalización y Marco Lógico Oficial

## Responsabilidad
Generar la matriz de operacionalización de variables (cómo se medirán VD y VIs) y el Marco Lógico Oficial formato A.2 de la UE (Excel exportable). Al completarse, el DataBus contiene la operacionalización completa y el marco lógico oficial listo para la solicitud.

## Skills que orquesta (en orden)

1. `skill_f61_operacionalizacion.md` — F6.1: Matriz de operacionalización de variables
2. `skill_f71_marco_logico_oficial.md` — F7.1: Marco Lógico Oficial A.2 (Excel)

## Flujo de ejecución interno

```
F6.1 (autónomo: IA genera matriz operacionalización)
  → IA: por cada variable (VD + VIs):
    - definición conceptual y operacional
    - dimensión, indicador con unidad
    - método medición, instrumento recolección
    - frecuencia (LB/monitoreo/MF)
    - fuente datos, responsable
  → validar: solo indicadores cuantitativos (prohibido opiniones no estructuradas)
  → validar: todas las variables del proyecto presentes

  → F7.1 (autónomo: IA genera marco lógico oficial)
    → IA: Tabla 1 (Logframe): 8 columnas
      - Resultados | Cadena Resultados | Indicador | Valor Base | Objetivo | Valor Final | Fuente | Supuestos
      - Niveles: impacto / efectos / productos
    → IA: Tabla 2 (Actividades):
      - Productos | Actividades | Insumos/Importes | Supuestos
    → validar: usa indicadores de F4.4 (NO inventa nuevos)
    → validar: usa costos de F4.6 + F5.2
    → exportar: Excel .xlsx via openpyxl

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.VD_NOMBRE` | `str` | Variable Dependiente |
| `Keys.VD_DEFINICION` | `str` | Definición VD |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | VIs |
| `Keys.F4_INDICADORES` | `dict` | Indicadores de ejecución |
| `Keys.F5_LOGFRAME` | `dict` | Logframe de F5 |
| `Keys.F5_ACTIVIDADES` | `dict` | Actividades de F5 |
| `Keys.F4_COSTOS_UNITARIOS` | `dict` | Costos F4 |
| `Keys.OG_FINAL` | `str` | Objetivo General |
| `Keys.OES_FINALES` | `list[str]` | Objetivos Específicos |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.F6_MATRIZ_OPERACIONALIZACION` | `dict` | Matriz: definiciones, indicadores, métodos, frecuencia |
| `Keys.F7_MARCO_LOGICO` | `dict` | Marco lógico oficial: logframe + actividades |
| `Keys.MARCO_LOGICO_XLSX` | `str` | Path al archivo Excel A.2 generado |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Operacionalización + Marco oficial generados y exportados
- `ERROR_VALIDACION`: "Indicador X de F7 no proviene de F4.4" / "Variable Y falta en operacionalización"
- `PROGRESO`: 0% → 50% (F6.1) → 100% (F7.1)

## Gates de Calidad (checkpoints)

1. **Post-F6.1**: Todas las variables (VD + VIs) presentes; cada una con definición conceptual, operacional, indicador, método, instrumento, frecuencia; solo indicadores cuantitativos
2. **Post-F7.1**: Tabla Logframe con 3 niveles (impacto, efectos, productos); Tabla Actividades completa; indicadores provienen de F4.4; costos coherentes con F4.6+F5.2; Excel exportado
3. **Gate Final**: 2 keys de datos + 1 artefacto XLSX en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- Ninguno — F6 y F7 son completamente generativas

### Datos que genera autónomamente:
- **F6.1**: Matriz de operacionalización completa
- **F7.1**: Marco lógico oficial + Excel A.2

### Datos que genera y pide confirmación:
- Ninguno en flujo normal

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 14,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.F6_MATRIZ_OPERACIONALIZACION`
  - `Keys.F7_MARCO_LOGICO`
  - `Keys.MARCO_LOGICO_XLSX`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f61_operacionalizacion | autonomous | Ejecutar sin input |
| skill_f71_marco_logico_oficial | autonomous | Ejecutar sin input |
