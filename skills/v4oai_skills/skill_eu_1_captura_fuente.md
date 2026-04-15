---
name: skill_eu_1_captura_fuente
skill_id: skill.eu_1.captura_fuente
phase_id: eu
subphase_id: EU.1
reads: []
writes: ["datos.eu.fuente_texto"]
depends_on: []
---

# Capturar fuente base de EU.1 — Fuente + IA

## Proposito

Capturar la fuente de convocatoria y dejarla lista para extraccion estructurada.

## Entradas desde memoria central

- Ninguna.

## Salidas esperadas

- `datos.eu.fuente_texto`

## Entregable

Texto fuente consolidado y trazable en memoria central.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de EU.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `eu`
- `datos_proyecto_eu`
- `eu_1`
- `alineacion_ue`
- `fuente_convocatoria`
- `ingesta_documental`
- `fuente_primaria`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_eu_fuente.py`
- `formulador/MAPA_ACTUAL.md`
