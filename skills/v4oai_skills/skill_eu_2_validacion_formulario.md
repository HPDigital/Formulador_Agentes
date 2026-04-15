---
name: skill_eu_2_validacion_formulario
skill_id: skill.eu_2.validacion_formulario
phase_id: eu
subphase_id: EU.2
reads: ["datos.eu.fuente_texto"]
writes: []
depends_on: ["skill.eu_2.curaduria_formulario"]
---

# Validar consistencia de EU.2 — Datos Proyecto

## Proposito

Curar los datos operativos y de elegibilidad del proyecto EU.

## Entradas desde memoria central

- `datos.eu.fuente_texto`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de calidad y coherencia del formulario.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de EU.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `eu`
- `datos_proyecto_eu`
- `eu_2`
- `alineacion_ue`
- `datos_convocatoria`
- `validacion`
- `coherencia`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_eu_datos.py`
- `formulador/MAPA_ACTUAL.md`
