---
name: skill_f8_2_validacion_gantt
skill_id: skill.f8_2.validacion_gantt
phase_id: f8
subphase_id: F8.2
reads: ["datos.f5.actividades", "datos.f8.presupuesto"]
writes: []
depends_on: ["skill.f8_2.gantt_oficial"]
---

# Validar cronograma de F8.2 — Gantt

## Proposito

Construir el cronograma Gantt definitivo del proyecto.

## Entradas desde memoria central

- `datos.f5.actividades`
- `datos.f8.presupuesto`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Chequeo de duracion, hitos y coherencia temporal.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F8.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f8`
- `fase_8_-_presupuesto_y_cronograma`
- `f8_2`
- `cronograma`
- `gantt`
- `duracion`
- `validacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f8_gantt.py`
- `formulador/MAPA_ACTUAL.md`
