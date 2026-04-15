---
name: skill_eu_3_validacion_formulario
skill_id: skill.eu_3.validacion_formulario
phase_id: eu
subphase_id: EU.3
reads: ["datos.eu.fuente_texto"]
writes: []
depends_on: ["skill.eu_3.curaduria_formulario"]
---

# Validar consistencia de EU.3 — Lineamientos

## Proposito

Formalizar criterios, prioridades y restricciones de la convocatoria.

## Entradas desde memoria central

- `datos.eu.fuente_texto`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de calidad y coherencia del formulario.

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
- `validacion`
- `coherencia`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_eu_lineamientos.py`
- `formulador/MAPA_ACTUAL.md`
