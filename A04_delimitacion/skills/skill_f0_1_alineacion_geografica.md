---
name: skill_f0_1_alineacion_geografica
skill_id: skill.f0_1.alineacion_geografica
phase_id: f0
subphase_id: F0.1
reads: ["datos.eu.datos", "datos.eu.lineamientos"]
writes: []
depends_on: ["skill.f0_1.delimitacion_geografica"]
---

# Validar alineacion geografica de F0.1 — Donde

## Proposito

Delimitar el ambito geografico de la intervencion y su encaje territorial.

## Entradas desde memoria central

- `datos.eu.datos`
- `datos.eu.lineamientos`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Informe de alineacion geografica con restricciones externas.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F0.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f0`
- `fase_0_-_delimitacion`
- `f0_1`
- `formulacion_proyecto`
- `delimitacion`
- `territorio`
- `alineacion`
- `eu_fit`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f0_donde.py`
- `formulador/MAPA_ACTUAL.md`
