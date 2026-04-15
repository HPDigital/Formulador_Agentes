---
name: skill_ong_1_captura_fuente
skill_id: skill.ong_1.captura_fuente
phase_id: ong
subphase_id: ONG.1
reads: []
writes: ["datos.ong.fuente_texto"]
depends_on: []
---

# Capturar fuente base de ONG.1 — Fuente + IA

## Proposito

Capturar documentos institucionales de la ONG para extraccion automatica.

## Entradas desde memoria central

- Ninguna.

## Salidas esperadas

- `datos.ong.fuente_texto`

## Entregable

Texto fuente consolidado y trazable en memoria central.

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
- `ingesta_documental`
- `fuente_primaria`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_ong_fuente.py`
- `formulador/MAPA_ACTUAL.md`
