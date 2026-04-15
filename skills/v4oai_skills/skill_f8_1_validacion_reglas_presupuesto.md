---
name: skill_f8_1_validacion_reglas_presupuesto
skill_id: skill.f8_1.validacion_reglas_presupuesto
phase_id: f8
subphase_id: F8.1
reads: ["datos.f5.presupuesto_integral", "datos.f5.actividades"]
writes: []
depends_on: ["skill.f8_1.presupuesto_oficial"]
---

# Validar reglas presupuestarias de F8.1 — Presupuesto A.3

## Proposito

Construir el presupuesto oficial A.3 bajo reglas de convocatoria.

## Entradas desde memoria central

- `datos.f5.presupuesto_integral`
- `datos.f5.actividades`

## Salidas esperadas

- No genera claves canonicas; deja trazabilidad en meta-memoria.

## Entregable

Verificacion de limites y reglas presupuestarias UE.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F8.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f8`
- `fase_8_-_presupuesto_y_cronograma`
- `f8_1`
- `presupuesto_ue`
- `oficial`
- `a3`
- `compliance`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f8_presupuesto.py`
- `formulador/MAPA_ACTUAL.md`
