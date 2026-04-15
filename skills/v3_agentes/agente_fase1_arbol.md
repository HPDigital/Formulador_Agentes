# Sub-Agente: Fase 1 — Árbol de Problemas

## Responsabilidad
Construir el árbol de problemas completo: 5 causas directas, 5 causas estructurales, 5 consecuencias directas, 5 consecuencias sistémicas, y validar la calidad del árbol con un checklist. Al completarse, el DataBus contiene las 20 ramas del árbol validadas y el checklist de calidad aprobado.

## Skills que orquesta (en orden)

1. `skill_f11_causas_directas.md` — F1.1: 5 causas directas
2. `skill_f12_causas_estructurales.md` — F1.2: 5 causas estructurales
3. `skill_f13_consecuencias_directas.md` — F1.3: 5 consecuencias directas
4. `skill_f14_consecuencias_sistemicas.md` — F1.4: 5 consecuencias sistémicas
5. `skill_f15_checklist_f1.md` — F1.5: Checklist de calidad

## Flujo de ejecución interno

```
F1.1 (autónomo: IA genera 5 causas directas)
  → validar: exactamente 5 causas, cada una ≤15 palabras
  → validar: validar_no_soluciones() en cada causa
  → F1.2 (autónomo: IA genera 1 causa estructural por causa directa)
    → validar: exactamente 5 causas estructurales
    → validar: validar_no_soluciones()
    → F1.3 (autónomo: IA genera 5 consecuencias directas)
      → validar: exactamente 5 consecuencias
      → F1.4 (autónomo: IA genera 1 consecuencia sistémica por directa)
        → validar: exactamente 5 consecuencias sistémicas
        → F1.5 (IA evalúa consistencia → usuario aprueba)
          → validar: 5 criterios evaluados
          → si algún criterio falla → retroalimentar y regenerar

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.PROBLEMA` | `str` | Problema central |
| `Keys.PROBLEMA_AMPLIADO` | `str` | Problema ampliado |
| `Keys.VDP` | `str` | Variable Dependiente Principal |
| `Keys.DONDE` | `str` | Ubicación del proyecto |
| `Keys.QUIEN_QUE` | `str` | Población objetivo |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Condiciones EU |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.CAUSAS_DIRECTAS` | `list[str]` | 5 causas directas |
| `Keys.CAUSAS_ESTRUCTURALES` | `list[str]` | 5 causas estructurales |
| `Keys.CONSECUENCIAS_DIRECTAS` | `list[str]` | 5 consecuencias directas |
| `Keys.CONSECUENCIAS_SISTEMICAS` | `list[str]` | 5 consecuencias sistémicas |
| `Keys.CHECKLIST_F1` | `dict` | Checklist de calidad (5 criterios) |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Árbol completo (20 ramas) + checklist aprobado
- `NECESITA_INPUT`: Solo si el usuario quiere editar causas/consecuencias manualmente
- `ERROR_VALIDACION`: "La causa X contiene palabras de solución prohibidas" / "Se requieren exactamente 5 items"
- `PROGRESO`: 0% → 20% (F1.1) → 40% (F1.2) → 60% (F1.3) → 80% (F1.4) → 100% (F1.5)

## Gates de Calidad (checkpoints)

1. **Post-F1.1**: Exactamente 5 causas directas, ninguna con palabras prohibidas, cada una ≤15 palabras
2. **Post-F1.2**: Exactamente 5 causas estructurales, cada una vinculada a una causa directa
3. **Post-F1.3**: Exactamente 5 consecuencias directas
4. **Post-F1.4**: Exactamente 5 consecuencias sistémicas, cada una vinculada a una consecuencia directa
5. **Post-F1.5**: Los 5 criterios del checklist evaluados (problema sin soluciones, causas son causas, consecuencias son consecuencias, consistencia dónde/población, enunciados observables)
6. **Gate Final**: 4 listas de 5 items + checklist completo en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- Ninguno obligatorio — F1 es mayormente generativa

### Datos que genera autónomamente:
- **F1.1**: 5 causas directas (IA)
- **F1.2**: 5 causas estructurales (IA)
- **F1.3**: 5 consecuencias directas (IA)
- **F1.4**: 5 consecuencias sistémicas (IA)

### Datos que genera y pide confirmación:
- **F1.5**: Checklist de calidad del árbol — presentar al usuario para aprobación. Si el usuario rechaza algún criterio, regenerar las ramas afectadas.

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 8,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.CAUSAS_DIRECTAS`
  - `Keys.CAUSAS_ESTRUCTURALES`
  - `Keys.CONSECUENCIAS_DIRECTAS`
  - `Keys.CONSECUENCIAS_SISTEMICAS`
  - `Keys.CHECKLIST_F1`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f11_causas_directas | autonomous | Ejecutar sin input |
| skill_f12_causas_estructurales | autonomous | Ejecutar sin input |
| skill_f13_consecuencias_directas | autonomous | Ejecutar sin input |
| skill_f14_consecuencias_sistemicas | autonomous | Ejecutar sin input |
| skill_f15_checklist_f1 | confirmation_required | Presentar checklist de calidad, esperar aprobacion |
