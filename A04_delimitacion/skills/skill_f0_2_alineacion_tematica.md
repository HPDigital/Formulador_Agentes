---
name: skill_f0_2_alineacion_tematica
skill_id: skill.f0_2.alineacion_tematica
phase_id: f0
subphase_id: F0.2
reads: ["datos.eu.datos", "datos.eu.lineamientos"]
writes: []
depends_on: ["skill.f0_2.definicion_poblacion"]
---

# Validar alineacion tematica de F0.2 — Con Quien/Que

## Proposito

Definir poblacion objetivo, beneficiarios y enfoque tematico.

## Entradas desde memoria central

- `datos.eu.datos`
- `datos.eu.lineamientos`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de pertinencia tematica y de beneficiarios.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F0.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f0`
- `fase_0_-_delimitacion`
- `f0_2`
- `formulacion_proyecto`
- `beneficiarios`
- `enfoque`
- `alineacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f0_quien.py`
- `formulador/MAPA_ACTUAL.md`
