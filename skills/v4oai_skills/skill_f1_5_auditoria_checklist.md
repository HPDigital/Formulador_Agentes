---
name: skill_f1_5_auditoria_checklist
skill_id: skill.f1_5.auditoria_checklist
phase_id: f1
subphase_id: F1.5
reads: ["datos.f0.problema", "datos.f0.donde", "datos.f0.quien_que", "datos.f1.causas_directas", "datos.f1.causas_estructurales", "datos.f1.consecuencias_directas", "datos.f1.consecuencias_sistemicas"]
writes: ["datos.f1.checklist"]
depends_on: []
---

# Auditar checklist de F1.5 — Checklist Calidad

## Proposito

Auditar la calidad del arbol del problema antes de avanzar.

## Entradas desde memoria central

- `datos.f0.problema`
- `datos.f0.donde`
- `datos.f0.quien_que`
- `datos.f1.causas_directas`
- `datos.f1.causas_estructurales`
- `datos.f1.consecuencias_directas`
- `datos.f1.consecuencias_sistemicas`

## Salidas esperadas

- `datos.f1.checklist`

## Entregable

Gate de calidad listo para desbloquear la siguiente fase.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F1.5.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.

## Tags

- `f1`
- `fase_1_-_arbol_del_problema`
- `f1_5`
- `arbol_problema`
- `gate`
- `checklist`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f1_checklist.py`
- `formulador/MAPA_ACTUAL.md`
