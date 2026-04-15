---
name: skill_f0_2_definicion_poblacion
skill_id: skill.f0_2.definicion_poblacion
phase_id: f0
subphase_id: F0.2
reads: ["datos.eu.datos", "datos.eu.lineamientos"]
writes: ["datos.f0.quien_que"]
depends_on: []
---

# Definir poblacion y enfoque de F0.2 — Con Quien/Que

## Proposito

Definir poblacion objetivo, beneficiarios y enfoque tematico.

## Entradas desde memoria central

- `datos.eu.datos`
- `datos.eu.lineamientos`

## Salidas esperadas

- `datos.f0.quien_que`

## Entregable

Poblacion objetivo y enfoque tematico consolidados.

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
- `poblacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f0_quien.py`
- `formulador/MAPA_ACTUAL.md`
