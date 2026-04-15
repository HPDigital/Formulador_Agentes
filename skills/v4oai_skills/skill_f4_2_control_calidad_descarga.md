---
name: skill_f4_2_control_calidad_descarga
skill_id: skill.f4_2.control_calidad_descarga
phase_id: f4
subphase_id: F4.2
reads: ["datos.f4.antecedentes"]
writes: ["datos.f4.descarga_stats"]
depends_on: ["skill.f4_2.descarga_corpus"]
---

# Validar calidad de descarga de F4.2 — Descarga PDFs

## Proposito

Descargar y controlar la calidad del corpus documental en PDF.

## Entradas desde memoria central

- `datos.f4.antecedentes`

## Salidas esperadas

- `datos.f4.descarga_stats`

## Entregable

Estadisticas de calidad y cobertura del corpus descargado.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_2`
- `marco_teorico`
- `corpus`
- `descarga`
- `quality_control`

## Referencias de codigo

- `src/formulador/services/corpus_downloader_service.py`
- `tests/test_fase42_fuentes_descarga.py`
- `formulador/MAPA_ACTUAL.md`
