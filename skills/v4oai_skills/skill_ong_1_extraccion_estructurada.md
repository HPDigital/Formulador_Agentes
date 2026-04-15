---
name: skill_ong_1_extraccion_estructurada
skill_id: skill.ong_1.extraccion_estructurada
phase_id: ong
subphase_id: ONG.1
reads: []
writes: []
depends_on: ["skill.ong_1.captura_fuente"]
---

# Extraer campos estructurados de ONG.1 — Fuente + IA

## Proposito

Capturar documentos institucionales de la ONG para extraccion automatica.

## Entradas desde memoria central

- Ninguna.

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Borrador estructurado para auto-relleno de subfases siguientes.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de ONG.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `ong`
- `datos_ong`
- `ong_1`
- `fuente_institucional`
- `extraccion_ia`
- `prellenado`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_ong_fuente.py`
- `formulador/MAPA_ACTUAL.md`
