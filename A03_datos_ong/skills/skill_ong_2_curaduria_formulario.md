---
name: skill_ong_2_curaduria_formulario
skill_id: skill.ong_2.curaduria_formulario
phase_id: ong
subphase_id: ONG.2
reads: ["datos.ong.fuente_texto"]
writes: ["datos.ong.datos"]
depends_on: []
---

# Curar formulario experto de ONG.2 — Datos ONG

## Proposito

Curar la ficha institucional principal de la ONG.

## Entradas desde memoria central

- `datos.ong.fuente_texto`

## Salidas esperadas

- `datos.ong.datos`

## Entregable

Formulario consistente y normalizado para la subfase.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de ONG.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `ong`
- `datos_ong`
- `ong_2`
- `perfil_institucional`
- `curaduria`
- `normalizacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_ong_datos.py`
- `formulador/MAPA_ACTUAL.md`
