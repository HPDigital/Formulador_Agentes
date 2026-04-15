---
name: skill_f2_4_auditoria_checklist
skill_id: skill.f2_4.auditoria_checklist
phase_id: f2
subphase_id: F2.4
reads: ["datos.f2.solucion_final_texto", "datos.f2.og_final", "datos.f2.oes_finales", "datos.f2.vd_nombre", "datos.f2.variables_independientes"]
writes: ["datos.f2.checklist"]
depends_on: []
---

# Auditar checklist de F2.4 — Checklist F2

## Proposito

Auditar coherencia entre solucion, objetivos y variables.

## Entradas desde memoria central

- `datos.f2.solucion_final_texto`
- `datos.f2.og_final`
- `datos.f2.oes_finales`
- `datos.f2.vd_nombre`
- `datos.f2.variables_independientes`

## Salidas esperadas

- `datos.f2.checklist`

## Entregable

Gate de calidad listo para desbloquear la siguiente fase.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F2.4.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f2`
- `fase_2_-_solucion_y_objetivos`
- `f2_4`
- `gate`
- `coherencia`
- `checklist`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f2_checklist.py`
- `formulador/MAPA_ACTUAL.md`
