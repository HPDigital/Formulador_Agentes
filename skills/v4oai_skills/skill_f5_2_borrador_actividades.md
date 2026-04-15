---
name: skill_f5_2_borrador_actividades
skill_id: skill.f5_2.borrador_actividades
phase_id: f5
subphase_id: F5.2
reads: ["datos.f5.logframe", "datos.f4.costos_unitarios"]
writes: ["datos.f5.actividades"]
depends_on: []
---

# Desplegar matriz de actividades de F5.2 — Matriz Actividades

## Proposito

Desplegar actividades, secuencia, hitos y resultados operativos.

## Entradas desde memoria central

- `datos.f5.logframe`
- `datos.f4.costos_unitarios`

## Salidas esperadas

- `datos.f5.actividades`

## Entregable

Matriz de actividades completa y ordenada por resultados.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F5.2.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.
- Cubre todos los resultados esperados definidos en F5.1 antes de cerrar la matriz.
- Incluye todas las acciones presupuestadas en F4.6/F4.7 dentro de la matriz de actividades.
- Recalcula costos por resultado y resumen global despues de reconciliar coberturas.

## Tags

- `f5`
- `fase_5_-_marco_logico`
- `f5_2`
- `marco_logico`
- `actividades`
- `cronograma_base`
- `secuenciacion`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f5_actividades.py`
- `formulador/MAPA_ACTUAL.md`
