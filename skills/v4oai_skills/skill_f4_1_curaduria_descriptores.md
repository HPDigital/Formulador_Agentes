---
name: skill_f4_1_curaduria_descriptores
skill_id: skill.f4_1.curaduria_descriptores
phase_id: f4
subphase_id: F4.1
reads: ["datos.f0.problema_ampliado", "datos.f2.vd_nombre", "datos.f2.variables_independientes"]
writes: []
depends_on: ["skill.f4_1.diseno_consulta_corpus"]
---

# Curar descriptores de F4.1 — Corpus Antecedentes

## Proposito

Disenar el corpus bibliografico y sus ecuaciones de busqueda.

## Entradas desde memoria central

- `datos.f0.problema_ampliado`
- `datos.f2.vd_nombre`
- `datos.f2.variables_independientes`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Descriptores priorizados y ajustados al marco teorico.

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
- `descriptores`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f4_antecedentes.py`
- `formulador/MAPA_ACTUAL.md`
