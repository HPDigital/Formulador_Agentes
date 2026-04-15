---
name: skill-f21-creador-arbol-objetivos
description: >
  Transforma el arbol de problemas en arbol de objetivos mediante conversion
  sistematica de formulaciones negativas a positivas. Genera datos canonicos
  inmutables: OBJ_CENTRAL, MEDIO_D1..D5, MEDIO_I1..I5, FIN_D1..FIN_D5, FIN_I1..FIN_I5.
  Tipo autonomo. Requiere arbol de problemas validado.
interaction_type: autonomous
---

# Skill F2.1 — Creador de Arbol de Objetivos

## 1. Proposito

Transformar el arbol de problemas ya validado en un arbol de objetivos completo,
mediante la conversion sistematica de formulaciones negativas a formulaciones
positivas y deseadas. El arbol de objetivos describe la realidad mejorada que
se quiere alcanzar.

**LOGICA BASE:**
- Problema central → Objetivo central
- Causas directas → Medios directos
- Causas estructurales/indirectas → Medios indirectos
- Consecuencias directas → Fines directos
- Consecuencias sistemicas/indirectas → Fines indirectos

**FUNCION CANONICA**: Al ser validada, el sistema extrae automaticamente las
siguientes definiciones con IDs unicos para inyeccion textual en TODOS los
prompts downstream (regla C18: copiar textualmente, no parafrasear):

| ID Canonico | Clave en ContextMemory | Definicion |
|-------------|----------------------|------------|
| `OBJ_CENTRAL` | `canonical.obj_central` | Objetivo central (problema resuelto como estado positivo) |
| `MEDIO_D1`..`MEDIO_D5` | `canonical.medio_d1`..`canonical.medio_d5` | Medios directos (causas directas transformadas) |
| `MEDIO_I1`..`MEDIO_I5` | `canonical.medio_i1`..`canonical.medio_i5` | Medios indirectos (causas estructurales transformadas) |
| `FIN_D1`..`FIN_D5` | `canonical.fin_d1`..`canonical.fin_d5` | Fines directos (consecuencias directas transformadas) |
| `FIN_I1`..`FIN_I5` | `canonical.fin_i1`..`canonical.fin_i5` | Fines indirectos (consecuencias sistemicas transformadas) |

Block ID: `f2.arbol_objetivos`
Tipo de bloque: `autonomo`

## 2. Contrato de Datos

### Requires (inputs — del DataBus / ContextMemory)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.problema_texto` | `str` | Problema central (PC) |
| `canonical.cd1`..`canonical.cd5` | `str` | 5 causas directas (CD1-CD5) |
| `canonical.ce1`..`canonical.ce5` | `str` | 5 causas estructurales (CE1-CE5) |
| `Keys.CONSECUENCIAS_DIRECTAS` | `list[str]` | Consecuencias directas del arbol |
| `Keys.CONSECUENCIAS_SISTEMICAS` | `list[str]` | Consecuencias sistemicas del arbol |

### Provides (outputs — al DataBus + ContextMemory canonica)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.obj_central` | `str` | Objetivo central — extraccion automatica |
| `canonical.medio_d1`..`canonical.medio_d5` | `str` | Medios directos — extraccion automatica |
| `canonical.medio_i1`..`canonical.medio_i5` | `str` | Medios indirectos — extraccion automatica |
| `canonical.fin_d1`..`canonical.fin_d5` | `str` | Fines directos — extraccion automatica |
| `canonical.fin_i1`..`canonical.fin_i5` | `str` | Fines indirectos — extraccion automatica |

## 3. Metodologia de Conversion

### Principio fundamental

El arbol de objetivos NO se inventa aparte. Se redacta directamente a partir
del arbol de problemas mediante conversion sistematica de formulaciones
negativas a formulaciones positivas y deseadas.

### Tabla de conversion negativo → positivo

| Formulacion negativa | Formulacion positiva |
|---------------------|---------------------|
| bajo, escaso, limitado, insuficiente | mejorado, incrementado, mayor, adecuado |
| debil, deteriorado | fortalecido, recuperado |
| alta vulnerabilidad | reducida vulnerabilidad |
| falta de, ausencia de, carencia de | disponibilidad de, presencia de, dotacion de |
| reduccion de | incremento de |
| inseguridad | seguridad mejorada |
| dependencia | mayor autosuficiencia |

### Reglas estrictas de conversion

1. **Cada elemento del arbol de problemas DEBE tener su equivalente positivo** — no se omite ninguno.
2. **No romper la logica causal** — si X causaba Y en el arbol de problemas, entonces X-positivo contribuye a Y-positivo en el arbol de objetivos.
3. **Formulaciones claras y no retoricas** — PROHIBIDO: "desarrollo integral", "vida digna", "bienestar colectivo", "mejor futuro".
4. **Los medios son condiciones, no actividades** — redactar como estados alcanzados, no como acciones ejecutadas.
   - MAL: "Construccion de reservorios"
   - BIEN: "Mayor capacidad de almacenamiento de agua"
   - MAL: "Capacitacion realizada a productores"
   - BIEN: "Productores con mayores capacidades tecnicas"
5. **Mantener el mismo nivel de especificidad** del problema original.
   - Si el problema era "Escasa disponibilidad de agua para riego en parcelas familiares"
   - NO poner "Mejor desarrollo agricola" (demasiado vago)
   - SI poner "Mayor disponibilidad de agua para riego en parcelas familiares"
6. **No basta con inversion literal** — la frase debe quedar positiva, clara y tecnicamente coherente.
   - MAL: "No dependencia del mercado" (inversion literal)
   - BIEN: "Mayor autosuficiencia alimentaria de los hogares"
7. **Conservar la jerarquia** — si habia niveles en el arbol de problemas, mantenerlos en el arbol de objetivos.
8. **Max 15 palabras por formulacion** — coherente con regla C8.

## 4. Formato de Salida (Markdown con headings obligatorios)

IMPORTANTE: El LLM DEBE usar los headings exactos listados abajo. El sistema de
extraccion canonica usa regex sobre estos headings para extraer los IDs.

```markdown
## Arbol de Objetivos

### Objetivo central

[Problema central transformado en estado positivo deseado, max 15 palabras]

### Medios directos

1. [CD1 transformada en medio directo]
2. [CD2 transformada en medio directo]
3. [CD3 transformada en medio directo]
4. [CD4 transformada en medio directo]
5. [CD5 transformada en medio directo]

### Medios indirectos

1. [CE1 transformada en medio indirecto]
2. [CE2 transformada en medio indirecto]
3. [CE3 transformada en medio indirecto]
4. [CE4 transformada en medio indirecto]
5. [CE5 transformada en medio indirecto]

### Fines directos

1. [Consecuencia directa 1 transformada en fin positivo]
2. [Consecuencia directa 2 transformada en fin positivo]
3. [Consecuencia directa 3 transformada en fin positivo]
4. [Consecuencia directa 4 transformada en fin positivo]
5. [Consecuencia directa 5 transformada en fin positivo]

### Fines indirectos

1. [Consecuencia sistemica 1 transformada en fin superior]
2. [Consecuencia sistemica 2 transformada en fin superior]
3. [Consecuencia sistemica 3 transformada en fin superior]
4. [Consecuencia sistemica 4 transformada en fin superior]
5. [Consecuencia sistemica 5 transformada en fin superior]

### Tabla de trazabilidad problema → objetivo

| Nivel | Arbol de Problemas | Arbol de Objetivos | Relacion |
|-------|-------------------|-------------------|----------|
| Central | [problema] | [objetivo] | PC → OBJ_CENTRAL |
| Causa D1 → Medio D1 | [CD1] | [medio D1] | CD1 → MEDIO_D1 |
| Causa D2 → Medio D2 | [CD2] | [medio D2] | CD2 → MEDIO_D2 |
| ... | ... | ... | ... |
| Efecto D1 → Fin D1 | [consecuencia D1] | [fin D1] | CONS_D1 → FIN_D1 |
| ... | ... | ... | ... |

### Validacion de coherencia

**Checks:**
- Todos los elementos del arbol de problemas tienen equivalente positivo
- Logica causal conservada (medios → objetivo → fines)
- Formulaciones claras, concretas, observables
- Sin actividades disfrazadas de objetivos
- Sin sloganes vagos ni retorica

**Nota:** Los medios directos (MEDIO_D1..D5) son la FUENTE DIRECTA de los Objetivos Especificos (OEs). En la subfase F2.2, cada MEDIO_D se convierte en un OE. El objetivo central (OBJ_CENTRAL) es la FUENTE DIRECTA del Objetivo General (OG). Esta derivacion es obligatoria, no opcional.
```

## 5. Reglas de Negocio

- El arbol de problemas DEBE estar completo y validado antes de ejecutar este skill.
- Los datos canonicos del arbol de problemas (PC, CD1-CD5, CE1-CE5) se leen desde ContextMemory.
- Consecuencias directas y sistemicas se leen desde upstream_outputs o DataBus.
- La conversion es 1:1 — cada causa tiene exactamente un medio, cada efecto un fin.
- El objetivo central NUNCA es una actividad ni una solucion — es un estado deseado.
- Los medios directos son la base para formular OEs en F2.2.
- Los fines son resultados esperados que se verificaran en la evaluacion.

## 6. Ejemplo Completo

### Arbol de Problemas (input)

**Problema central:** Bajo rendimiento de cultivos por hectarea en Vila Vila durante periodos de sequia

**Causas directas:**
1. Escasa retencion de humedad en los suelos
2. Limitada disponibilidad de agua para riego
3. Bajo conocimiento tecnico sobre practicas agricolas adaptadas al clima
4. Insuficiente diversificacion productiva
5. Debil organizacion comunitaria para gestion de recursos

**Causas estructurales:**
1. Debil cobertura vegetal en areas productivas
2. Infraestructura hidrica insuficiente
3. Escaso acceso a asistencia tecnica rural
4. Politicas publicas que incentivan monocultivo
5. Ausencia historica de cooperativas funcionales

**Consecuencias directas:**
1. Disminucion de la produccion agricola familiar
2. Reduccion de ingresos de los hogares
3. Mayor dependencia de importacion de alimentos
4. Perdida de agrobiodiversidad local
5. Abandono progresivo de parcelas productivas

**Consecuencias sistemicas:**
1. Mayor inseguridad alimentaria
2. Mayor vulnerabilidad economica frente a eventos climaticos
3. Migracion rural-urbana acelerada
4. Degradacion progresiva de ecosistemas productivos
5. Debilitamiento del tejido social comunitario

### Arbol de Objetivos (output esperado)

**Objetivo central:** Mejorado rendimiento de cultivos por hectarea en Vila Vila durante periodos de sequia

**Medios directos:**
1. Mayor retencion de humedad en los suelos
2. Mayor disponibilidad de agua para riego
3. Mejorado conocimiento tecnico sobre practicas agricolas adaptadas al clima
4. Incrementada diversificacion productiva
5. Fortalecida organizacion comunitaria para gestion de recursos

**Medios indirectos:**
1. Incrementada cobertura vegetal en areas productivas
2. Infraestructura hidrica mejorada
3. Mayor acceso a asistencia tecnica rural
4. Politicas publicas que promueven diversificacion productiva
5. Cooperativas funcionales establecidas y operativas

**Fines directos:**
1. Incrementada produccion agricola familiar
2. Incrementados ingresos de los hogares
3. Mayor autosuficiencia alimentaria local
4. Preservada agrobiodiversidad local
5. Parcelas productivas activas y en uso

**Fines indirectos:**
1. Mejorada seguridad alimentaria
2. Reducida vulnerabilidad economica frente a eventos climaticos
3. Estabilizada poblacion rural con menores tasas de migracion
4. Ecosistemas productivos en proceso de recuperacion
5. Fortalecido tejido social comunitario

## 7. Reglas de formato para extraccion canonica

- **OBJ_CENTRAL**: El extractor busca texto bajo "### Objetivo central".
- **MEDIO_D1..D5**: El extractor busca items numerados bajo "### Medios directos".
- **MEDIO_I1..I5**: El extractor busca items numerados bajo "### Medios indirectos".
- **FIN_D1..D5**: El extractor busca items numerados bajo "### Fines directos".
- **FIN_I1..I5**: El extractor busca items numerados bajo "### Fines indirectos".

## 8. Dependencias de Servicios

- **AIService**: Llamada via Orchestrator para generar la conversion.
- **ContextMemory**: Lectura de PC, CD1-CD5, CE1-CE5 (canonicos inmutables).
- **DataBus/upstream_outputs**: Lectura de consecuencias directas y sistemicas.

## 9. Estandar de Calidad

- Extension minima: 1500 palabras para el contenido narrativo
- Parrafos minimo 150 palabras con estructura: afirmacion → evidencia → analisis → conexion
- Tono: consultor senior PCM/EuropeAid, nivel doctoral
- PROHIBIDO: frases genericas, texto sin precision, formulaciones retoricas
- La tabla de trazabilidad es OBLIGATORIA — muestra la correspondencia 1:1

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por parrafo introductorio (80+ palabras)
- CADA tabla seguida por parrafo analitico (100+ palabras)
- NUNCA tablas de texto con "|" como separador en el documento final
