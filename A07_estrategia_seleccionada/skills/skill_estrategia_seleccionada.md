---
name: estrategia-seleccionada
description: >
  Skill para ejecutar el paso de "Estrategia Seleccionada" (Análisis y Selección de Estrategias)
  dentro de la metodología del Marco Lógico / Enfoque del Marco Lógico (EML/LFA). 
  Toma como insumo el Árbol de Problemas y el Árbol de Objetivos ya validados, 
  y produce como output la estrategia de intervención seleccionada con su justificación,
  los clusters identificados, la matriz de evaluación multicriterio, y el mapeo 
  medios-fines que alimentará directamente la Matriz del Marco Lógico.
  Triggers: "seleccionar estrategia", "análisis de alternativas", "análisis de estrategias",
  "strategy selection", "strategy analysis", "elegir estrategia", "scoping", "clustering",
  "selección de alternativas", "qué estrategia elegir", "estrategia del proyecto".
metadata:
  version: "1.0"
  date: "2026-04-02"
  author: "Herwig Borr"
  methodology: "PCM/EML - Basado en EC EuropeAid, NORAD, Sida, FAO, MDF, GTZ/GIZ"
  changelog: "Versión inicial — metodología completa de clustering, scoping y selección multicriterio"
---

# 🎯 ESTRATEGIA SELECCIONADA — Skill v1.0

> **Versión**: 1.0 | **Última actualización**: 2026-04-02  
> **Propósito**: Guía metodológica completa para ejecutar el paso de **Análisis y Selección de Estrategias** dentro del Enfoque del Marco Lógico (EML / LFA), partiendo del Árbol de Problemas y Árbol de Objetivos ya validados.

---

## 📖 Tabla de Contenidos

1. [Contexto Metodológico](#1-contexto-metodológico)
2. [Insumos Requeridos (Inputs)](#2-insumos-requeridos-inputs)
3. [Procedimiento Paso a Paso](#3-procedimiento-paso-a-paso)
4. [Criterios de Evaluación](#4-criterios-de-evaluación)
5. [Herramientas de Apoyo](#5-herramientas-de-apoyo)
6. [Outputs Esperados](#6-outputs-esperados)
7. [Reglas de Validación](#7-reglas-de-validación)
8. [Errores Comunes y Mitigación](#8-errores-comunes-y-mitigación)
9. [Integración con Otros Pasos del EML](#9-integración-con-otros-pasos-del-eml)
10. [Plantillas y Schemas](#10-plantillas-y-schemas)
11. [Glosario](#11-glosario)
12. [Referencias](#12-referencias)

---

## 1. Contexto Metodológico

### 1.1 ¿Dónde se ubica este paso?

Dentro del Enfoque del Marco Lógico (EML/LFA), la **Selección de Estrategias** es el **cuarto paso analítico**, ubicado entre el Análisis de Objetivos y la formulación de la Matriz del Marco Lógico:

```
Análisis de Partes Interesadas (Stakeholders)
         ↓
Análisis de Problemas (Árbol de Problemas)
         ↓
Análisis de Objetivos (Árbol de Objetivos)
         ↓
★ ANÁLISIS Y SELECCIÓN DE ESTRATEGIAS ← ESTE SKILL
         ↓
Formulación de la Matriz del Marco Lógico (Logframe)
         ↓
Planificación de Actividades y Recursos
```

### 1.2 ¿Qué es el Análisis de Estrategias?

Es la evaluación crítica de las diferentes formas alternativas de alcanzar los objetivos identificados en el Árbol de Objetivos, y la selección de una o más cadenas medios-fines para su inclusión en la intervención propuesta. 

Según la terminología PCM/EuropeAid: es la **"identificación de las diferentes estrategias u opciones para alcanzar las soluciones, seleccionando la más apropiada"** sobre la base de criterios acordados.

### 1.3 Principios Rectores

- **Participativo**: La selección debe involucrar a las partes interesadas clave.
- **Basado en evidencia**: Los criterios deben ser explícitos y documentados.
- **Iterativo**: Se puede (y debe) volver al Árbol de Objetivos si la selección revela inconsistencias.
- **Transparente**: Las razones de inclusión y exclusión de estrategias deben quedar registradas.
- **Realista**: Los recursos, mandato y capacidades de la organización implementadora son restricciones reales.

---

## 2. Insumos Requeridos (Inputs)

### 2.1 Insumos Obligatorios

| # | Insumo | Descripción | Formato Esperado |
|---|--------|-------------|------------------|
| 1 | **Árbol de Problemas validado** | Diagrama con problema central, causas (directas e indirectas) y efectos (directos e indirectos), con relaciones causales verificadas | Diagrama jerárquico o texto estructurado con niveles de causalidad |
| 2 | **Árbol de Objetivos validado** | Imagen especular positiva del árbol de problemas, con relaciones medios-fines verificadas | Diagrama jerárquico o texto estructurado con niveles medios-fines |
| 3 | **Análisis de Partes Interesadas** | Identificación de actores clave, sus intereses, influencia, capacidades y posición frente al proyecto | Matriz o tabla de stakeholders |

### 2.2 Insumos Recomendados (mejoran la calidad de la selección)

| # | Insumo | Descripción | Uso |
|---|--------|-------------|-----|
| 4 | **Análisis de contexto** | Información sobre el entorno político, económico, social, institucional | Informa criterios de viabilidad y riesgo |
| 5 | **Lecciones aprendidas** | Evaluaciones de intervenciones similares previas | Benchmarking de estrategias |
| 6 | **Mandato institucional** | Misión, visión, áreas temáticas y capacidades de la organización implementadora | Filtro de pertinencia organizacional |
| 7 | **Marco presupuestario indicativo** | Estimación del presupuesto disponible o rangos del donante | Filtro de factibilidad financiera |
| 8 | **Políticas del donante** | Prioridades temáticas, geográficas y transversales del financiador | Filtro de alineamiento |
| 9 | **Línea de base (si disponible)** | Datos cuantitativos/cualitativos del estado actual | Calibra el realismo de las estrategias |

### 2.3 Precondiciones

Antes de iniciar este paso, verificar que:

- [ ] El Árbol de Problemas ha sido validado por las partes interesadas.
- [ ] El Árbol de Objetivos refleja correctamente la conversión positiva de cada problema en objetivo.
- [ ] Las relaciones medios-fines del Árbol de Objetivos han sido revisadas (¿son necesarias y suficientes?).
- [ ] Se han eliminado objetivos no realistas del Árbol de Objetivos.
- [ ] Se han agregado objetivos intermedios donde sea necesario.

---

## 3. Procedimiento Paso a Paso

### PASO 1: Identificación de Ramas Estratégicas (Clustering)

**Objetivo**: Agrupar los objetivos del Árbol de Objetivos en conjuntos coherentes que representen posibles líneas de acción diferenciadas.

**Procedimiento**:

1. **Visualizar el Árbol de Objetivos completo** con todos los niveles (objetivo global → objetivo específico/propósito → resultados/medios → medios de nivel inferior).

2. **Identificar agrupaciones naturales** de objetivos de nivel inferior (medios/raíces del árbol) según uno o más criterios de agrupación:
   - **Por temática/sector**: Educación, salud, infraestructura, gobernanza, etc.
   - **Por tipo de actividad requerida**: Capacitación, construcción, equipamiento, reforma institucional, etc.
   - **Por área geográfica**: Zona urbana vs. rural, regiones específicas, etc.
   - **Por expertise requerida**: Competencias técnicas similares.
   - **Por grupo beneficiario**: Diferentes poblaciones meta.

3. **Delimitar cada cluster** marcándolos visualmente sobre el Árbol de Objetivos (con colores, líneas punteadas o numeración).

4. **Nombrar cada cluster** con una etiqueta descriptiva que sintetice la línea estratégica (ej: "Fortalecimiento de capacidades docentes", "Mejora de infraestructura escolar", "Participación comunitaria").

5. **Verificar que cada cluster**:
   - Contiene al menos una cadena medios-fines completa (desde un medio raíz hasta contribuir al objetivo específico/propósito).
   - Es internamente coherente (los objetivos del cluster se refuerzan mutuamente).
   - Es suficientemente diferenciado de los otros clusters.

**Output del Paso 1**: Árbol de Objetivos con clusters identificados y nombrados.

---

### PASO 2: Definición de Estrategias Alternativas (Scoping)

**Objetivo**: A partir de los clusters, formular estrategias alternativas concretas que podrían constituir la intervención.

**Procedimiento**:

1. **Formular cada estrategia alternativa** como una combinación de uno o más clusters:
   - **Estrategia A**: Cluster 1 solo (enfoque especializado/focalizado).
   - **Estrategia B**: Cluster 2 solo (enfoque alternativo).
   - **Estrategia C**: Cluster 1 + Cluster 2 (enfoque integrado).
   - **Estrategia D**: Cluster 1 + Cluster 3 (enfoque combinado diferente).
   - Etc.

2. **Para cada estrategia alternativa, describir**:
   - **Nombre descriptivo** de la estrategia.
   - **Clusters incluidos** (referencia a los clusters del Paso 1).
   - **Lógica de intervención resumida**: Cómo la combinación de clusters contribuye al objetivo específico.
   - **Principales actividades implícitas** (nivel indicativo, no detallado).
   - **Grupos beneficiarios principales** alcanzados.
   - **Recursos estimados** (orden de magnitud: bajo/medio/alto).

3. **Primer filtro de viabilidad rápida** — Descartar estrategias que claramente:
   - Exceden las capacidades de la organización implementadora.
   - No se alinean con el mandato institucional.
   - Superan ampliamente el presupuesto disponible.
   - Son políticamente inviables en el contexto dado.
   - Duplican intervenciones existentes.

**Output del Paso 2**: Lista corta de 2-5 estrategias alternativas viables, cada una descrita según la plantilla anterior.

---

### PASO 3: Evaluación Multicriterio de las Estrategias

**Objetivo**: Evaluar sistemáticamente cada estrategia alternativa contra criterios ponderados para identificar la más apropiada.

**Procedimiento**:

1. **Seleccionar los criterios de evaluación** (ver Sección 4 para la lista completa de criterios). Como mínimo, incluir:

   **Criterios fundamentales (siempre presentes)**:
   - Pertinencia / Adecuación
   - Factibilidad (técnica, financiera, organizacional)
   - Eficacia esperada / Impacto potencial
   - Sostenibilidad
   
   **Criterios contextuales (según la situación)**:
   - Urgencia / Sensibilidad temporal
   - Aceptabilidad por las partes interesadas
   - Riesgo
   - Alineamiento con políticas del donante
   - Temas transversales (género, medioambiente, DDHH)
   - Complementariedad con otras intervenciones
   - Innovación / Valor añadido

2. **Ponderar los criterios**: Asignar pesos relativos (suma = 100%) según la importancia acordada por las partes interesadas. Si no hay consenso, usar pesos iguales como default.

3. **Evaluar cada estrategia** contra cada criterio usando una escala uniforme:
   - Escala recomendada: 1 (muy bajo) a 5 (muy alto).
   - Cada puntuación debe tener una justificación breve documentada.

4. **Calcular puntuación ponderada total** para cada estrategia:
   ```
   Puntuación_total = Σ (Peso_criterio_i × Puntuación_estrategia_i)
   ```

5. **Analizar resultados**:
   - Identificar la estrategia con mayor puntuación total.
   - Verificar si hay criterios "eliminatorios" (knock-out) donde una puntuación ≤ 1 descalifica la estrategia independientemente del total.
   - Analizar la sensibilidad: ¿cambia la selección si se modifican ligeramente los pesos?

6. **Discutir y validar** el resultado con las partes interesadas.

**Output del Paso 3**: Matriz multicriterio completa con puntuaciones, ponderaciones y ranking de estrategias.

---

### PASO 4: Selección y Justificación de la Estrategia

**Objetivo**: Formalizar la decisión y documentar la justificación.

**Procedimiento**:

1. **Declarar la estrategia seleccionada** con su nombre, descripción y clusters que la componen.

2. **Redactar la justificación de selección** que incluya:
   - Por qué se seleccionó esta estrategia sobre las demás.
   - Cómo aborda las causas principales del problema central.
   - Cómo se alinea con el mandato institucional y las prioridades del donante.
   - Qué riesgos principales se identifican y cómo se mitigarán.
   - Qué supuestos (assumptions) deben cumplirse para su éxito.

3. **Documentar las estrategias NO seleccionadas** con las razones de su exclusión (para transparencia y trazabilidad).

4. **Definir el alcance (scope) de la intervención**:
   - Qué objetivos del Árbol de Objetivos quedan DENTRO del proyecto.
   - Qué objetivos quedan FUERA pero son relevantes (posibles complementariedades futuras).
   - Qué objetivos se convierten en SUPUESTOS (condiciones externas necesarias pero fuera del control del proyecto).

**Output del Paso 4**: Documento de estrategia seleccionada con justificación completa.

---

### PASO 5: Mapeo de la Estrategia a la Lógica de Intervención

**Objetivo**: Traducir la estrategia seleccionada en los elementos que alimentarán directamente la Matriz del Marco Lógico.

**Procedimiento**:

1. **Identificar la jerarquía de objetivos** a partir de la estrategia seleccionada:

   | Nivel del Marco Lógico | Fuente en el Árbol de Objetivos |
   |---|---|
   | **Objetivo General (Goal/Impact)** | Objetivos del nivel MÁS ALTO del árbol (efectos positivos de largo plazo) |
   | **Objetivo Específico (Purpose/Outcome)** | El objetivo central del árbol (imagen positiva del problema central) |
   | **Resultados (Outputs)** | Los objetivos inmediatamente debajo del propósito, DENTRO de los clusters seleccionados |
   | **Actividades (Activities)** | Los medios del nivel más bajo de los clusters seleccionados (se detallarán más en la planificación) |

2. **Verificar la lógica vertical**:
   - ¿Los resultados propuestos son necesarios y suficientes para lograr el objetivo específico?
   - ¿Las actividades implícitas son necesarias y suficientes para producir cada resultado?
   - Si no → agregar resultados o actividades faltantes.

3. **Identificar supuestos iniciales**: 
   - Los objetivos del árbol que quedaron FUERA de la estrategia seleccionada pero que influyen en el logro de los resultados.
   - Las condiciones del contexto que deben mantenerse.

4. **Estimar indicativamente los medios (inputs) necesarios**:
   - Personal, equipamiento, materiales, capacitación, transporte, etc.
   - Costo estimado de orden de magnitud.

**Output del Paso 5**: Borrador de la lógica de intervención lista para la Matriz del Marco Lógico.

---

## 4. Criterios de Evaluación

### 4.1 Criterios Fundamentales (obligatorios)

#### 4.1.1 Pertinencia / Adecuación
- ¿La estrategia aborda las causas principales del problema central?
- ¿Responde a las necesidades prioritarias de los beneficiarios?
- ¿Se alinea con las políticas nacionales/sectoriales del país?
- ¿Se adecúa a los objetivos de la organización implementadora?
- ¿Está alineada con las prioridades del donante/financiador?

#### 4.1.2 Factibilidad
- **Técnica**: ¿Existen las tecnologías, metodologías y know-how necesarios?
- **Financiera**: ¿El costo estimado es compatible con el presupuesto disponible?
- **Organizacional/Institucional**: ¿La organización tiene la capacidad de implementarla?
- **Temporal**: ¿Es realista en el horizonte temporal del proyecto?
- **Política**: ¿Hay apoyo político o al menos no hay oposición activa?
- **Legal/Regulatoria**: ¿Es compatible con el marco legal vigente?

#### 4.1.3 Eficacia Esperada / Impacto Potencial
- ¿Cuál es la magnitud del cambio esperado en los beneficiarios?
- ¿Cuántos beneficiarios directos e indirectos se alcanzarían?
- ¿Cuál es la probabilidad de lograr el objetivo específico?
- ¿Genera efectos multiplicadores o de demostración?

#### 4.1.4 Sostenibilidad
- ¿Los beneficios se mantendrán después de finalizar el financiamiento externo?
- ¿Hay apropiación local (ownership) de la estrategia?
- ¿Se fortalecen capacidades locales permanentes?
- ¿Es compatible con la capacidad fiscal/financiera local para su continuidad?
- ¿Es ambientalmente sostenible?

### 4.2 Criterios Contextuales (según la situación)

| Criterio | Pregunta Clave | Cuándo Aplicar |
|---|---|---|
| **Urgencia** | ¿Es necesaria una respuesta inmediata? | Crisis, emergencias, ventanas de oportunidad |
| **Aceptabilidad** | ¿Es aceptable para beneficiarios, gobierno, donante? | Contextos con actores en conflicto |
| **Nivel de riesgo** | ¿Cuál es la probabilidad de fracaso? | Contextos inestables, innovaciones |
| **Complementariedad** | ¿Complementa otras intervenciones existentes? | Zonas con múltiples actores |
| **Género y equidad** | ¿Promueve igualdad de género e inclusión? | Siempre (transversal), pero peso variable |
| **Medioambiente** | ¿Tiene impacto ambiental positivo o neutro? | Proyectos con dimensión ambiental |
| **Innovación** | ¿Introduce enfoques nuevos con potencial de réplica? | Convocatorias que valoran innovación |
| **Costo-eficiencia** | ¿Relación favorable costo vs. resultados esperados? | Presupuestos limitados |
| **Ventaja comparativa** | ¿La organización tiene ventaja particular para esta estrategia? | Competencia entre organizaciones |

### 4.3 Escala de Evaluación Estándar

| Puntuación | Nivel | Descripción |
|---|---|---|
| 5 | Muy Alto | Cumple plenamente el criterio; evidencia sólida |
| 4 | Alto | Cumple en gran medida; algunas limitaciones menores |
| 3 | Medio | Cumple parcialmente; limitaciones significativas pero manejables |
| 2 | Bajo | Cumplimiento débil; riesgos/limitaciones importantes |
| 1 | Muy Bajo | No cumple o cumple marginalmente; riesgo de fracaso |
| 0 | Eliminatorio | Incumplimiento total que descalifica la estrategia (knock-out) |

---

## 5. Herramientas de Apoyo

### 5.1 Matriz Multicriterio Ponderada (herramienta principal)

```
| Criterio          | Peso (%) | Estrategia A | Estrategia B | Estrategia C |
|                   |          | Punt. | Pond. | Punt. | Pond. | Punt. | Pond. |
|-------------------|----------|-------|-------|-------|-------|-------|-------|
| Pertinencia       |   20%    |   4   |  0.80 |   5   |  1.00 |   3   |  0.60 |
| Factibilidad      |   25%    |   5   |  1.25 |   3   |  0.75 |   4   |  1.00 |
| Eficacia esperada |   20%    |   3   |  0.60 |   4   |  0.80 |   5   |  1.00 |
| Sostenibilidad    |   15%    |   4   |  0.60 |   3   |  0.45 |   4   |  0.60 |
| Género/Equidad    |   10%    |   3   |  0.30 |   4   |  0.40 |   3   |  0.30 |
| Riesgo (inverso)  |   10%    |   4   |  0.40 |   2   |  0.20 |   3   |  0.30 |
|-------------------|----------|-------|-------|-------|-------|-------|-------|
| TOTAL             |  100%    |       |  3.95 |       |  3.60 |       |  3.80 |
| RANKING           |          |       |  1°   |       |  3°   |       |  2°   |
```

### 5.2 Análisis SWOT por Estrategia (complementario)

Para cada estrategia alternativa, un análisis breve:
- **Fortalezas**: Ventajas intrínsecas de esta estrategia.
- **Debilidades**: Limitaciones internas.
- **Oportunidades**: Factores del contexto que favorecen su éxito.
- **Amenazas**: Riesgos externos que podrían impedir su éxito.

### 5.3 Árbol de Decisión Simplificado

```
¿La estrategia aborda las causas principales?
  ├── NO → DESCARTAR
  └── SÍ → ¿Es factible con los recursos disponibles?
              ├── NO → DESCARTAR (o reformular con alcance reducido)
              └── SÍ → ¿Es sostenible después del proyecto?
                          ├── NO → RIESGO ALTO (puede seleccionarse con mitigación)
                          └── SÍ → ¿Es aceptable por las partes interesadas?
                                      ├── NO → DESCARTAR (o negociar)
                                      └── SÍ → CANDIDATA → Evaluar con matriz multicriterio
```

### 5.4 Análisis de Sensibilidad

Verificar la robustez de la selección:
1. Variar los pesos de los criterios ±5-10%.
2. Si la estrategia seleccionada mantiene el primer puesto en la mayoría de variaciones → selección robusta.
3. Si el ranking cambia fácilmente → la selección es frágil y requiere discusión adicional.

---

## 6. Outputs Esperados

### 6.1 Output Principal: Documento de Estrategia Seleccionada

El output principal de este skill es un **documento estructurado** que contiene:

```
DOCUMENTO: ESTRATEGIA SELECCIONADA
====================================

1. RESUMEN EJECUTIVO
   - Estrategia seleccionada (nombre y descripción en 2-3 oraciones)
   - Justificación principal (1 párrafo)
   - Puntuación multicriterio obtenida

2. CLUSTERS IDENTIFICADOS
   Para cada cluster:
   - Nombre del cluster
   - Objetivos incluidos (referencia al Árbol de Objetivos)
   - Tipo de actividades implícitas
   - Grupo beneficiario principal

3. ESTRATEGIAS ALTERNATIVAS EVALUADAS
   Para cada estrategia (incluyendo las no seleccionadas):
   - Nombre y descripción
   - Clusters que la componen
   - Puntuación multicriterio
   - Razón de selección o exclusión

4. MATRIZ MULTICRITERIO COMPLETA
   - Criterios utilizados con ponderaciones
   - Puntuaciones por estrategia por criterio
   - Totales ponderados y ranking
   - Notas justificativas por puntuación

5. JUSTIFICACIÓN DETALLADA DE LA SELECCIÓN
   - Cómo la estrategia aborda las causas del problema
   - Alineamiento institucional y con el donante
   - Análisis de factibilidad
   - Análisis de sostenibilidad
   - Principales riesgos y mitigación
   - Supuestos clave

6. ALCANCE DE LA INTERVENCIÓN (SCOPE)
   - Objetivos DENTRO del proyecto (con referencia al árbol)
   - Objetivos FUERA del proyecto
   - Objetivos que se convierten en SUPUESTOS

7. BORRADOR DE LÓGICA DE INTERVENCIÓN
   - Objetivo General (Goal)
   - Objetivo Específico (Purpose)
   - Resultados esperados (Outputs)
   - Actividades principales (indicativas)
   - Supuestos iniciales
   - Medios/recursos estimados (orden de magnitud)

8. ESTRATEGIAS NO SELECCIONADAS (registro)
   Para cada una: nombre, razón de exclusión, posible uso futuro
```

### 6.2 Outputs Complementarios

| Output | Formato | Uso |
|--------|---------|-----|
| Árbol de Objetivos anotado con clusters | Diagrama (visual) | Comunicación con stakeholders |
| Matriz multicriterio | Tabla (Excel/CSV) | Archivo del proyecto, auditoría |
| Resumen de una página | Texto (1 pág) | Toma de decisiones ejecutiva |
| Mapeo estrategia → logframe | Tabla | Input directo para la Matriz del Marco Lógico |

---

## 7. Reglas de Validación

### 7.1 Validación de Inputs

| Regla | Verificación | Acción si falla |
|-------|-------------|-----------------|
| Árbol de Problemas presente | Existe documento o diagrama con problema central, causas y efectos | STOP: No iniciar sin este insumo |
| Árbol de Objetivos presente | Existe documento o diagrama con objetivo central, medios y fines | STOP: No iniciar sin este insumo |
| Coherencia Problema↔Objetivo | Cada problema tiene su contraparte positiva en el árbol de objetivos | Volver al paso de Análisis de Objetivos |
| Relaciones medios-fines válidas | Medios de nivel inferior contribuyen lógicamente a los de nivel superior | Revisar y corregir el Árbol de Objetivos |
| Mínimo 2 ramas diferenciables | El Árbol de Objetivos tiene al menos 2 líneas de acción distintas | Si solo hay una línea, la "selección" es trivial — documentar y pasar al logframe |

### 7.2 Validación del Proceso

| Regla | Verificación |
|-------|-------------|
| Mínimo 2 estrategias evaluadas | Se evaluaron al menos 2 alternativas (salvo caso trivial) |
| Criterios mínimos aplicados | Al menos Pertinencia + Factibilidad + Eficacia + Sostenibilidad |
| Ponderaciones suman 100% | Los pesos de los criterios suman exactamente 100% |
| No hay puntuaciones sin justificación | Cada puntuación tiene al menos una oración de respaldo |
| Criterio knock-out verificado | Se revisó si alguna estrategia tiene puntuación 0 en algún criterio |

### 7.3 Validación de Outputs

| Regla | Verificación |
|-------|-------------|
| Estrategia seleccionada declarada | Existe un nombre y descripción clara de la estrategia elegida |
| Justificación documentada | Existe texto argumentado de por qué se eligió esta estrategia |
| Estrategias excluidas registradas | Todas las alternativas no elegidas tienen razón de exclusión |
| Lógica de intervención mapeada | Existe borrador de Objetivo General, Específico, Resultados y Actividades |
| Supuestos iniciales identificados | Existe lista de condiciones externas necesarias |
| Trazabilidad al Árbol de Objetivos | Cada resultado puede rastrearse a un objetivo del árbol |

---

## 8. Errores Comunes y Mitigación

### 8.1 En el Clustering

| Error | Consecuencia | Mitigación |
|-------|-------------|-----------|
| Clusters demasiado amplios | No se pueden diferenciar estrategias reales | Subdividir hasta que cada cluster represente un tipo de actividad distinto |
| Clusters demasiado estrechos | Proliferación de estrategias triviales | Agrupar clusters similares que requieran expertise similar |
| Ignorar cadenas medios-fines | Clusters que no conectan con el propósito | Verificar que cada cluster tenga al menos una cadena completa |
| Clustering solo por sector | Se pierden agrupaciones por geografía o beneficiario | Considerar múltiples criterios de agrupación |

### 8.2 En la Evaluación

| Error | Consecuencia | Mitigación |
|-------|-------------|-----------|
| Criterios vagos | Puntuaciones inconsistentes y subjetivas | Definir preguntas-guía claras para cada criterio |
| Pesos iguales por defecto cuando hay claridad | Se diluye la importancia de criterios clave | Facilitar discusión de ponderación antes de puntuar |
| Sesgo de confirmación | Se favorece la estrategia preferida a priori | Puntuar criterio por criterio (no estrategia por estrategia) |
| Olvidar criterios knock-out | Se selecciona una estrategia inviable | Verificar puntuaciones 0-1 antes de sumar |
| No hacer análisis de sensibilidad | Falsa confianza en la robustez del resultado | Variar pesos ±10% y reportar si cambia el ranking |

### 8.3 En la Selección

| Error | Consecuencia | Mitigación |
|-------|-------------|-----------|
| Seleccionar demasiados clusters | Proyecto demasiado ambicioso / disperso | Respetar restricciones de presupuesto y capacidad |
| No documentar exclusiones | Pérdida de trazabilidad y legitimidad | Registrar siempre la razón de cada exclusión |
| Confundir objetivo específico con resultado | Lógica de intervención mal estructurada | El objetivo específico = 1 solo (imagen positiva del problema central) |
| Omitir supuestos | Se ignoran riesgos críticos | Los objetivos fuera del scope son candidatos naturales a supuestos |

---

## 9. Integración con Otros Pasos del EML

### 9.1 Conexión Aguas Arriba

```
DESDE Análisis de Stakeholders:
  → Informa criterio de "Aceptabilidad por partes interesadas"
  → Identifica quién participa en la selección de estrategia

DESDE Árbol de Problemas:
  → Las causas raíz del problema son los "medios" del Árbol de Objetivos
  → Las cadenas causales informan qué clusters tienen mayor poder explicativo

DESDE Árbol de Objetivos:
  → INPUT DIRECTO: Base sobre la cual se identifican clusters
  → Las relaciones medios-fines definen las cadenas estratégicas
```

### 9.2 Conexión Aguas Abajo

```
HACIA Matriz del Marco Lógico:
  → Objetivo General: del nivel superior del Árbol de Objetivos
  → Objetivo Específico: del objetivo central (propósito)
  → Resultados: de los medios de primer nivel DENTRO de la estrategia seleccionada
  → Actividades: de los medios de nivel inferior DENTRO de la estrategia seleccionada
  → Supuestos: de los objetivos FUERA de la estrategia + condiciones del contexto

HACIA Planificación de Actividades:
  → Las actividades indicativas se detallan en un cronograma (Gantt)
  → Los medios/recursos se presupuestan

HACIA Análisis de Riesgos:
  → Los riesgos identificados en la evaluación multicriterio se profundizan
  → Los supuestos se clasifican por probabilidad e impacto
```

### 9.3 Iteración

La selección de estrategia puede revelar que:
- El Árbol de Objetivos necesita ajustes → **volver al Paso 3 del EML** (Análisis de Objetivos).
- Se identifican nuevas partes interesadas relevantes → **volver al Paso 1** (Análisis de Stakeholders).
- El problema central necesita reformulación → **volver al Paso 2** (Análisis de Problemas).

Esto es normal y esperado. El EML es iterativo por naturaleza.

---

## 10. Plantillas y Schemas

### 10.1 Schema JSON para integración con agentes (Formulador V4)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "EstrategiaSeleccionada",
  "description": "Output del paso de Selección de Estrategias en el EML/LFA",
  "type": "object",
  "required": ["metadata", "clusters", "estrategias_alternativas", "matriz_multicriterio", "estrategia_seleccionada", "logica_intervencion"],
  "properties": {
    "metadata": {
      "type": "object",
      "required": ["proyecto", "fecha", "version"],
      "properties": {
        "proyecto": { "type": "string" },
        "fecha": { "type": "string", "format": "date" },
        "version": { "type": "string" },
        "autor": { "type": "string" },
        "participantes": {
          "type": "array",
          "items": { "type": "string" }
        }
      }
    },
    "clusters": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "required": ["id", "nombre", "objetivos_incluidos", "tipo_actividades"],
        "properties": {
          "id": { "type": "string", "pattern": "^CL-[0-9]+$" },
          "nombre": { "type": "string" },
          "descripcion": { "type": "string" },
          "objetivos_incluidos": {
            "type": "array",
            "items": { "type": "string" },
            "minItems": 1
          },
          "tipo_actividades": { "type": "string" },
          "grupo_beneficiario": { "type": "string" },
          "expertise_requerida": { "type": "string" }
        }
      }
    },
    "estrategias_alternativas": {
      "type": "array",
      "minItems": 2,
      "items": {
        "type": "object",
        "required": ["id", "nombre", "clusters_incluidos", "descripcion"],
        "properties": {
          "id": { "type": "string", "pattern": "^EST-[A-Z]$" },
          "nombre": { "type": "string" },
          "clusters_incluidos": {
            "type": "array",
            "items": { "type": "string" },
            "minItems": 1
          },
          "descripcion": { "type": "string" },
          "actividades_indicativas": {
            "type": "array",
            "items": { "type": "string" }
          },
          "recursos_estimados": {
            "type": "string",
            "enum": ["bajo", "medio", "alto", "muy_alto"]
          },
          "seleccionada": { "type": "boolean" },
          "razon_exclusion": { "type": "string" }
        }
      }
    },
    "matriz_multicriterio": {
      "type": "object",
      "required": ["criterios", "evaluaciones", "ranking"],
      "properties": {
        "criterios": {
          "type": "array",
          "minItems": 4,
          "items": {
            "type": "object",
            "required": ["id", "nombre", "peso"],
            "properties": {
              "id": { "type": "string" },
              "nombre": { "type": "string" },
              "peso": { "type": "number", "minimum": 0, "maximum": 1 },
              "preguntas_guia": {
                "type": "array",
                "items": { "type": "string" }
              }
            }
          }
        },
        "evaluaciones": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["estrategia_id", "puntuaciones"],
            "properties": {
              "estrategia_id": { "type": "string" },
              "puntuaciones": {
                "type": "array",
                "items": {
                  "type": "object",
                  "required": ["criterio_id", "puntuacion", "justificacion"],
                  "properties": {
                    "criterio_id": { "type": "string" },
                    "puntuacion": { "type": "integer", "minimum": 0, "maximum": 5 },
                    "justificacion": { "type": "string", "minLength": 10 }
                  }
                }
              },
              "total_ponderado": { "type": "number" }
            }
          }
        },
        "ranking": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "posicion": { "type": "integer" },
              "estrategia_id": { "type": "string" },
              "puntuacion_total": { "type": "number" }
            }
          }
        },
        "sensibilidad": {
          "type": "object",
          "properties": {
            "robusto": { "type": "boolean" },
            "notas": { "type": "string" }
          }
        }
      }
    },
    "estrategia_seleccionada": {
      "type": "object",
      "required": ["estrategia_id", "nombre", "justificacion", "riesgos", "supuestos"],
      "properties": {
        "estrategia_id": { "type": "string" },
        "nombre": { "type": "string" },
        "resumen": { "type": "string" },
        "justificacion": { "type": "string", "minLength": 100 },
        "riesgos": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "riesgo": { "type": "string" },
              "probabilidad": { "type": "string", "enum": ["baja", "media", "alta"] },
              "impacto": { "type": "string", "enum": ["bajo", "medio", "alto"] },
              "mitigacion": { "type": "string" }
            }
          }
        },
        "supuestos": {
          "type": "array",
          "items": { "type": "string" },
          "minItems": 1
        }
      }
    },
    "scope": {
      "type": "object",
      "properties": {
        "objetivos_dentro": {
          "type": "array",
          "items": { "type": "string" }
        },
        "objetivos_fuera": {
          "type": "array",
          "items": { "type": "string" }
        },
        "objetivos_como_supuestos": {
          "type": "array",
          "items": { "type": "string" }
        }
      }
    },
    "logica_intervencion": {
      "type": "object",
      "required": ["objetivo_general", "objetivo_especifico", "resultados"],
      "properties": {
        "objetivo_general": { "type": "string" },
        "objetivo_especifico": { "type": "string" },
        "resultados": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "required": ["id", "enunciado"],
            "properties": {
              "id": { "type": "string", "pattern": "^R[0-9]+$" },
              "enunciado": { "type": "string" },
              "actividades_indicativas": {
                "type": "array",
                "items": { "type": "string" }
              },
              "medios_estimados": { "type": "string" }
            }
          }
        },
        "supuestos_iniciales": {
          "type": "array",
          "items": { "type": "string" }
        }
      }
    }
  }
}
```

### 10.2 Plantilla Markdown para el Documento de Estrategia

```markdown
# ESTRATEGIA SELECCIONADA — [Nombre del Proyecto]

**Fecha**: YYYY-MM-DD | **Versión**: X.X | **Autor(es)**: [nombres]

## 1. Resumen Ejecutivo
[2-3 oraciones: qué estrategia se seleccionó, por qué, y cuál es su puntuación]

## 2. Clusters Identificados
### Cluster CL-01: [Nombre]
- **Objetivos incluidos**: [lista]
- **Tipo de actividades**: [descripción]
- **Grupo beneficiario**: [descripción]

### Cluster CL-02: [Nombre]
[...repetir para cada cluster...]

## 3. Estrategias Alternativas Evaluadas
### Estrategia EST-A: [Nombre]
- **Clusters**: CL-01 + CL-02
- **Descripción**: [1-2 párrafos]
- **Estado**: Seleccionada / No seleccionada
- **Razón**: [justificación breve]

[...repetir para cada estrategia...]

## 4. Matriz Multicriterio
[Insertar tabla con criterios, pesos, puntuaciones y totales]

## 5. Justificación Detallada
### 5.1 Abordaje de causas principales
[texto]
### 5.2 Alineamiento institucional y con el donante
[texto]
### 5.3 Factibilidad
[texto]
### 5.4 Sostenibilidad
[texto]
### 5.5 Riesgos principales y mitigación
[tabla de riesgos]
### 5.6 Supuestos clave
[lista]

## 6. Alcance de la Intervención
### Objetivos DENTRO del proyecto
[lista con referencia al árbol]
### Objetivos FUERA del proyecto
[lista]
### Objetivos como SUPUESTOS
[lista]

## 7. Borrador de Lógica de Intervención
- **Objetivo General**: [enunciado]
- **Objetivo Específico**: [enunciado]
- **Resultado 1**: [enunciado]
  - Actividad 1.1: [indicativa]
  - Actividad 1.2: [indicativa]
- **Resultado 2**: [enunciado]
  - Actividad 2.1: [indicativa]
[...]

## 8. Estrategias No Seleccionadas (registro)
| Estrategia | Razón de exclusión | Posible uso futuro |
|---|---|---|
| EST-B: [nombre] | [razón] | [nota] |
```

---

## 11. Glosario

| Término | Definición |
|---------|-----------|
| **Árbol de Problemas** | Diagrama que muestra el problema central con sus causas (abajo) y efectos (arriba) en relaciones de causalidad |
| **Árbol de Objetivos** | Imagen especular positiva del árbol de problemas, donde cada problema se convierte en un objetivo y las relaciones causa-efecto se transforman en relaciones medios-fines |
| **Clustering** | Proceso de agrupar los objetivos del árbol en conjuntos coherentes que representen posibles líneas de acción |
| **Scoping** | Proceso de definir el alcance de la intervención seleccionando qué clusters formarán parte del proyecto |
| **Estrategia** | Una combinación específica de cadenas medios-fines (clusters) que se propone como forma de abordar el problema |
| **Criterio knock-out** | Criterio cuyo incumplimiento total descalifica automáticamente una estrategia, independientemente de su puntuación total |
| **Lógica de intervención** | La narrativa que describe la jerarquía de objetivos del proyecto (Objetivo General → Objetivo Específico → Resultados → Actividades) |
| **Supuesto (Assumption)** | Condición externa necesaria para el éxito del proyecto pero fuera del control directo del equipo implementador |
| **Análisis de sensibilidad** | Verificación de si la estrategia seleccionada mantiene su posición cuando se varían los pesos de los criterios |
| **EML** | Enfoque del Marco Lógico (en español) = LFA (Logical Framework Approach) |
| **PCM** | Project Cycle Management — marco metodológico de la Comisión Europea para gestión del ciclo de proyecto |
| **PRAG** | Practical Guide — guía de procedimientos de EuropeAid para contratos de ayuda externa |
| **Pertinencia** | Grado en que los objetivos de la intervención responden a las necesidades de los beneficiarios y las políticas de los actores clave |
| **Eficacia** | Medida en que se espera lograr los objetivos de la intervención |
| **Sostenibilidad** | Probabilidad de que los beneficios perduren después del cierre del financiamiento externo |
| **Factibilidad** | Grado en que la estrategia puede ser implementada con los recursos, capacidades y condiciones disponibles |

---

## 12. Referencias

### 12.1 Fuentes Primarias (Metodología PCM/EML)

1. **European Commission — EuropeAid** (2004). *Aid Delivery Methods: Project Cycle Management Guidelines*. Brussels: European Commission.
2. **European Commission — EuropeAid** (2002). *PCM Handbook*. Brussels: Evaluation Unit.
3. **Sida** (1996/2004). *The Logical Framework Approach — A Summary of the Theory Behind the LFA Method*. Stockholm: Swedish International Development Cooperation Agency.
4. **NORAD** (1999). *The Logical Framework Approach (LFA) — Handbook for Objectives-Oriented Planning*. 4th Edition. Oslo.
5. **MDF Training & Consultancy** (2005). *MDF Tool: Problem Tree Analysis*. Ede, Netherlands.
6. **FAO/TCI** (2003). *Logical Framework Methodology and Analysis*. Finlayson, P.M.
7. **GTZ/GIZ**. *ZOPP — Objectives-Oriented Project Planning*. Eschborn, Germany.
8. **ECHO** (2005). *Project Cycle Management Manual*. Brussels: DG Humanitarian Aid.

### 12.2 Fuentes Complementarias

9. **Logframer** — logframer.eu: *Choosing the Project's Main Strategy* y *Logical Framework Approach*.
10. **SSWM** — sswm.info: *Logical Framework Approach* y *Problem Tree Analysis*.
11. **INTPA/EC** — Intervention Cycle Methodology Guide (ICM Guide).
12. **Gasper, D.** (2000). *Evaluating the 'Logical Framework Approach' — Towards Learning-Oriented Development Evaluation*. Public Administration and Development, 20(1).
13. **Bakewell, O. & Garbutt, A.** (2005). *The Use and Abuse of the Logical Framework Approach*. SIDA.

---

> **Nota sobre iteratividad**: Este skill produce un output que es un insumo directo para la construcción de la Matriz del Marco Lógico. Sin embargo, al construir el logframe pueden surgir necesidades de ajuste que requieran volver a este paso. Esto es normal y esperado en el EML.

> **Nota sobre Formulador V4**: El schema JSON (Sección 10.1) está diseñado para ser consumido directamente por los agentes del sistema multi-agente de Formulador V4, donde un agente especializado en Marco Lógico puede ejecutar este skill recibiendo los inputs del DataBus y escribiendo los outputs de vuelta al DataBus para que el siguiente agente (Marco Lógico / Logframe) los consuma.
