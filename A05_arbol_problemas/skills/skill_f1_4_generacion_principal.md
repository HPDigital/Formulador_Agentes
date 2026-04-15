---
name: skill_f1_4_generacion_principal
skill_id: skill.f1_4.generacion_principal
phase_id: f1
subphase_id: F1.4
reads: ["datos.f1.consecuencias_directas"]
writes: ["datos.f1.consecuencias_sistemicas"]
depends_on: []
---

# Resolver salida principal de F1.4 — Consecuencias Sistemicas

## Proposito

Elevar las consecuencias directas a efectos sistemicos verificables.

## Entradas desde memoria central

- `datos.f1.consecuencias_directas`

## Salidas esperadas

- `datos.f1.consecuencias_sistemicas`

## Entregable

Salida principal de la subfase consolidada y utilizable.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F1.4.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f1`
- `fase_1_-_arbol_del_problema`
- `f1_4`
- `arbol_problema`
- `consecuencias`
- `generacion`
- `salida_principal`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f1_consecuencias_sistemicas.py`
- `formulador/MAPA_ACTUAL.md`
