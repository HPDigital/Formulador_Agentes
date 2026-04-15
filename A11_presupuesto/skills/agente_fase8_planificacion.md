# Sub-Agente: Fase 8 — Presupuesto y Cronograma

## Responsabilidad
Generar el presupuesto oficial EU formato A.3, el cronograma Gantt del proyecto, y la tabla de recursos humanos con costos. Al completarse, el DataBus contiene los 3 instrumentos de planificación operativa que completan el paquete de solicitud.

## Skills que orquesta (en orden)

1. `skill_f81_presupuesto.md` — F8.1: Presupuesto A.3
2. `skill_f82_gantt.md` — F8.2: Cronograma Gantt
3. `skill_f83_rrhh.md` — F8.3: Recursos Humanos

## Flujo de ejecución interno

```
F8.1 (autónomo: IA genera presupuesto A.3)
  → IA: partidas detalladas por actividad
  → Reglas EU: descripción con DETALLE, qty+valor_unitario, redondeo centimo
  → Personal parcial: % junto a qty
  → Dietas con PAÍS
  → Equipamiento: separar compra/alquiler
  → Servicios: NO suma alzada
  → Indirectos ≤7%, contingencia ≤5%
  → Comunicación/visibilidad presupuestados
  → validar: coherencia con F5.3

  → F8.2 (autónomo: IA genera Gantt)
    → IA: duración en MESES
    → Meses 1-3: preparación/LB
    → Últimos 2-3: evaluación final + cierre
    → Transversales: gestión proyecto, M&E, visibilidad
    → validar: duración ≤ límite convocatoria

    → F8.3 (autónomo: IA genera tabla RRHH)
      → IA: roles con perfil, dedicación, meses, coste
      → Costos referencia Bolivia reales
      → Conversión BOB→EUR con tasa oficial
      → validar: coherencia con presupuesto F8.1

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.F5_COSTOS_UNITARIOS` | `dict` | Costos integrales F5 |
| `Keys.F5_ACTIVIDADES` | `dict` | Actividades F5 |
| `Keys.F5_PRESUPUESTO_INTEGRAL` | `dict` | Presupuesto integral |
| `Keys.DURACION_MESES` | `int` | Duración del proyecto |
| `Keys.COSTOS_REFERENCIA` | `dict` | Costos referencia Bolivia |
| `Keys.TASA_CAMBIO_EUR` | `float` | Tasa BOB→EUR |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.F8_PRESUPUESTO` | `dict` | Presupuesto A.3: actividades con categoría, descripción, unidad, cantidad, coste_unitario, total |
| `Keys.F8_GANTT` | `dict` | Gantt: duración_meses + actividades con código, mes_inicio, mes_fin, cronograma[] |
| `Keys.F8_RRHH` | `dict` | RRHH: roles con perfil, dedicación, meses, coste_mensual_eur, total_eur |
| `Keys.PRESUPUESTO_XLSX` | `str` | Path al Excel presupuesto |
| `Keys.CRONOGRAMA_XLSX` | `str` | Path al Excel cronograma |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Presupuesto + Gantt + RRHH completos y coherentes
- `ERROR_VALIDACION`: "Presupuesto excede límite EU" / "Duración Gantt > límite convocatoria"
- `PROGRESO`: 0% → 33% (F8.1) → 67% (F8.2) → 100% (F8.3)

## Gates de Calidad (checkpoints)

1. **Post-F8.1**: Cada partida tiene descripción detallada, qty × valor_unitario; indirectos ≤7%; contingencia ≤5%; total coherente con F5.3
2. **Post-F8.2**: Duración ≤ límite convocatoria; meses 1-3 = preparación; últimos 2-3 = cierre; transversales presentes
3. **Post-F8.3**: Todos los roles con coste mensual EUR; costos referencia Bolivia citados; coherencia con F8.1
4. **Gate Final**: 3 keys de datos + 2 artefactos XLSX en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- Ninguno obligatorio — F8 se genera a partir de datos anteriores

### Datos que genera autónomamente:
- **F8.1**: Presupuesto A.3 completo
- **F8.2**: Cronograma Gantt
- **F8.3**: Tabla RRHH con costos

### Datos que genera y pide confirmación:
- Ninguno en flujo normal — validación programática

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 10,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.F8_PRESUPUESTO`
  - `Keys.F8_GANTT`
  - `Keys.F8_RRHH`
  - `Keys.PRESUPUESTO_XLSX`
  - `Keys.CRONOGRAMA_XLSX`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f81_presupuesto | autonomous | Ejecutar sin input |
| skill_f82_gantt | autonomous | Ejecutar sin input |
| skill_f83_rrhh | autonomous | Ejecutar sin input |
