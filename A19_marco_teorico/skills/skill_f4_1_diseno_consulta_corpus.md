---
name: skill_f4_1_diseno_consulta_corpus
skill_id: skill.f4_1.diseno_consulta_corpus
phase_id: f4
subphase_id: F4.1
reads: ["datos.f0.problema_ampliado", "datos.f2.vd_nombre", "datos.f2.variables_independientes"]
writes: ["datos.f4.antecedentes"]
depends_on: []
---

# Disenar ecuaciones de busqueda de F4.1 — Corpus Antecedentes

## Proposito

Disenar el corpus bibliografico y sus ecuaciones de busqueda.

## Entradas desde memoria central

- `datos.f0.problema_ampliado`
- `datos.f2.vd_nombre`
- `datos.f2.variables_independientes`

## Salidas esperadas

- `datos.f4.antecedentes`

## Entregable

Ecuaciones de busqueda y estrategia del corpus.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_1`
- `marco_teorico`
- `corpus`
- `query_design`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f4_antecedentes.py`
- `formulador/MAPA_ACTUAL.md`
