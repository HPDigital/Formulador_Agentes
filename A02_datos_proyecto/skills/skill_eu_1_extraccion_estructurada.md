---
name: skill_eu_1_extraccion_estructurada
skill_id: skill.eu_1.extraccion_estructurada
phase_id: eu
subphase_id: EU.1
reads: []
writes: []
depends_on: ["skill.eu_1.captura_fuente"]
---

# Extraer campos estructurados de EU.1 — Fuente + IA

## Proposito

Capturar la fuente de convocatoria y dejarla lista para extraccion estructurada.

## Entradas desde memoria central

- Ninguna.

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Borrador estructurado para auto-relleno de subfases siguientes.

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
- `extraccion_ia`
- `prellenado`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_eu_fuente.py`
- `formulador/MAPA_ACTUAL.md`
