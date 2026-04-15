---
name: skill_f4_6_costeo_unitario
skill_id: skill.f4_6.costeo_unitario
phase_id: f4
subphase_id: F4.6
reads: ["datos.f4.sustento", "datos.f2.variables_independientes"]
writes: ["datos.f4.costos_unitarios"]
depends_on: []
---

# Modelar costos unitarios de F4.6 — Costos Unitarios Acciones

## Proposito

Costear cada accion con referencias reales y desglose unitario.

## Entradas desde memoria central

- `datos.f4.sustento`
- `datos.f2.variables_independientes`

## Salidas esperadas

- `datos.f4.costos_unitarios`

## Entregable

Costos unitarios por accion listos para consolidacion.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.6.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.
- Preserva todos los items de la plantilla base aunque la IA devuelva menos elementos.
- Solo permite enriquecimiento aditivo: los items extra de IA se agregan sin borrar la estructura base.
- Cada item queda marcado con origen visible para distinguir plantilla, ajuste IA o extra IA.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_6`
- `costos`
- `presupuesto`
- `benchmarks_bolivia`
- `unitarios`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f4_costos.py`
- `formulador/MAPA_ACTUAL.md`
