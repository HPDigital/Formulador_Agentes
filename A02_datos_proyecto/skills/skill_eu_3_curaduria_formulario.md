---
name: skill_eu_3_curaduria_formulario
skill_id: skill.eu_3.curaduria_formulario
phase_id: eu
subphase_id: EU.3
reads: ["datos.eu.fuente_texto"]
writes: ["datos.eu.lineamientos", "datos.eu.condiciones_formateadas"]
depends_on: []
---

# Curar formulario experto de EU.3 — Lineamientos

## Proposito

Formalizar criterios, prioridades y restricciones de la convocatoria.

## Entradas desde memoria central

- `datos.eu.fuente_texto`

## Salidas esperadas

- `datos.eu.lineamientos`
- `datos.eu.condiciones_formateadas`

## Entregable

Formulario consistente y normalizado para la subfase.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de EU.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `eu`
- `datos_proyecto_eu`
- `eu_3`
- `alineacion_ue`
- `restricciones`
- `condiciones_formateadas`
- `curaduria`
- `normalizacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_eu_lineamientos.py`
- `formulador/MAPA_ACTUAL.md`
