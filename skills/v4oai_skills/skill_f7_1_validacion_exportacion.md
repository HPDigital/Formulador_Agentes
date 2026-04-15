---
name: skill_f7_1_validacion_exportacion
skill_id: skill.f7_1.validacion_exportacion
phase_id: f7
subphase_id: F7.1
reads: ["datos.f5.logframe", "datos.f5.actividades", "datos.f4.indicadores", "datos.f4.costos_unitarios"]
writes: []
depends_on: ["skill.f7_1.ensamblaje_marco_logico_oficial"]
---

# Validar exportacion oficial de F7.1 — Marco Logico Oficial A.2

## Proposito

Ensamblar el marco logico oficial A.2 para exportacion formal.

## Entradas desde memoria central

- `datos.f5.logframe`
- `datos.f5.actividades`
- `datos.f4.indicadores`
- `datos.f4.costos_unitarios`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Control de integridad previo a exportacion oficial.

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
- `export`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f7_marco_logico.py`
- `formulador/MAPA_ACTUAL.md`
