---
name: skill_f4_4_validacion_indicadores
skill_id: skill.f4_4.validacion_indicadores
phase_id: f4
subphase_id: F4.4
reads: ["datos.f2.og_final", "datos.f2.oes_finales", "datos.f2.variables_independientes"]
writes: []
depends_on: ["skill.f4_4.ingenieria_indicadores"]
---

# Validar indicadores de F4.4 — Indicadores Ejecucion

## Proposito

Construir indicadores de impacto, resultado y seguimiento.

## Entradas desde memoria central

- `datos.f2.og_final`
- `datos.f2.oes_finales`
- `datos.f2.variables_independientes`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Control de calidad SMART y de trazabilidad.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.4.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_4`
- `marco_teorico`
- `indicadores`
- `linea_base`
- `medicion_final`
- `smart`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f4_indicadores.py`
- `formulador/MAPA_ACTUAL.md`
