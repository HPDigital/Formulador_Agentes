---
name: skill_f5_4_cierre_presupuestal
skill_id: skill.f5_4.cierre_presupuestal
phase_id: f5
subphase_id: F5.4
reads: ["datos.f5.costos_unitarios"]
writes: ["datos.f5.presupuesto_integral"]
depends_on: []
---

# Cerrar presupuesto de F5.4 — Presupuesto Integral

## Proposito

Cerrar el presupuesto total del proyecto y dejarlo listo para fases oficiales.

## Entradas desde memoria central

- `datos.f5.costos_unitarios`

## Salidas esperadas

- `datos.f5.presupuesto_integral`

## Entregable

Presupuesto integral final listo para uso oficial.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F5.4.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f5`
- `fase_5_-_marco_logico`
- `f5_4`
- `presupuesto`
- `integracion`
- `cierre`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f5_costos.py`
- `formulador/MAPA_ACTUAL.md`
