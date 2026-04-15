---
name: skill_f4_7_presupuesto_acciones
skill_id: skill.f4_7.presupuesto_acciones
phase_id: f4
subphase_id: F4.7
reads: ["datos.f4.costos_unitarios"]
writes: ["datos.f4.presupuesto_acciones"]
depends_on: []
---

# Consolidar presupuesto de acciones de F4.7 — Presupuesto Acciones

## Proposito

Consolidar el presupuesto de acciones directas antes del presupuesto integral.

## Entradas desde memoria central

- `datos.f4.costos_unitarios`

## Salidas esperadas

- `datos.f4.presupuesto_acciones`

## Entregable

Presupuesto de acciones listo para subir al marco logico.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F4.7.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f4`
- `fase_4_-_marco_teorico`
- `f4_7`
- `presupuesto`
- `acciones`
- `costeo_bottom_up`

## Referencias de codigo

- `src/formulador/services/fase46_presupuesto_service.py`
- `src/formulador/ui/screens/fase47_presupuesto_screen.py`
- `formulador/MAPA_ACTUAL.md`
