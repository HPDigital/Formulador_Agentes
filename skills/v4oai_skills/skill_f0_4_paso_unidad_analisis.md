---
name: skill_f0_4_paso_unidad_analisis
skill_id: skill.f0_4.paso_unidad_analisis
phase_id: f0
subphase_id: F0.4
reads: ["datos.f0.problema", "datos.f0.problema_ampliado", "datos.f0.donde", "datos.f0.quien_que"]
writes: ["datos.f0.unidad_analisis"]
depends_on: ["skill.f0_4.paso_unidad_medida"]
---

# Definir unidad de analisis de F0.4 — Operacionalizacion

## Proposito

Traducir el problema a una variable dependiente principal medible en pasos secuenciales.

## Entradas desde memoria central

- `datos.f0.problema`
- `datos.f0.problema_ampliado`
- `datos.f0.donde`
- `datos.f0.quien_que`

## Salidas esperadas

- `datos.f0.unidad_analisis`

## Entregable

Unidad de analisis concreta y auditable.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F0.4.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f0`
- `fase_0_-_delimitacion`
- `f0_4`
- `operacionalizacion`
- `medicion`
- `linea_base`
- `analisis`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f0_operacionalizacion.py`
- `formulador/MAPA_ACTUAL.md`
