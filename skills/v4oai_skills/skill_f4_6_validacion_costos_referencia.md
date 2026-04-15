---
name: skill_f4_6_validacion_costos_referencia
skill_id: skill.f4_6.validacion_costos_referencia
phase_id: f4
subphase_id: F4.6
reads: ["datos.f4.sustento", "datos.f2.variables_independientes"]
writes: []
depends_on: ["skill.f4_6.costeo_unitario"]
---

# Validar costos de referencia de F4.6 — Costos Unitarios Acciones

## Proposito

Costear cada accion con referencias reales y desglose unitario.

## Entradas desde memoria central

- `datos.f4.sustento`
- `datos.f2.variables_independientes`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de benchmarks y realismo presupuestario.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.6.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.
- Rechaza propuestas IA que reduzcan acciones o items base sin justificacion trazable.
- Valida cantidades y costos contra referencias o benchmarks reutilizables.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_6`
- `costos`
- `presupuesto`
- `benchmarks_bolivia`
- `benchmark`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f4_costos.py`
- `formulador/MAPA_ACTUAL.md`
