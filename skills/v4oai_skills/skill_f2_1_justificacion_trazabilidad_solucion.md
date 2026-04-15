---
name: skill_f2_1_justificacion_trazabilidad_solucion
skill_id: skill.f2_1.justificacion_trazabilidad_solucion
phase_id: f2
subphase_id: F2.1
reads: ["datos.f1.causas_directas", "datos.f1.causas_estructurales", "datos.f0.problema_ampliado"]
writes: ["datos.f2.solucion_final_texto", "datos.f2.solucion_justificacion", "datos.f2.solucion_trazabilidad"]
depends_on: ["skill.f2_1.diseno_solucion"]
---

# Justificar y trazar solucion de F2.1 — Propuesta de Solucion

## Proposito

Disenar la solucion final, justificarla y mapearla contra causas.

## Entradas desde memoria central

- `datos.f1.causas_directas`
- `datos.f1.causas_estructurales`
- `datos.f0.problema_ampliado`

## Salidas esperadas

- `datos.f2.solucion_final_texto`
- `datos.f2.solucion_justificacion`
- `datos.f2.solucion_trazabilidad`

## Entregable

Solucion final justificada y mapeada contra causas.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F2.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f2`
- `fase_2_-_solucion_y_objetivos`
- `f2_1`
- `solucion`
- `trazabilidad`
- `formulacion_proyecto`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f2_solucion.py`
- `formulador/MAPA_ACTUAL.md`
