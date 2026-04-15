---
name: skill_ong_3_curaduria_formulario
skill_id: skill.ong_3.curaduria_formulario
phase_id: ong
subphase_id: ONG.3
reads: ["datos.ong.fuente_texto"]
writes: ["datos.ong.representante"]
depends_on: []
---

# Curar formulario experto de ONG.3 — Representante Legal

## Proposito

Formalizar los datos del representante legal sin inventar identidad.

## Entradas desde memoria central

- `datos.ong.fuente_texto`

## Salidas esperadas

- `datos.ong.representante`

## Entregable

Formulario consistente y normalizado para la subfase.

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
- `curaduria`
- `normalizacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_ong_representante.py`
- `formulador/MAPA_ACTUAL.md`
