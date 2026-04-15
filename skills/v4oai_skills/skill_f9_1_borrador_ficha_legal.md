---
name: skill_f9_1_borrador_ficha_legal
skill_id: skill.f9_1.borrador_ficha_legal
phase_id: f9
subphase_id: F9.1
reads: ["datos.ong.datos", "datos.ong.representante", "datos.ong.fuente_texto"]
writes: ["datos.f9.ficha_legal"]
depends_on: []
---

# Redactar ficha legal de F9.1 — Ficha Legal A.4

## Proposito

Generar la ficha legal sin inventar datos de identidad o representacion.

## Entradas desde memoria central

- `datos.ong.datos`
- `datos.ong.representante`
- `datos.ong.fuente_texto`

## Salidas esperadas

- `datos.f9.ficha_legal`

## Entregable

Ficha legal lista con huecos institucionales visibles.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F9.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f9`
- `fase_9_-_ficha_legal`
- `f9_1`
- `legal`
- `documentacion_final`
- `no_hallucination`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f9_ficha_legal.py`
- `formulador/MAPA_ACTUAL.md`
