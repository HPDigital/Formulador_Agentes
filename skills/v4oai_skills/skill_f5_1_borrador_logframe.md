---
name: skill_f5_1_borrador_logframe
skill_id: skill.f5_1.borrador_logframe
phase_id: f5
subphase_id: F5.1
reads: ["datos.f2.og_final", "datos.f2.oes_finales", "datos.f4.indicadores"]
writes: ["datos.f5.logframe"]
depends_on: []
---

# Redactar logframe de F5.1 — Logframe UE

## Proposito

Construir el logframe operativo del proyecto a partir de objetivos e indicadores.

## Entradas desde memoria central

- `datos.f2.og_final`
- `datos.f2.oes_finales`
- `datos.f4.indicadores`

## Salidas esperadas

- `datos.f5.logframe`

## Entregable

Logframe inicial articulado con OG, OEs e indicadores.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F5.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f5`
- `fase_5_-_marco_logico`
- `f5_1`
- `marco_logico`
- `logframe`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f5_logframe.py`
- `formulador/MAPA_ACTUAL.md`
