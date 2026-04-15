---
name: skill_f10_1_borrador_ficha_financiera
skill_id: skill.f10_1.borrador_ficha_financiera
phase_id: f10
subphase_id: F10.1
reads: ["datos.ong.datos"]
writes: ["datos.f10.ficha_financiera"]
depends_on: []
---

# Redactar ficha financiera de F10.1 — Ficha Financiera A.5

## Proposito

Generar la ficha financiera a partir de datos institucionales verificables.

## Entradas desde memoria central

- `datos.ong.datos`

## Salidas esperadas

- `datos.f10.ficha_financiera`

## Entregable

Ficha financiera plausible y verificable.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F10.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f10`
- `fase_10_-_ficha_financiera`
- `f10_1`
- `financiero`
- `documentacion_final`
- `plausibilidad`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f10_ficha_financiera.py`
- `formulador/MAPA_ACTUAL.md`
