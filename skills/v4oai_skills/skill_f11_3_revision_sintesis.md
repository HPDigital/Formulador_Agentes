---
name: skill_f11_3_revision_sintesis
skill_id: skill.f11_3.revision_sintesis
phase_id: f11
subphase_id: F11.3
reads: ["datos.f11.documento_parte2"]
writes: []
depends_on: ["skill.f11_3.generacion_sintesis"]
---

# Revisar sintesis de F11.3 — Documento Sintesis

## Proposito

Construir la sintesis ejecutiva final a partir del documento completo.

## Entradas desde memoria central

- `datos.f11.documento_parte2`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de foco ejecutivo, metricas e impacto.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F11.3.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f11`
- `fase_11_-_documentos`
- `f11_3`
- `documentacion_final`
- `sintesis`
- `impacto`
- `documento`
- `revision`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f11_3_documento_sintesis.py`
- `formulador/MAPA_ACTUAL.md`
