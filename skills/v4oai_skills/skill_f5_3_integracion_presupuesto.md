---
name: skill_f5_3_integracion_presupuesto
skill_id: skill.f5_3.integracion_presupuesto
phase_id: f5
subphase_id: F5.3
reads: ["datos.f5.actividades", "datos.f4.costos_unitarios"]
writes: ["datos.f5.costos_unitarios"]
depends_on: []
---

# Integrar presupuesto de F5.3 — Costos Unitarios Proyecto

## Proposito

Integrar los costos del proyecto completo por actividad y categoria UE.

## Entradas desde memoria central

- `datos.f5.actividades`
- `datos.f4.costos_unitarios`

## Salidas esperadas

- `datos.f5.costos_unitarios`

## Entregable

Presupuesto integral organizado por actividad y categoria.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F5.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f5`
- `fase_5_-_marco_logico`
- `f5_3`
- `presupuesto`
- `integracion`
- `costeo_bottom_up`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f5_costos.py`
- `formulador/MAPA_ACTUAL.md`
