---
name: skill_f11_1_generacion_tesis
skill_id: skill.f11_1.generacion_tesis
phase_id: f11
subphase_id: F11.1
reads: ["datos.f2.og_final", "datos.f0.problema", "datos.f2.solucion_final_texto", "datos.f6.matriz_operacionalizacion", "datos.f8.presupuesto"]
writes: ["datos.f11.tesis_metadata", "datos.f11.tesis_docx_path"]
depends_on: []
---

# Generar documento tesis de F11.1 — Documento Interno Tesis

## Proposito

Construir el documento interno tipo tesis a partir de todo el upstream.

## Entradas desde memoria central

- `datos.f2.og_final`
- `datos.f0.problema`
- `datos.f2.solucion_final_texto`
- `datos.f6.matriz_operacionalizacion`
- `datos.f8.presupuesto`

## Salidas esperadas

- `datos.f11.tesis_metadata`
- `datos.f11.tesis_docx_path`

## Entregable

Documento interno tipo tesis y metadatos asociados.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F11.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f11`
- `fase_11_-_documentos`
- `f11_1`
- `redaccion_tesis`
- `documentacion_final`
- `documento`
- `tesis`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f11_1_tesis.py`
- `formulador/MAPA_ACTUAL.md`
