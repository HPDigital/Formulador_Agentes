---
name: skill_f0_3_alineacion_problema
skill_id: skill.f0_3.alineacion_problema
phase_id: f0
subphase_id: F0.3
reads: ["datos.f0.donde", "datos.f0.quien_que", "datos.eu.datos", "datos.eu.lineamientos"]
writes: []
depends_on: ["skill.f0_3.expansion_contextual"]
---

# Alinear problema a lineamientos de F0.3 — Problema

## Proposito

Refinar el problema central, ampliarlo y alinearlo con el marco de postulacion.

## Entradas desde memoria central

- `datos.f0.donde`
- `datos.f0.quien_que`
- `datos.eu.datos`
- `datos.eu.lineamientos`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Alternativa alineada con lineamientos sin perder autenticidad.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F0.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f0`
- `fase_0_-_delimitacion`
- `f0_3`
- `formulacion_proyecto`
- `problema`
- `alineacion_ue`
- `alineacion`
- `reencuadre`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f0_problema.py`
- `formulador/MAPA_ACTUAL.md`
