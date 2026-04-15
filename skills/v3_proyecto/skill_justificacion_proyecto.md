---
name: skill-justificacion-proyecto
description: >
  Genera la justificacion del proyecto basada en evidencia del diagnostico.
  Argumenta por que el proyecto es necesario y por que AHORA. Referencia datos
  canonicos: problema_texto, CD1-CD5, OG, OEs, beneficiarios. Regla C18: copiar
  textualmente. Minimo 1500 palabras narrativas.
interaction_type: autonomous
---

# Skill — Justificacion del Proyecto

## 1. Proposito

Construir la argumentacion completa de por que este proyecto es necesario, pertinente
y urgente. La justificacion NO es un resumen del proyecto — es un documento persuasivo
basado en EVIDENCIA que demuestra al evaluador del financiador que:

1. El problema existe y esta documentado con datos cuantitativos
2. El proyecto es pertinente (alineado con prioridades del financiador)
3. La organizacion ejecutora tiene valor agregado demostrable
4. El proyecto complementa (no duplica) otras intervenciones existentes
5. Hay urgencia temporal que justifica actuar AHORA

**DATOS CANONICOS REFERENCIADOS:**

| Dato Canonico | Clave en ContextMemory | Uso en Justificacion |
|---------------|----------------------|----------------------|
| Problema central | `canonical.problema_texto` | Base de la argumentacion de necesidad |
| Causas directas 1-5 | `canonical.cd1`..`canonical.cd5` | Evidencia de multicausalidad |
| Objetivo General | `canonical.og_texto` | Coherencia problema-solucion |
| Objetivos Especificos | `canonical.oes_textos` | Alcance de la intervencion |
| Beneficiarios directos | `canonical.poblacion_directa` | Poblacion meta |
| Nombre organizacion | `canonical.organizacion_nombre` | Valor agregado institucional |

**REGLA C18 (COHERENCIA TEXTUAL):** Todos los datos canonicos se copian TEXTUALMENTE
en la justificacion. CERO parafraseo del problema central, OG, OEs ni beneficiarios.

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.problema_texto` | `str` | Problema central (25-40 palabras, una oracion, regla C1) |
| `canonical.cd1`..`canonical.cd5` | `str` | Causas directas del arbol de problemas |
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Lista de 3-5 Objetivos Especificos |
| `canonical.organizacion_nombre` | `str` | Nombre de la organizacion ejecutora |
| `canonical.poblacion_directa` | `str` | Descripcion de beneficiarios directos (cantidad, tipo, ubicacion) |
| `canonical.pct_mujeres` | `str` | Porcentaje de mujeres beneficiarias (opcional) |
| `canonical.duracion_meses` | `str` | Duracion del proyecto en meses (opcional) |
| `canonical.presupuesto_total_eur` | `str` | Presupuesto total en EUR (opcional) |

### Provides (outputs)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `output_text` | `str` | Texto narrativo completo de la justificacion (min 1500 palabras) |

Nota: Este skill no genera datos canonicos nuevos. Su salida es narrativa pura
que alimenta la seccion de justificacion del documento final.

## 3. Metodologia de Formulacion

### Estructura argumentativa obligatoria

La justificacion sigue una estructura de 5 bloques argumentativos, cada uno con
un proposito persuasivo especifico:

#### Bloque 1: Justificacion basada en evidencia (datos del diagnostico)

- Presentar el problema central TEXTUALMENTE (regla C18)
- Sustentar con datos cuantitativos del diagnostico
- Referenciar las causas directas (CD1-CD5) como evidencia de multicausalidad
- Incluir datos estadisticos nacionales e internacionales que corroboran la gravedad
- Citar al menos 3 fuentes de datos (INE, Banco Mundial, informes sectoriales)
- Parrafo minimo: 150 palabras con estructura: afirmacion - evidencia - analisis - conexion

#### Bloque 2: Pertinencia (alineacion con prioridades del financiador)

- Demostrar que el proyecto responde a prioridades explicitas del financiador
- Vincular con ODS relevantes (citar numeros y metas especificas)
- Referenciar la convocatoria o marco de cooperacion aplicable
- Demostrar alineacion con politicas nacionales del pais receptor
- Explicar como el OG del proyecto contribuye a los objetivos del financiador

#### Bloque 3: Valor agregado de la organizacion ejecutora

- Presentar experiencia previa relevante de la organizacion
- Cuantificar proyectos anteriores similares (montos, beneficiarios, resultados)
- Demostrar capacidad tecnica y operativa
- Referenciar alianzas estrategicas y redes de trabajo
- Explicar por que ESTA organizacion es la mejor posicionada

#### Bloque 4: Complementariedad con otras intervenciones

- Mapear intervenciones existentes en el mismo territorio/sector
- Demostrar que el proyecto NO duplica esfuerzos
- Identificar sinergias con otros proyectos activos
- Explicar como el proyecto llena un vacio especifico
- Referenciar lecciones aprendidas de intervenciones previas

#### Bloque 5: Urgencia temporal (por que AHORA)

- Argumentar la ventana de oportunidad actual
- Presentar tendencias que agravan el problema si no se actua
- Datos de deterioro progresivo (comparacion temporal)
- Factores coyunturales que favorecen la intervencion inmediata
- Consecuencias cuantificadas de la inaccion

### Reglas de redaccion

- **C18**: Copiar datos canonicos TEXTUALMENTE — problema, OG, OEs, beneficiarios
- **C6**: Cada parrafo narrativo minimo 150 palabras (afirmacion - evidencia - analisis - conexion)
- **R8**: PROHIBIDO meta-comentarios del LLM ("Este apartado proporciona...", "A continuacion se presenta...")
- **R10**: Tono de consultor senior PCM/EuropeAid con 20+ anios de experiencia
- **R5**: Referencias consolidadas al final, nunca inline por seccion
- Datos cuantitativos concretos en CADA parrafo (cifras, porcentajes, montos, fechas)
- PROHIBIDO: frases genericas sin datos, afirmaciones no sustentadas, parrafos menores a 3 oraciones

## 4. Formato de Salida (Markdown con headings obligatorios)

```markdown
## Justificacion del Proyecto

### Justificacion basada en evidencia

[Parrafo 1: Presentacion del problema central — COPIA TEXTUAL de canonical.problema_texto.
Sustento con datos cuantitativos del diagnostico. Referencia a causas directas CD1-CD5.
Min 150 palabras.]

[Parrafo 2: Datos estadisticos nacionales e internacionales que corroboran la gravedad
del problema. Cifras de fuentes oficiales (INE, Banco Mundial, PNUD, informes sectoriales).
Min 150 palabras.]

### Pertinencia y alineacion estrategica

[Parrafo 3: Alineacion con prioridades del financiador. ODS relevantes con metas
especificas. Marco de cooperacion aplicable. Min 150 palabras.]

[Parrafo 4: Alineacion con politicas nacionales. Como el OG contribuye a objetivos
del financiador. Min 150 palabras.]

### Valor agregado de la organizacion ejecutora

[Parrafo 5: Experiencia previa cuantificada. Capacidad tecnica y operativa.
Alianzas estrategicas. Min 150 palabras.]

### Complementariedad con otras intervenciones

[Parrafo 6: Mapeo de intervenciones existentes. Sinergias. Lecciones aprendidas.
Min 150 palabras.]

### Urgencia de la intervencion

[Parrafo 7: Ventana de oportunidad. Tendencias de agravamiento. Consecuencias
cuantificadas de la inaccion. Min 150 palabras.]

### Referencias

[Lista consolidada de referencias bibliograficas en formato APA 7]
```

## 5. Ejemplo

### Input (datos canonicos)

- **problema_texto**: "Reducida capacidad productiva y de comercializacion de pequenos productores agropecuarios del altiplano boliviano"
- **cd1**: "Limitado acceso a tecnologias de produccion apropiadas"
- **cd2**: "Debil articulacion con mercados formales"
- **cd3**: "Escasa disponibilidad de asistencia tecnica especializada"
- **og_texto**: "Incrementada la capacidad productiva y de comercializacion de 1,200 pequenos productores agropecuarios del altiplano boliviano"
- **organizacion_nombre**: "Fundacion Desarrollo Sostenible"
- **poblacion_directa**: "1,200 familias productoras (60% mujeres jefas de hogar) de 8 municipios del Departamento de Oruro"

### Output (fragmento del Bloque 1)

> El problema central que motiva la presente intervencion es la "Reducida capacidad productiva y de comercializacion de pequenos productores agropecuarios del altiplano boliviano". Segun datos del Censo Agropecuario 2023, el 73% de las unidades productivas familiares del altiplano boliviano operan con rendimientos inferiores al 40% de su potencial tecnico, generando ingresos promedio de 1,850 BOB/mes (236 EUR al TC 7.85) frente a un costo de canasta basica de 2,400 BOB/mes. Esta brecha de productividad se ha profundizado un 12% en los ultimos 5 anios (INE, 2024), configurando un ciclo de pobreza que afecta directamente a las 1,200 familias productoras identificadas como poblacion meta del proyecto. El analisis causal revela que el limitado acceso a tecnologias de produccion apropiadas, la debil articulacion con mercados formales y la escasa disponibilidad de asistencia tecnica especializada operan como factores interdependientes que perpetuan la situacion descrita.

## 6. Reglas de Negocio

- La justificacion es una seccion OBLIGATORIA en todas las plantillas de financiamiento EU/ONG.
- Extension minima total: 1500 palabras.
- Cada bloque argumentativo: minimo 1 parrafo de 150+ palabras.
- Los datos canonicos (problema, OG, OEs, beneficiarios) se copian TEXTUALMENTE (C18).
- Las cifras deben ser consistentes con el resto del documento (C19, C20, C21).
- PROHIBIDO inventar datos estadisticos — usar placeholders "[DATO: fuente]" si no hay dato real.
- Las referencias se consolidan al final (R5), nunca se repiten inline.
- La justificacion NO repite la descripcion del proyecto — argumenta POR QUE es necesario.
- Cada afirmacion debe estar respaldada por al menos un dato cuantitativo o referencia.

## 7. Estandar de Calidad

- Extension minima: 1500 palabras (7 parrafos de 150+ palabras + tabla + referencias)
- Parrafos minimo 150 palabras con estructura: afirmacion - evidencia - analisis - conexion
- Datos cuantitativos concretos en cada parrafo (cifras, porcentajes, montos, fechas)
- Tono: consultor senior EuropeAid/PCM con 20+ anios de experiencia
- PROHIBIDO: frases genericas, texto sin datos, parrafos menores a 3 oraciones
- PROHIBIDO: meta-comentarios del LLM (R8)
- Referencias APA 7 cuando se citen estudios o fuentes

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- NUNCA tablas de texto con "|" como separador en el documento final
