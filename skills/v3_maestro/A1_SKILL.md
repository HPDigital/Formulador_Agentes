---
name: a1-formulario-desde-tesis
description: >
  Genera automáticamente un Formulario de Solicitud A1 para convocatorias de la
  Unión Europea (EU-LAC Social Accelerator, IVCDCI, Horizon Europe, Erasmus+,
  CERV y similares) a partir de un documento adjunto tipo tesis, propuesta base
  o informe de proyecto. El skill aplica metodología RAG estructurada: lee el
  formulario A1 como esquema de requisitos, lee la tesis como base documental,
  y completa cada sección del A1 con contenido técnico extraído, sintetizado y
  reescrito desde la tesis en tono de postulación institucional. El resultado es
  un borrador .docx profesional con todas las secciones narrativas completadas,
  todas las tablas (plan de acción, marco lógico, presupuesto) generadas como
  tablas reales, los campos jurídico-administrativos marcados como PENDIENTE,
  un sistema de colores que diferencia contenido completado de pendiente, y un
  apéndice de análisis con mejoras técnicas recomendadas.

  USAR ESTE SKILL siempre que el usuario mencione: "completar un formulario A1",
  "llenar una solicitud de convocatoria UE desde mi tesis", "generar un formulario
  de fondos concursables", "rellenar la solicitud EU-LAC", "convertir mi tesis en
  una propuesta UE", "postular a fondos europeos con mi proyecto de tesis",
  "rellenar formulario de solicitud desde documento base", o cualquier combinación
  de formulario/solicitud + tesis/propuesta + UE/convocatoria/fondos.
---

# A1 — Formulario de Solicitud desde Tesis (RAG estructurado)

## 1. Propósito del skill

Este skill toma dos documentos:

- **Documento-esquema** (`schema`): el Formulario A1 de la convocatoria — define
  QUÉ hay que responder, en qué orden, con qué límites de extensión y formato.
- **Documento-base** (`knowledge`): una tesis, propuesta técnica o documento maestro
  del proyecto — define CON QUÉ evidencia se puede responder.

Produce un `.docx` con la estructura exacta del A1, relleno con contenido extraído
y reescrito desde la tesis, con todos los campos pendientes claramente marcados.

**Principio rector:** el formulario manda. La tesis aporta evidencia. Claude sintetiza.

---

## 2. Condiciones de activación

Activar este skill cuando concurran al menos dos de estas señales:

| Señal en el mensaje del usuario | Ejemplo |
|---|---|
| Mención de formulario/solicitud/postulación | "completar la solicitud", "llenar el formulario" |
| Mención de convocatoria UE / fondos concursables | "EU-LAC", "fondos europeos", "convocatoria N.° X" |
| Documento adjunto tipo tesis / propuesta | PDF o MD de una tesis, propuesta, informe |
| Referencia explícita a "A1" o "Formulario de solicitud" | "el A1", "formulario A.1" |

Si solo hay uno de estos indicadores, preguntar al usuario si desea generar el formulario.

---

## 3. Flujo completo del proceso (8 fases)

### FASE 0 — Ingesta y verificación de archivos

**Objetivo:** identificar y clasificar los documentos disponibles.

**Pasos:**

1. Verificar que existen al menos dos documentos adjuntos o rutas de archivo:
   - uno que contenga la estructura del formulario (A1 / guía de convocatoria);
   - uno que contenga contenido del proyecto (tesis, propuesta base, informe).
2. Si solo hay un documento:
   - si es el formulario A1 → pedir la tesis al usuario;
   - si es la tesis → pedir el formulario A1 al usuario, o usar la estructura
     canónica del A1 EU-LAC Social Accelerator documentada en la **Sección 9**.
3. Clasificar:
   ```
   schema_source  = A1 / guía de convocatoria
   knowledge_source = tesis / propuesta base
   ```
4. Verificar legibilidad de ambos documentos antes de continuar.

**Salida de fase:** clasificación confirmada, archivos legibles.

---

### FASE 1 — Lectura estructural del formulario A1

**Objetivo:** extraer el esqueleto completo del formulario: jerarquía, instrucciones
y tipo de salida esperada por sección.

**Qué leer y cómo:**

1. Leer el índice del A1 completo para identificar la numeración jerárquica.
2. Para cada sección detectada, extraer:
   - `section_id`: número de sección (ej. `1.5`, `2.1.3`)
   - `section_title`: nombre exacto
   - `instructions_text`: bloque de texto explicativo de la rúbrica
   - `page_limit_hint`: límite de extensión si se menciona (ej. "máximo 1 página")
   - `output_type`: clasificar según tabla siguiente

**Clasificación de tipos de sección:**

| Tipo | Descripción | Estrategia |
|---|---|---|
| `narrative` | Texto libre redactado: resumen, pertinencia, metodología, sostenibilidad | RAG + redacción técnica |
| `tabular` | Tabla obligatoria: plan de acción, marco lógico, presupuesto | RAG + reconstrucción tabular |
| `info_table` | Tabla de campos cortos: información general | RAG + extracción de variables |
| `declarative` | Declaración jurídica, mandato, lista de verificación | NO autocompletar — plantilla con PENDIENTE |
| `instruction` | Texto solo instructivo (no requiere respuesta) | Nota técnica de referencia |

**Secciones canónicas del A1 EU-LAC Social Accelerator (si no se provee el formulario):**

```
1.   DOCUMENTO DE SÍNTESIS
1.1  Instrucciones                          [instruction]
1.2  Información General                    [info_table]
1.3  Condiciones esenciales                 [narrative / ½ pág]
1.4  Resumen de la acción                   [narrative / ½ pág]
1.5  Pertinencia de la acción               [narrative / 1 pág — 5 sub-puntos]
1.6  Diseño de la acción                    [narrative / ½ pág — 5 sub-puntos]
1.7  Indicadores previstos                  [narrative / ½ pág]

2.   DOCUMENTO COMPLETO
2.1  Información general                    [info_table]
2.2  La acción
2.1.1 Descripción de la acción             [narrative / 5 págs — 5 sub-puntos]
2.1.2 Metodología y organización           [narrative / 3 págs — 6 sub-puntos]
2.1.3 Duración y plan de acción            [tabular / 4 págs]
2.1.4 Marco Lógico                         [tabular — Anexo A2]
2.1.5 Sostenibilidad de la acción          [narrative / ½ pág — 7 sub-puntos]
2.1.6 Presupuesto                          [tabular — Anexo A3]
2.3  Solicitante
2.2.1 Experiencia                          [tabular — plantilla PENDIENTE]
2.2.2 Declaración del solicitante          [declarative — NO autocompletar]
2.2.3 Mandato co-solicitantes              [declarative — NO autocompletar]
2.4  Lista de verificación                 [declarative — plantilla revisable]
```

---

### FASE 2 — Lectura estructural de la tesis

**Objetivo:** mapear dónde está la evidencia útil para cada sección del A1.

**Qué buscar en la tesis:**

| Zona temática de la tesis | Secciones del A1 que alimenta |
|---|---|
| Resumen ejecutivo | 1.2, 1.4, 2.1, 2.1.1 |
| Objetivos (general + específicos) | 1.2, 1.5, 2.1.1 i-ii |
| Justificación / problema | 1.3, 1.5 i-ii |
| Marco teórico / enfoque metodológico | 1.6, 2.1.2 |
| Diagnóstico / contexto territorial | 1.5 ii, 2.1.1 i |
| Población objetivo / grupos | 1.2, 2.1.1 ii |
| Plan de acciones / actividades | 2.1.1 v, 2.1.3 |
| Marco lógico / resultados | 2.1.4, 1.7 |
| Presupuesto / planificación operativa | 2.1.6 |
| Sostenibilidad | 2.1.5 |
| MEAL / seguimiento y evaluación | 1.7, 2.1.2 iii, 2.1.5 |
| Género / grupos vulnerables | 1.5 iii, 1.3 ii |
| Replicabilidad / escalamiento | 1.5 iv, 2.1.5 ii-vii |
| Datos del solicitante / institución | 2.2.1 (solo si existen) |

**Política de registro de evidencia:**

Para cada bloque relevante identificado, registrar mentalmente:
```
capítulo/sección de la tesis → tema semántico → fuerza de evidencia (alta/parcial/ausente)
```

---

### FASE 3 — Generación de prompts RAG por sección

**Objetivo:** convertir cada instrucción del A1 en una tarea de recuperación
específica sobre la tesis.

**Fórmula general por sección:**

```
SECCIÓN: {section_id} — {section_title}
INSTRUCCIÓN DEL A1: {instructions_text}
TAREA:
1. Localizar en la tesis toda la información relevante para esta sección.
2. Priorizar: definiciones, cifras, objetivos, metodología, indicadores, riesgos.
3. Redactar respuesta en español, tono técnico-institucional de postulación a la UE.
4. Respetar límite de extensión: {page_limit_hint}.
5. Si faltan datos → marcar [PENDIENTE] o [NO EVIDENCIADO EN TESIS].
6. Si la sección exige tabla → devolver tabla, no prosa.
7. No inventar: datos legales, firmas, declaraciones, cargos institucionales.
```

**Señales de búsqueda recomendadas por tipo de sección:**

| Sección A1 | Señales temáticas para buscar en tesis |
|---|---|
| 1.3 Condiciones esenciales | alineación UE, innovación social, desigualdades, pobreza, cohesión |
| 1.4 Resumen | objetivo general, actividades principales, resultados, territorio, duración |
| 1.5 Pertinencia | justificación, problema, contexto, género, grupos vulnerables, escalabilidad |
| 1.6 Diseño | lógica de intervención, supuestos, riesgos, cadena de resultados |
| 1.7 Indicadores | indicadores SMART, metas cuantitativas, MEAL |
| 2.1.1 Descripción | resumen ejecutivo, población meta, diagnóstico, actividades, coherencia |
| 2.1.2 Metodología | métodos, medios, coordinación, seguimiento, roles, visibilidad |
| 2.1.3 Plan de acción | actividades, secuencia, duración, responsables, hitos |
| 2.1.4 Marco Lógico | objetivos, resultados, indicadores, verificación, supuestos |
| 2.1.5 Sostenibilidad | sostenibilidad financiera/institucional/política/ambiental, réplica |
| 2.1.6 Presupuesto | cifras, categorías de gasto, cofinanciación, duración |

---

### FASE 4 — Ejecución del RAG por sección (ciclo retrieve-assess-generate-ground)

**Objetivo:** producir el contenido final de cada sección.

**Ciclo por sección:**

```
RETRIEVE  → localizar fragmentos relevantes en la tesis
ASSESS    → evaluar si responden a la rúbrica del A1
GENERATE  → redactar respuesta nueva, comprimida, en lenguaje de postulación
GROUND    → anclar la respuesta en la evidencia; no inventar
```

**Cobertura esperada por sección (clasificación interna):**

| Cobertura | Criterio | Acción |
|---|---|---|
| Alta | La tesis da material suficiente y directo | Redactar con confianza |
| Parcial | Hay evidencia pero incompleta o dispersa | Redactar borrador + marcar huecos |
| Ausente | La tesis no cubre este punto | Dejar [PENDIENTE] visible |

**Reglas de redacción:**

1. Usar hechos primero, interpretación después.
2. Preservar números cuando la tesis los da (cifras, metas, duraciones, montos).
3. Eliminar repeticiones académicas; convertir al registro de postulación.
4. Reordenar según la lógica de la rúbrica, no según el orden de la tesis.
5. No copiar párrafos literales de la tesis.
6. No inventar: experiencia institucional, datos registrales, firmantes, declaraciones.
7. Señalar contradicciones internas si las hay.

**Criterio de calidad de la respuesta por sección:**

Una sección es aceptable si:
- responde a la pregunta implícita del A1;
- se entiende sin leer la tesis;
- usa terminología de cooperación internacional;
- es coherente con las demás secciones.

---

### FASE 5 — Tratamiento especial de tablas

**Objetivo:** resolver correctamente las secciones que exigen output tabular.

**Tablas obligatorias del A1:**

#### 5.1 Tabla de Información General (secciones 1.2 y 2.1)
Columnas: Campo | Contenido
Extraer de la tesis: título, convocatoria, ubicación, objetivos, grupo objetivo,
beneficiarios finales, actividades principales, duración, importe solicitado,
% UE, nombre/datos del solicitante.

#### 5.2 Tabla Plan de Acción (sección 2.1.3)
Columnas: Actividad | Mes 1 | Mes 2 | … | Mes N | Organismo ejecutor
- Extraer de la tesis: actividades, resultados esperados, duración, responsables.
- Si la tesis no da cronograma exacto → construir secuencia lógica mínima
  y marcar "(secuencia inferida — verificar con solicitante)".
- Usar marcas visuales para los meses activos (●, X, ■ o celda sombreada).
- Agrupar por resultado o bloque de actividades cuando sea útil.

#### 5.3 Marco Lógico (sección 2.1.4)
Columnas: Nivel/Lógica de intervención | Indicadores | Fuentes de verificación | Supuestos
Niveles: Objetivo General (Impacto) | Objetivo Específico (Resultado) |
         Resultado 1 | Resultado 2 | Resultado 3 (tantos como haya)
- Extraer de la tesis: capítulos de objetivos, resultados, MEAL, seguimiento.
- Si el marco lógico ya existe en la tesis → trasladarlo con adaptación.
- Si no existe → construirlo desde objetivos + resultados + indicadores dispersos.

#### 5.4 Tabla Presupuesto (sección 2.1.6)
Columnas: Categoría | Subvención UE | Cofinanciación | Aporte solicitante | Total
Categorías estándar:
  1. Recursos humanos
  2. Capacitaciones y formación
  3. Equipamiento y materiales
  4. Infraestructura / comercialización
  5. Seguimiento y evaluación (MEAL)
  6. Visibilidad y comunicación
  7. Gastos administrativos (verificar tope en Guía, habitualmente ≤7%)
- Si la tesis da cifra total pero no desglose → distribuir proporcionalmente
  y marcar "(distribución estimada — verificar con solicitante)".
- Verificar equilibrio: Subvención UE + Cofinanciación + Aporte = Total.

#### 5.5 Tabla de Experiencia del Solicitante (sección 2.2.1)
Columnas: Título del proyecto | Sector | Localización | Costo (EUR) |
          Función | Donantes | Importe contribución | Fechas
- Si la tesis no contiene historial institucional → dejar plantilla con [PENDIENTE].
- No inventar proyectos.

---

### FASE 6 — Detección de vacíos y contradicciones

**Objetivo:** asegurar que el documento final no oculte huecos ni incoherencias.

**Tipos de vacíos y cómo marcarlos:**

| Tipo | Ejemplo | Marcado |
|---|---|---|
| Administrativo-legal | Firma, NIT, dirección, forma legal | `⚠ PENDIENTE — dato institucional requerido` |
| Dato operativo faltante | Responsable exacto, fecha, co-solicitante | `[PENDIENTE — completar con datos reales]` |
| Inferencia débil | Cronograma estimado, presupuesto distribuido | `(valor inferido — verificar)` |
| No inferible | Declaración jurada, mandato | Plantilla vacía con instrucciones |

**Contradicciones a detectar activamente:**

- Cifras de presupuesto inconsistentes entre secciones.
- Metas numéricas que varían entre resumen y marco lógico.
- Duración del proyecto inconsistente entre secciones.
- Grupo objetivo con tamaño diferente en distintas partes de la tesis.
- % de mujeres o grupos específicos que varía.

Si se detectan: listar en el Apéndice de Análisis al final del documento.

> **Implementación:** La detección de contradicciones está implementada
> programáticamente en `services/coherence_validator.py`. Las funciones
> `validar_coherencia(datos)` y `generar_texto_apendice(resultado)` se
> ejecutan automáticamente durante la generación de documentos en F11.2 y F11.3.
> Detectan: presupuesto total vs subvencionable, suma por resultados vs costos
> directos, Gantt vs duración, y exceso de límites EU.

---

### FASE 7 — Ensamblaje del documento

**Objetivo:** reconstruir el A1 con contenido generado, respetando exactamente
la jerarquía del formulario original.

**Orden de ensamblaje:**

```
Para cada sección del A1 (en orden):
  1. Insertar encabezado con el número y título exacto de la sección.
  2. Si output_type == 'narrative'  → insertar texto redactado.
  3. Si output_type == 'tabular'    → insertar tabla real (no prosa).
  4. Si output_type == 'info_table' → insertar tabla de dos columnas campo/valor.
  5. Si output_type == 'declarative'→ insertar plantilla con campos PENDIENTE.
  6. Si output_type == 'instruction'→ insertar nota técnica de referencia.
  7. Añadir nota técnica de mejora (caja naranja) si aplica.
```

**Regla de ensamblaje:** el output NO debe leer como "según la tesis, el proyecto
hace X". Debe leer como si fuera directamente la propuesta institucional.

---

### FASE 8 — Exportación a Word (.docx)

**Objetivo:** generar el archivo final usando la librería `docx` (JavaScript/Node.js).

**Leer el skill docx antes de codificar:**
```bash
view /mnt/skills/public/docx/SKILL.md
```

**Configuración base del documento:**

```javascript
const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 20 } } },
    paragraphStyles: [
      { id: "Heading1", run: { size: 28, bold: true, color: "1F3864" },
        paragraph: { spacing: { before: 360, after: 120 }, outlineLevel: 0 } },
      { id: "Heading2", run: { size: 24, bold: true, color: "2E5FAD" },
        paragraph: { spacing: { before: 280, after: 80 },  outlineLevel: 1 } },
      { id: "Heading3", run: { size: 22, bold: true, color: "2E5FAD" },
        paragraph: { spacing: { before: 200, after: 60 },  outlineLevel: 2 } },
    ]
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },        // A4
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } // 1 pulgada
      }
    },
    children: [ /* contenido */ ]
  }]
});
```

**Sistema de colores del documento:**

| Elemento | Color fondo | Borde | Uso |
|---|---|---|---|
| Encabezados de tabla | `1F3864` (azul oscuro) | — | Cabeceras de todas las tablas |
| Nota técnica / mejora | `FEF9E7` (amarillo claro) | naranja `E67E22` | Cajas de recomendaciones |
| Campo PENDIENTE | `FDECEA` (rojo claro) | rojo `C0392B` | Datos que requiere el solicitante |
| Tabla info (celdas etiqueta) | `EBF0F7` (azul muy claro) | gris | Columna izquierda en tablas info |
| Filas alternas tabla | `F2F6FC` / `FFFFFF` | — | Legibilidad en tablas largas |
| Sección completada | `FFFFFF` + texto negro | — | Contenido técnico generado |

**Componentes obligatorios del .docx:**

1. **Portada** con título de la convocatoria, estado del documento (borrador técnico)
   y explicación del sistema de colores.
2. **Sección 1 — Documento de Síntesis** completa (1.1 → 1.7).
3. **Sección 2 — Documento Completo** completo (2.1 → 2.4) con todas las tablas.
4. **Apéndice de Análisis Técnico** con:
   - lista de secciones completadas;
   - lista de secciones pendientes;
   - lista de mejoras técnicas recomendadas;
   - lista de contradicciones detectadas (si las hay).

**Validación después de generar:**
```bash
python /mnt/skills/public/docx/scripts/office/validate.py output.docx
```

**Copiar a outputs:**
```bash
cp output.docx /mnt/user-data/outputs/A1_Borrador_[nombre_proyecto].docx
```

---

## 4. Reglas de decisión críticas

### Regla 1 — El formulario manda
La estructura del A1 tiene prioridad absoluta sobre la estructura de la tesis.
Aunque la tesis sea más rica, el texto debe reordenarse según la lógica del formulario.

### Regla 2 — La tesis aporta evidencia, no formato
El output debe parecer un borrador de formulario, no un resumen de tesis.
Nunca escribir "según la tesis..." en el cuerpo del formulario.

### Regla 3 — Nunca inventar institucionalidad
No completar automáticamente:
- firmas o rúbricas;
- declaraciones jurídicas;
- datos registrales (NIT, dirección, forma legal);
- mandatos de co-solicitantes;
- elegibilidad documental externa;
- historial de proyectos no evidenciado en la tesis.

### Regla 4 — Las tablas se reconstruyen, no se narran
Si el formulario exige tabla → el output debe ser tabla real, no lista ni prosa.

### Regla 5 — Los huecos son visibles
Todo hueco debe quedar marcado con `⚠ PENDIENTE` para revisión humana.
Un formulario aparentemente completo con datos inventados es peor que uno
con huecos marcados honestamente.

### Regla 6 — Las contradicciones se reportan
No esconder inconsistencias internas del documento base.
Listarlas siempre en el Apéndice de Análisis.

### Regla 7 — Escala de inferencia permitida
```
Alta confianza  → datos explícitos en tesis       → usar directamente
Media confianza → reorganización, compresión       → usar con mención "(inferido)"
Baja confianza  → cifras estimadas, cronograma     → marcar claramente como estimación
Sin evidencia   → datos no presentes en la tesis   → [PENDIENTE]
```

---

## 5. Manejo de casos especiales

### Caso A — La tesis es muy completa (estructura cercana a propuesta de proyecto)
La tesis ya tiene resumen ejecutivo, objetivos, marco lógico, presupuesto y MEAL.
→ Alta cobertura esperada. Foco en transformación de lenguaje académico → postulación.
→ Atención especial a que los indicadores sean exactamente los mismos en todas las secciones.

### Caso B — La tesis es solo académica (sin sección de proyecto)
La tesis aborda un problema pero no tiene plan de acciones ni presupuesto.
→ Cobertura parcial esperada. Construir lógica de intervención desde la
   justificación, objetivos y conclusiones.
→ Marcar explícitamente todo lo que es inferido vs. lo que está en el texto.
→ El plan de acción y presupuesto serán principalmente plantillas con estimaciones.

### Caso C — La tesis tiene contradicciones internas de cifras
La tesis mezcla versiones del proyecto con cifras distintas.
→ Usar siempre el dato más reciente o el más conservador.
→ Listar todas las inconsistencias en el Apéndice de Análisis.
→ No promediar ni fusionar cifras inconsistentes sin marcarlas.

### Caso D — El usuario provee también la Guía de Convocatoria
Si el usuario adjunta la Guía además del A1:
→ Leer la Guía para extraer: tope máximo de subvención, % mínimo de cofinanciación,
   sectores prioritarios, indicadores obligatorios, documentos requeridos.
→ Integrar esa información en el documento como notas técnicas.

### Caso E — El usuario no tiene el formulario A1 (solo tiene la tesis)
→ Usar la estructura canónica documentada en la Sección 3 de este skill.
→ Indicar al usuario que el documento generado usa la estructura EU-LAC Social
   Accelerator y puede requerir ajustes si la convocatoria específica difiere.

### Caso F — El proyecto no es para América Latina y el Caribe
Este skill fue construido para EU-LAC Social Accelerator pero el patrón es
generalizable a otras convocatorias UE (IVCDCI, Horizon, Erasmus+, CERV).
→ Adaptar la terminología contextual (región, población objetivo, alineación
   estratégica) pero mantener la misma lógica de 8 fases.

---

## 6. Verificaciones de coherencia interna

Antes de exportar, verificar que las siguientes secciones son mutuamente consistentes:

| Par de secciones | Variable a verificar |
|---|---|
| 1.2 ↔ 2.1 | Título, ubicación, duración, importe, grupo objetivo |
| 1.4 ↔ 2.1.1 | Resumen vs. descripción completa: objetivos, actividades, resultados |
| 1.5 ↔ 2.1.1 i | Pertinencia y alineación: mismo argumento, mayor detalle |
| 1.6 ↔ 2.1.2 | Lógica de intervención vs. metodología: coherencia causal |
| 1.7 ↔ 2.1.4 | Indicadores en síntesis vs. marco lógico: exactamente los mismos |
| 2.1.1 v ↔ 2.1.3 | Actividades descritas vs. actividades en cronograma: 1:1 |
| 2.1.3 ↔ 2.1.6 | Actividades presupuestadas: coherencia entre cronograma y categorías |
| 2.1.5 ↔ 2.1.6 | Sostenibilidad financiera: mecanismos citados vs. líneas presupuestarias |

---

## 7. Estructura del Apéndice de Análisis Técnico

El apéndice siempre debe contener las siguientes secciones:

### A — Secciones completadas técnicamente
Lista de secciones con cobertura alta o parcial que fueron redactadas con
contenido sustantivo.

### B — Secciones pendientes (requieren datos reales del solicitante)
Lista con tipo de dato requerido para cada campo pendiente.

### C — Mejoras técnicas recomendadas
Al menos 6 recomendaciones específicas del tipo:
- Cuantificación de indicadores (línea de base, meta, responsable, periodicidad).
- Coherencia presupuestaria con la Guía de Convocatoria.
- Documentación de respaldo para sinergias declaradas.
- Verificación del % de gastos administrativos.
- Alineación de indicadores entre síntesis y marco lógico.
- Recomendaciones sobre sostenibilidad financiera.
- Visibilidad UE: desglose del presupuesto de comunicación.

### D — Contradicciones detectadas
Lista de todas las inconsistencias numéricas, de metas o temporales detectadas
durante el proceso RAG. Si no hay ninguna, indicar explícitamente:
"No se detectaron contradicciones internas en la evidencia disponible."

### E — Próximos pasos para el envío final
Lista numerada de acciones concretas que el solicitante debe completar antes
de enviar el formulario.

---

## 8. Producto final esperado

El skill debe producir siempre dos elementos:

### Producto principal
Archivo `.docx` en `/mnt/user-data/outputs/` con nombre:
```
A1_Borrador_[nombre_corto_del_proyecto]_[fecha].docx
```
El documento debe:
- conservar exactamente la jerarquía de secciones del A1;
- tener todas las tablas como tablas reales (no imágenes ni prosa);
- usar el sistema de colores documentado en la Sección 3 (Fase 8);
- incluir la portada con estado del borrador;
- incluir el Apéndice de Análisis Técnico.

### Producto auxiliar opcional (si el usuario lo solicita)
Archivo `.md` con el log metodológico que documenta:
- sección a sección: evidencia usada, fragmentos de la tesis consultados,
  decisiones de inferencia tomadas, contradicciones detectadas.
- útil para auditoría, trazabilidad o reutilización del proceso.

---

## 9. Limitaciones conocidas del skill

1. Si la tesis está muy desalineada con el formulario (ej. es puramente teórica
   sin datos de proyecto), la calidad del borrador baja significativamente.
2. Las secciones jurídicas NUNCA pueden autocompletarse. Son responsabilidad
   exclusiva de la organización solicitante.
3. El skill produce un borrador técnico sólido, pero NO sustituye la revisión
   institucional final, la validación legal ni la firma del representante.
4. Los presupuestos estimados son orientativos. Deben validarse con la Guía de
   Convocatoria y con el sistema de gestión financiera de la organización.
5. El porcentaje de cobertura del output depende directamente de la calidad y
   completitud de la tesis provista.

---

## 10. Resumen ejecutivo del método (referencia rápida)

```
1. Clasificar documentos: A1 = esquema / tesis = evidencia
2. Extraer jerarquía completa del A1 (títulos, instrucciones, tipo de output)
3. Mapear zonas temáticas de la tesis según tabla de la Fase 2
4. Convertir cada instrucción del A1 en tarea RAG independiente
5. Para cada sección: Retrieve → Assess → Generate → Ground
6. Reconstruir tablas con estructura real (no narrarlas)
7. Marcar huecos con ⚠ PENDIENTE; detectar y reportar contradicciones
8. Ensamblar respetando exactamente el orden del A1
9. Exportar a .docx con docx-js; validar; copiar a /outputs/
10. Añadir Apéndice de Análisis Técnico con mejoras y próximos pasos
```

---

*Skill: a1-formulario-desde-tesis | Versión 1.0 | Metodología RAG-A1 estructurado*
*Compatible con: EU-LAC Social Accelerator, IVCDCI, Horizon Europe, Erasmus+, CERV*
