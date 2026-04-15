---
name: skill_f1_1_generacion_principal
skill_id: skill.f1_1.generacion_principal
phase_id: f1
subphase_id: F1.1
reads: ["datos.f0.problema", "datos.f0.problema_ampliado", "datos.f0.variable_dependiente_principal"]
writes: ["datos.f1.causas_directas"]
depends_on: []
---

# Resolver salida principal de F1.1 — Causas Directas

## Proposito

Identificar causas directas observables y sin contaminar con soluciones.

## Entradas desde memoria central

- `datos.f0.problema`
- `datos.f0.problema_ampliado`
- `datos.f0.variable_dependiente_principal`

## Salidas esperadas

- `datos.f1.causas_directas`

## Entregable

Salida principal de la subfase consolidada y utilizable.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F1.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f1`
- `fase_1_-_arbol_del_problema`
- `f1_1`
- `arbol_problema`
- `causalidad`
- `generacion`
- `salida_principal`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f1_causas_directas.py`
- `formulador/MAPA_ACTUAL.md`
