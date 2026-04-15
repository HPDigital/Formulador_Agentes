---
name: skill_ong_3_validacion_formulario
skill_id: skill.ong_3.validacion_formulario
phase_id: ong
subphase_id: ONG.3
reads: ["datos.ong.fuente_texto"]
writes: []
depends_on: ["skill.ong_3.curaduria_formulario"]
---

# Validar consistencia de ONG.3 — Representante Legal

## Proposito

Formalizar los datos del representante legal sin inventar identidad.

## Entradas desde memoria central

- `datos.ong.fuente_texto`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de calidad y coherencia del formulario.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de ONG.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `ong`
- `datos_ong`
- `ong_3`
- `representacion_legal`
- `validacion`
- `coherencia`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_ong_representante.py`
- `formulador/MAPA_ACTUAL.md`
