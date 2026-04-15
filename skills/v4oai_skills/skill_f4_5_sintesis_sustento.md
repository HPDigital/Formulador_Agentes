---
name: skill_f4_5_sintesis_sustento
skill_id: skill.f4_5.sintesis_sustento
phase_id: f4
subphase_id: F4.5
reads: ["datos.f4.indicadores", "datos.f4.selecciones_vi"]
writes: ["datos.f4.sustento"]
depends_on: []
---

# Sintetizar sustento tecnico de F4.5 — Sustento Tecnico

## Proposito

Sintetizar el sustento teorico y empirico de cada accion propuesta.

## Entradas desde memoria central

- `datos.f4.indicadores`
- `datos.f4.selecciones_vi`

## Salidas esperadas

- `datos.f4.sustento`

## Entregable

Sustento tecnico narrativo anclado en evidencia.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.5.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_5`
- `marco_teorico`
- `sustento`
- `evidencia`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f4_sustento.py`
- `formulador/MAPA_ACTUAL.md`
