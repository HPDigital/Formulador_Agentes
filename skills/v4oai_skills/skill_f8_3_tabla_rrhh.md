---
name: skill_f8_3_tabla_rrhh
skill_id: skill.f8_3.tabla_rrhh
phase_id: f8
subphase_id: F8.3
reads: ["datos.f8.gantt", "datos.f8.presupuesto"]
writes: ["datos.f8.rrhh"]
depends_on: []
---

# Construir tabla RRHH de F8.3 — RRHH

## Proposito

Formalizar la tabla de RRHH y su consistencia presupuestaria.

## Entradas desde memoria central

- `datos.f8.gantt`
- `datos.f8.presupuesto`

## Salidas esperadas

- `datos.f8.rrhh`

## Entregable

Tabla de recursos humanos con costos referenciales.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F8.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f8`
- `fase_8_-_presupuesto_y_cronograma`
- `f8_3`
- `rrhh`
- `presupuesto_ue`
- `benchmarks_bolivia`
- `costeo`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f8_rrhh.py`
- `formulador/MAPA_ACTUAL.md`
