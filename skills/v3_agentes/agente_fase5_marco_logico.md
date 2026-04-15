# Sub-Agente: Fase 5 — Marco Lógico

## Responsabilidad
Construir el marco lógico completo del proyecto: logframe EU de 4 niveles, matriz de actividades detallada con cronograma, y presupuesto integral consolidado (costos directos + transversales + contingencia). Al completarse, el DataBus contiene la estructura lógica y financiera que alimenta F7 (marco oficial), F8 (presupuesto A.3) y F11 (documentos finales).

## Skills que orquesta (en orden)

1. `skill_f51_logframe.md` — F5.1: Logframe UE 4 niveles
2. `skill_f52_actividades.md` — F5.2: Matriz de actividades
3. `skill_f53_costos_integrales.md` — F5.3: Costos integrales del proyecto

## Flujo de ejecución interno

```
F5.1 (autónomo: IA genera logframe 4 niveles)
  → Cadena de derivacion: OG (from OBJ_CENTRAL) → OEs (from MEDIO_D1..D5) → Resultados (RE_OE1..5) → Actividades
  → IA: OG → OE → Resultados → Actividades
  → Columnas: Lógica | Indicadores QQTT | Fuentes | Supuestos
  → validar: 4 niveles presentes, indicadores con cantidad/calidad/tiempo/target
  → validar: lógica vertical (si→entonces) coherente

  → F5.2 (autónomo: IA genera matriz actividades)
    → IA: código, descripción, medios, costes, cronograma, responsable
    → validar: 100% acciones de F4.3 incluidas (NO fusionar/consolidar)
    → validar: cada actividad tiene código, cronograma, costo

    → F5.3 (autónomo: IA consolida presupuesto integral)
      → IA: F4.6 + personal transversal + mediciones LB/MF + admin + M&E + indirectos + contingencia
      → validar: Total F5.3 >= Total F4.6 (coherencia presupuestal)
      → validar: Contingencia 5% solo sobre transversales (acciones directas ya tienen 10%)
      → validar: Categorías obligatorias presentes

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.OG_FINAL` | `str` | Objetivo General |
| `Keys.OES_FINALES` | `list[str]` | Objetivos Específicos |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | VIs |
| `Keys.F4_INDICADORES` | `dict` | Indicadores de ejecución |
| `Keys.F4_SUSTENTO` | `dict` | Sustentos técnicos |
| `Keys.F4_COSTOS_UNITARIOS` | `dict` | Costos unitarios F4 |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU |
| `Keys.COSTOS_REFERENCIA` | `dict` | Costos referencia Bolivia |
| `canonical.re_oe1` | `str` | Resultado esperado del OE1 |
| `canonical.re_oe2` | `str` | Resultado esperado del OE2 |
| `canonical.re_oe3` | `str` | Resultado esperado del OE3 |
| `canonical.re_oe4` | `str` | Resultado esperado del OE4 |
| `canonical.re_oe5` | `str` | Resultado esperado del OE5 |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.F5_LOGFRAME` | `dict` | Logframe 4 niveles + validación lógica |
| `Keys.F5_ACTIVIDADES` | `dict` | Actividades: código, medios, costes, cronograma |
| `Keys.F5_COSTOS_UNITARIOS` | `dict` | Costos integrales por categoría |
| `Keys.F5_PRESUPUESTO_INTEGRAL` | `dict` | Presupuesto total consolidado |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Logframe + actividades + presupuesto integral validados
- `ERROR_VALIDACION`: "Total F5.3 < Total F4.6" / "Faltan acciones de F4.3 en F5.2"
- `PROGRESO`: 0% → 33% (F5.1) → 67% (F5.2) → 100% (F5.3)

## Gates de Calidad (checkpoints)

1. **Post-F5.1**: Logframe tiene 4 niveles (OG, OE, Resultados, Actividades), indicadores QQTT, fuentes verificación, supuestos
2. **Post-F5.2**: 100% acciones incluidas, cada actividad numerada (1.1, 1.2, 2.1...), cronograma en meses, costes estimados
3. **Post-F5.3**: Total F5.3 ≥ Total F4.6; categorías obligatorias: personal_tecnico, personal_administrativo, materiales_insumos, equipamiento, logistica_transporte, mediciones_evaluacion, costes_indirectos, contingencia; contingencia 5% solo sobre transversales
4. **Gate Final**: 4 keys de F5 existen en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- Ninguno obligatorio — F5 es generativa

### Datos que genera autónomamente:
- **F5.1**: Logframe completo
- **F5.2**: Matriz de actividades con cronograma
- **F5.3**: Presupuesto integral consolidado

### Datos que genera y pide confirmación:
- Ninguno en flujo normal — los datos se validan programáticamente

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 12,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.F5_LOGFRAME`
  - `Keys.F5_ACTIVIDADES`
  - `Keys.F5_COSTOS_UNITARIOS`
  - `Keys.F5_PRESUPUESTO_INTEGRAL`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f51_logframe | autonomous | Ejecutar sin input |
| skill_f52_actividades | autonomous | Ejecutar sin input |
| skill_f53_costos_integrales | autonomous | Ejecutar sin input |
