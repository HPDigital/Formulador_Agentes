---
name: skill_f6_1_revision_protocolo_medicion
skill_id: skill.f6_1.revision_protocolo_medicion
phase_id: f6
subphase_id: F6.1
reads: ["datos.f2.vd_nombre", "datos.f2.variables_independientes", "datos.f4.indicadores"]
writes: []
depends_on: ["skill.f6_1.matriz_operacionalizacion"]
---

# Revisar protocolo de medicion de F6.1 — Matriz de Operacionalizacion

## Proposito

Crear la matriz detallada de operacionalizacion de VD y VIs.

## Entradas desde memoria central

- `datos.f2.vd_nombre`
- `datos.f2.variables_independientes`
- `datos.f4.indicadores`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Revision de instrumentos, frecuencia y fuentes.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F6.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f6`
- `fase_6_-_operacionalizacion`
- `f6_1`
- `operacionalizacion`
- `medicion_final`
- `linea_base`
- `protocolo`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f6_operacionalizacion.py`
- `formulador/MAPA_ACTUAL.md`
