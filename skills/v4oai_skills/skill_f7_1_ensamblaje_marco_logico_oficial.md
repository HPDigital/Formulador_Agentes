---
name: skill_f7_1_ensamblaje_marco_logico_oficial
skill_id: skill.f7_1.ensamblaje_marco_logico_oficial
phase_id: f7
subphase_id: F7.1
reads: ["datos.f5.logframe", "datos.f5.actividades", "datos.f4.indicadores", "datos.f4.costos_unitarios"]
writes: ["datos.f7.marco_logico"]
depends_on: []
---

# Ensamblar documento oficial de F7.1 — Marco Logico Oficial A.2

## Proposito

Ensamblar el marco logico oficial A.2 para exportacion formal.

## Entradas desde memoria central

- `datos.f5.logframe`
- `datos.f5.actividades`
- `datos.f4.indicadores`
- `datos.f4.costos_unitarios`

## Salidas esperadas

- `datos.f7.marco_logico`

## Entregable

Tabla oficial A.2 preparada para exportacion.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F7.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f7`
- `fase_7_-_marco_logico_oficial`
- `f7_1`
- `marco_logico`
- `oficial`
- `excel`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f7_marco_logico.py`
- `formulador/MAPA_ACTUAL.md`
