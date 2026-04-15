---
name: skill_f2_2_validacion_objetivos
skill_id: skill.f2_2.validacion_objetivos
phase_id: f2
subphase_id: F2.2
reads: ["datos.f2.solucion_final_texto", "datos.f0.variable_dependiente_principal", "datos.f1.causas_directas", "datos.f1.causas_estructurales"]
writes: ["datos.f2.oes_trazabilidad", "datos.f2.oes_justificacion"]
depends_on: ["skill.f2_2.formulacion_objetivos"]
---

# Trazar y validar objetivos de F2.2 — Objetivos

## Proposito

Construir OG y OEs como resultados trazables y medibles.

## Entradas desde memoria central

- `datos.f2.solucion_final_texto`
- `datos.f0.variable_dependiente_principal`
- `datos.f1.causas_directas`
- `datos.f1.causas_estructurales`

## Salidas esperadas

- `datos.f2.oes_trazabilidad`
- `datos.f2.oes_justificacion`

## Entregable

Trazabilidad de objetivos y justificacion narrativa.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F2.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.
- OG debe ser coherente con canonical.obj_central (OBJ_CENTRAL del arbol de objetivos).
- Cada OE debe ser trazable a un MEDIO_D del arbol de objetivos.

## Tags

- `f2`
- `fase_2_-_solucion_y_objetivos`
- `f2_2`
- `objetivos`
- `resultados`
- `hipotesis_causal`
- `trazabilidad`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f2_objetivos.py`
- `formulador/MAPA_ACTUAL.md`
