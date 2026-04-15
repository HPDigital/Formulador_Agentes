---
name: skill_f4_3_seleccion_evidencia
skill_id: skill.f4_3.seleccion_evidencia
phase_id: f4
subphase_id: F4.3
reads: ["datos.f4.corpus_dir", "datos.f4.corpus_manifest", "datos.f2.og_final", "datos.f2.oes_finales"]
writes: ["datos.f4.selecciones_vi"]
depends_on: ["skill.f4_3.ranking_evidencia"]
---

# Seleccionar evidencia prioritaria de F4.3 — Ranking Top-5

## Proposito

Rankear evidencia aplicada y seleccionar los mejores antecedentes.

## Entradas desde memoria central

- `datos.f4.corpus_dir`
- `datos.f4.corpus_manifest`
- `datos.f2.og_final`
- `datos.f2.oes_finales`

## Salidas esperadas

- `datos.f4.selecciones_vi`

## Entregable

Selecciones finales por variable independiente.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_3`
- `marco_teorico`
- `ranking`
- `evidencia_aplicada`
- `evidencia`
- `seleccion`

## Referencias de codigo

- `src/formulador/services/fase43_ranking_service.py`
- `tests/test_fase43_ranking.py`
- `formulador/MAPA_ACTUAL.md`
