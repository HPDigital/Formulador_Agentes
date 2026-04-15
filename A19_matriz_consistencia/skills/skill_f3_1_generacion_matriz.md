---
name: skill_f3_1_generacion_matriz
skill_id: skill.f3_1.generacion_matriz
phase_id: f3
subphase_id: F3.1
reads: ["datos.f0.problema", "datos.f2.og_final", "datos.f2.oes_finales", "datos.f2.vd_nombre", "datos.f2.variables_independientes"]
writes: ["datos.f3.matriz_consistencia", "canonical.pp_general", "canonical.pp_oe1..n", "canonical.h_general", "canonical.h_oe1..n", "canonical.og_validated", "canonical.oes_validated"]
depends_on: []
---

# Generar matriz de F3.1 — Matriz de Consistencia

## Proposito

Construir la matriz de consistencia logica del estudio/proyecto. Esta celda es
**fuente de datos canonicos inmutables**: al ser validada, el sistema extrae
automaticamente PP_GRAL, PP_OEn, H_GRAL, H_OEn y los inyecta en todos los
prompts downstream (regla C18: copiar textualmente, no parafrasear).

## Entradas desde memoria central

- `datos.f0.problema`
- `datos.f2.og_final`
- `datos.f2.oes_finales`
- `datos.f2.vd_nombre`
- `datos.f2.variables_independientes`

## Salidas esperadas

- `datos.f3.matriz_consistencia` — output completo de la celda
- `canonical.pp_general` — Pregunta problematica general (PP_GRAL)
- `canonical.pp_oe1`..`canonical.pp_oen` — Preguntas por OE
- `canonical.h_general` — Hipotesis general (H_GRAL)
- `canonical.h_oe1`..`canonical.h_oen` — Hipotesis por OE
- `canonical.og_validated` — OG cross-validado
- `canonical.oes_validated` — OEs cross-validados

## Entregable

Markdown con headings explicitos (ver fase3.py) que el extractor canonic
puede parsear. Incluye: pregunta principal, subpreguntas, OG, OEs, hipotesis
general, hipotesis especificas, esquema de variables, matriz de medicion,
y validacion de consistencia.

## Criterios de aceptacion

- Lee correctamente las entradas de memoria de F3.1.
- No inventa datos identitarios, financieros o legales no evidenciados.
- Deja trazabilidad suficiente para que otro agente reutilice el output.
- Mantiene consistencia con el objetivo de la subfase.
- OG y OEs son COPIA TEXTUAL de los datos de entrada (regla C18).
- Usa headings exactos para que la extraccion canonica funcione.
- Cada hipotesis incluye metrica cuantitativa especifica.
- Subpreguntas: exactamente una por cada OE (1:1).

## Tags

- `f3`
- `fase_3_-_matriz_de_consistencia`
- `f3_1`
- `matriz`
- `hipotesis_causal`
- `consistencia`
- `canonical_extraction`

## Referencias de codigo

- `src/formulador/blocks/formulador/block_f3_matriz.py`
- `formulador_v4/backend/apps/memory/services.py` — extractores canonicos
- `formulador_v4/backend/apps/agents/services/prompts.py` — inyeccion en DATOS INMUTABLES
- `.claude/skills/v4oai_prompts/fase3.py` — prompt con formato markdown obligatorio
