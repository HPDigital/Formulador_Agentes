---
name: skill_f6_1_matriz_operacionalizacion
skill_id: skill.f6_1.matriz_operacionalizacion
phase_id: f6
subphase_id: F6.1
reads: ["datos.f2.vd_nombre", "datos.f2.variables_independientes", "datos.f4.indicadores"]
writes: ["datos.f6.matriz_operacionalizacion"]
depends_on: []
---

# Construir matriz de operacionalizacion de F6.1 — Matriz de Operacionalizacion

## Proposito

Crear la matriz detallada de operacionalizacion de VD y VIs.

## Entradas desde memoria central

- `datos.f2.vd_nombre`
- `datos.f2.variables_independientes`
- `datos.f4.indicadores`

## Salidas esperadas

- `datos.f6.matriz_operacionalizacion`

## Entregable

Matriz detallada de operacionalizacion cuantitativa.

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
- `matriz`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f6_operacionalizacion.py`
- `formulador/MAPA_ACTUAL.md`
