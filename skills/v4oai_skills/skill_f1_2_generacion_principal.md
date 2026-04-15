---
name: skill_f1_2_generacion_principal
skill_id: skill.f1_2.generacion_principal
phase_id: f1
subphase_id: F1.2
reads: ["datos.f1.causas_directas"]
writes: ["datos.f1.causas_estructurales"]
depends_on: []
---

# Resolver salida principal de F1.2 — Causas Estructurales

## Proposito

Identificar causas estructurales subyacentes a las causas directas.

## Entradas desde memoria central

- `datos.f1.causas_directas`

## Salidas esperadas

- `datos.f1.causas_estructurales`

## Entregable

Salida principal de la subfase consolidada y utilizable.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F1.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f1`
- `fase_1_-_arbol_del_problema`
- `f1_2`
- `arbol_problema`
- `causalidad`
- `generacion`
- `salida_principal`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f1_causas_estructurales.py`
- `formulador/MAPA_ACTUAL.md`
