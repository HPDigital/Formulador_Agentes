---
name: skill_f2_2_formulacion_objetivos
skill_id: skill.f2_2.formulacion_objetivos
phase_id: f2
subphase_id: F2.2
reads: ["datos.f2.solucion_final_texto", "datos.f0.variable_dependiente_principal", "datos.f1.causas_directas", "datos.f1.causas_estructurales", "canonical.obj_central", "canonical.medio_d1", "canonical.medio_d2", "canonical.medio_d3", "canonical.medio_d4", "canonical.medio_d5"]
writes: ["datos.f2.og_final", "datos.f2.oes_finales"]  # OG derivado de canonical.obj_central; OEs derivados de canonical.medio_d1..d5
depends_on: ["arbol_objetivos"]
---

# Formular OG y OEs de F2.2 — Objetivos

## Proposito

Construir OG y OEs como resultados trazables y medibles.

El OG se DERIVA de canonical.obj_central (OBJ_CENTRAL del arbol de objetivos). Los OEs se DERIVAN de canonical.medio_d1..d5 (medios directos). NO se formulan independientemente.

## Entradas desde memoria central

- `datos.f2.solucion_final_texto`
- `datos.f0.variable_dependiente_principal`
- `datos.f1.causas_directas`
- `datos.f1.causas_estructurales`

## Salidas esperadas

- `datos.f2.og_final`
- `datos.f2.oes_finales`

## Entregable

Cadena de objetivos formulada como resultados.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F2.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.
- OG debe ser coherente con OBJ_CENTRAL del arbol de objetivos (regla C18).
- Cada OE debe ser trazable a un MEDIO_D del arbol de objetivos.

## Tags

- `f2`
- `fase_2_-_solucion_y_objetivos`
- `f2_2`
- `objetivos`
- `resultados`
- `hipotesis_causal`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f2_objetivos.py`
- `formulador/MAPA_ACTUAL.md`
