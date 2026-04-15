---
name: skill_f1_3_generacion_principal
skill_id: skill.f1_3.generacion_principal
phase_id: f1
subphase_id: F1.3
reads: ["datos.f0.problema"]
writes: ["datos.f1.consecuencias_directas"]
depends_on: []
---

# Resolver salida principal de F1.3 — Consecuencias Directas

## Proposito

Identificar consecuencias directas consistentes con el problema central.

## Entradas desde memoria central

- `datos.f0.problema`

## Salidas esperadas

- `datos.f1.consecuencias_directas`

## Entregable

Salida principal de la subfase consolidada y utilizable.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F1.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f1`
- `fase_1_-_arbol_del_problema`
- `f1_3`
- `arbol_problema`
- `consecuencias`
- `generacion`
- `salida_principal`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f1_consecuencias_directas.py`
- `formulador/MAPA_ACTUAL.md`
