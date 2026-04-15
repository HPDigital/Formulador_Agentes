---
name: skill_f11_3_generacion_sintesis
skill_id: skill.f11_3.generacion_sintesis
phase_id: f11
subphase_id: F11.3
reads: ["datos.f11.documento_parte2"]
writes: ["datos.f11.documento_sintesis"]
depends_on: []
---

# Generar sintesis ejecutiva de F11.3 — Documento Sintesis

## Proposito

Construir la sintesis ejecutiva final a partir del documento completo.

## Entradas desde memoria central

- `datos.f11.documento_parte2`

## Salidas esperadas

- `datos.f11.documento_sintesis`

## Entregable

Documento sintesis listo para uso ejecutivo.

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

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f11_3_documento_sintesis.py`
- `formulador/MAPA_ACTUAL.md`
