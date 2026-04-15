---
name: skill_f11_2_revision_documento_completo
skill_id: skill.f11_2.revision_documento_completo
phase_id: f11
subphase_id: F11.2
reads: ["datos.f11.tesis_metadata", "datos.f7.marco_logico", "datos.f8.presupuesto", "datos.f9.ficha_legal", "datos.f10.ficha_financiera"]
writes: []
depends_on: ["skill.f11_2.generacion_documento_completo"]
---

# Revisar documento completo de F11.2 — Documento Completo

## Proposito

Construir el documento completo de solicitud y su revision de compliance.

## Entradas desde memoria central

- `datos.f11.tesis_metadata`
- `datos.f7.marco_logico`
- `datos.f8.presupuesto`
- `datos.f9.ficha_legal`
- `datos.f10.ficha_financiera`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de compliance y coherencia del documento completo.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F11.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f11`
- `fase_11_-_documentos`
- `f11_2`
- `documentacion_final`
- `aplicacion_completa`
- `documento`
- `compliance`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f11_2_documento_completo.py`
- `formulador/MAPA_ACTUAL.md`
