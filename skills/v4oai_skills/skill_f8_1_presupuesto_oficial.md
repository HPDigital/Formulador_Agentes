---
name: skill_f8_1_presupuesto_oficial
skill_id: skill.f8_1.presupuesto_oficial
phase_id: f8
subphase_id: F8.1
reads: ["datos.f5.presupuesto_integral", "datos.f5.actividades"]
writes: ["datos.f8.presupuesto"]
depends_on: []
---

# Construir presupuesto oficial de F8.1 — Presupuesto A.3

## Proposito

Construir el presupuesto oficial A.3 bajo reglas de convocatoria.

## Entradas desde memoria central

- `datos.f5.presupuesto_integral`
- `datos.f5.actividades`

## Salidas esperadas

- `datos.f8.presupuesto`

## Entregable

Tabla A.3 lista para revision formal.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F8.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f8`
- `fase_8_-_presupuesto_y_cronograma`
- `f8_1`
- `presupuesto_ue`
- `oficial`
- `a3`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f8_presupuesto.py`
- `formulador/MAPA_ACTUAL.md`
