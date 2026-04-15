---
name: skill_f2_3_definicion_vis
skill_id: skill.f2_3.definicion_vis
phase_id: f2
subphase_id: F2.3
reads: ["datos.f0.variable_dependiente_principal", "datos.f0.unidad_medida", "datos.f2.oes_finales"]
writes: ["datos.f2.variables_independientes"]
depends_on: ["skill.f2_3.definicion_vd"]
---

# Definir variables independientes de F2.3 — Variables

## Proposito

Formalizar la VD y las VIs con indicadores, unidades y fuentes.

## Entradas desde memoria central

- `datos.f0.variable_dependiente_principal`
- `datos.f0.unidad_medida`
- `datos.f2.oes_finales`

## Salidas esperadas

- `datos.f2.variables_independientes`

## Entregable

Variables independientes listas para fases de sustento y costos.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F2.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f2`
- `fase_2_-_solucion_y_objetivos`
- `f2_3`
- `variables`
- `operacionalizacion`
- `medibilidad`
- `vi`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f2_variables.py`
- `formulador/MAPA_ACTUAL.md`
