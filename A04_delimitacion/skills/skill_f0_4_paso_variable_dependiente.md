---
name: skill_f0_4_paso_variable_dependiente
skill_id: skill.f0_4.paso_variable_dependiente
phase_id: f0
subphase_id: F0.4
reads: ["datos.f0.problema", "datos.f0.problema_ampliado", "datos.f0.donde", "datos.f0.quien_que"]
writes: ["datos.f0.variable_dependiente_principal"]
depends_on: ["skill.f0_4.paso_fenomeno_observable"]
---

# Definir VDP de F0.4 — Operacionalizacion

## Proposito

Traducir el problema a una variable dependiente principal medible en pasos secuenciales.

## Entradas desde memoria central

- `datos.f0.problema`
- `datos.f0.problema_ampliado`
- `datos.f0.donde`
- `datos.f0.quien_que`

## Salidas esperadas

- `datos.f0.variable_dependiente_principal`

## Entregable

Variable dependiente principal formalizada.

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
- `vdp`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f0_operacionalizacion.py`
- `formulador/MAPA_ACTUAL.md`
