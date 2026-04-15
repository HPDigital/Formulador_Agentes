---
name: SKILL_EXTRACCION_CONVOCATORIA
version: "1.0"
date: "2026-04-03"
author: "Herwig Borr"
agent: "buscador_convocatorias"
contexto: "Formulador V4 - Pipeline de búsqueda de convocatorias"
description: >
  Skill de extracción profunda que, una vez seleccionada una convocatoria,
  accede a su página web completa, descarga documentos asociados (guidelines,
  templates, anexos), y estructura TODA la información en un formato JSON
  estandarizado para alimentar los agentes downstream de Formulador V4
  (Marco Lógico, Narrativa, Presupuesto, PCM). Se activa en el Paso 6
  del agente buscador, después de la selección del usuario.
---

# SKILL: Extracción Completa de Datos de Convocatoria

## 1. Propósito

Extraer la totalidad de la información disponible de la convocatoria
seleccionada y estructurarla para que los agentes downstream de
Formulador V4 puedan formular la propuesta de proyecto. Esta es la fase
de "deep extraction" que transforma una página web en datos accionables.

La calidad de esta extracción determina directamente la calidad de la
propuesta que Formulador V4 generará. Cada dato faltante o incorrecto
se propaga como error en la formulación.

---

## 2. Inputs Requeridos

| Input | Tipo | Fuente |
|-------|------|--------|
| `convocatoria_seleccionada` | ConvocatoriaEncontrada | Estado (Paso 5) |
| `input_usuario` | InputUsuario | Estado (Paso 1) |
| `clasificacion` | ClasificacionTematica | Estado (Paso 2) |

---

## 3. Proceso de Extracción

### 3.1 Fase A — Acceso a la Página Principal de la Convocatoria

1. Acceder a `convocatoria.url_convocatoria` con HTTP GET
2. Extraer contenido con trafilatura (include_links=True, include_tables=True)
3. Si el contenido es escaso (<500 palabras), intentar con el HTML raw
4. Identificar enlaces a documentos descargables en la página

### 3.2 Fase B — Identificar y Acceder a Sub-páginas

Muchas convocatorias distribuyen la información en múltiples páginas.
Buscar e acceder a:

| Tipo de sub-página | Indicadores en el enlace |
|--------------------|-------------------------|
| Guidelines / Guía para aplicantes | "guidelines", "guide", "guía", "how to apply" |
| Anexos / Templates | "annex", "template", "formulario", "form" |
| FAQ / Preguntas frecuentes | "faq", "questions", "preguntas" |
| Criterios de evaluación | "evaluation", "criteria", "evaluación", "grille" |
| Presupuesto / Budget | "budget", "financial", "presupuesto" |
| Condiciones generales | "conditions", "terms", "condiciones" |

Acceder a máximo 5 sub-páginas para no exceder costos. Priorizar en
este orden: Guidelines > Criterios de evaluación > Templates > FAQ > Otros.

### 3.3 Fase C — Descarga de Documentos

Identificar documentos descargables (PDF, DOCX, XLSX, ZIP) y descargarlos:

**Prioridad de descarga**:
1. Guidelines for Applicants / Guía para aplicantes (SIEMPRE)
2. Application Form / Formulario de aplicación (SIEMPRE)
3. Budget Template / Plantilla presupuestaria (SIEMPRE)
4. Logical Framework Template / Marco Lógico (SI EXISTE)
5. Evaluation Grid / Grilla de evaluación (SI EXISTE)
6. General Conditions / Condiciones generales (OPCIONAL)
7. Otros anexos (OPCIONAL, máximo 3 adicionales)

**Reglas de descarga**:
- Máximo 10 documentos por convocatoria
- Máximo 50MB total por convocatoria
- Guardar en: `data/convocatorias/{id_convocatoria}/documentos/`
- Nombrar como: `{tipo}_{nombre_original}.{ext}`
  Ejemplo: `guidelines_CALL-2026-001-EN.pdf`

### 3.4 Fase D — Extracción con Claude

Enviar el contenido recopilado (página principal + sub-páginas +
texto de PDFs) a Claude para extracción estructurada.

**Prompt de extracción**:
```
Eres un experto en análisis de convocatorias de financiamiento de
cooperación internacional. Se te proporciona el contenido completo
de una convocatoria de {entidad}.

INSTRUCCIONES:
Extrae TODOS los datos disponibles y devuelve un JSON con la
estructura DatosConvocatoriaCompletos. Si un dato no está disponible,
usa null. NO inventes datos que no aparecen en el contenido.

Presta especial atención a:
1. Criterios de elegibilidad detallados (quién puede aplicar)
2. Criterios de evaluación con sus ponderaciones exactas
3. Montos mínimos/máximos y requisitos de cofinanciamiento
4. Documentos requeridos para la aplicación
5. Fechas clave del proceso
6. Restricciones específicas por país/región

CONTENIDO DE LA CONVOCATORIA:
{contenido_pagina_principal}

CONTENIDO DE GUIDELINES:
{contenido_guidelines}

CONTENIDO DE EVALUACIÓN:
{contenido_evaluacion}
```

---

## 4. Campos de Extracción Detallados

### 4.1 Bloque de Identificación

| Campo | Descripción | Dónde buscar | Ejemplo |
|-------|-------------|--------------|---------|
| titulo_completo | Título oficial íntegro | Encabezado de página | "Call for Proposals: Strengthening Civil Society in Latin America" |
| referencia_codigo | Código/referencia de la convocatoria | Encabezado o metadata | "EuropeAid/180-123/C/ACT/Multi" |
| entidad_financiadora | Nombre completo de la entidad | Conocido del escaneo | "European Commission - DG INTPA" |
| programa_instrumento | Programa o instrumento de financiamiento | Sección "background" | "NDICI-Global Europe, Thematic Programme CSO" |
| url_oficial | URL canónica de la convocatoria | Conocida | "https://..." |

### 4.2 Bloque de Contenido

| Campo | Descripción | Dónde buscar |
|-------|-------------|--------------|
| objetivos | Lista de objetivos de la convocatoria | Sección "objectives", "purpose", "objetivos" |
| prioridades | Prioridades o lotes temáticos | Sección "priorities", "lots", "prioridades" |
| resultados_esperados | Resultados que esperan los proyectos financiados | Sección "expected results", "resultados" |

**Reglas de extracción de contenido**:
- Los objetivos deben extraerse como frases completas, no como fragmentos
- Si hay "lotes" o "lots", cada lote es una prioridad separada
- Si hay un marco lógico o teoría de cambio de la convocatoria, extraerlo

### 4.3 Bloque de Elegibilidad

| Campo | Descripción | Criticidad |
|-------|-------------|-----------|
| paises_elegibles | Lista explícita de países | ALTA — Verificar que el país del usuario está incluido |
| tipos_organizacion_elegibles | Quién puede ser lead applicant | ALTA — Verificar tipo del usuario |
| requisitos_consorcio | Reglas de asociación si aplica | MEDIA — Número mínimo de socios, nacionalidad, etc. |
| criterios_exclusion | Quién NO puede aplicar | ALTA — Verificar que el usuario no está excluido |

**Reglas críticas de elegibilidad**:
- Si la convocatoria distingue entre "lead applicant" y "co-applicant",
  extraer ambos criterios por separado
- Si requiere consorcio, especificar: número mínimo de socios,
  nacionalidades requeridas, rol del lead vs co-applicant
- Si hay listas de países por "Anexo" (común en EU), resolver la
  referencia al anexo para obtener la lista real

### 4.4 Bloque Financiero

| Campo | Tipo | Notas |
|-------|------|-------|
| presupuesto_total_programa | float | Monto total disponible del programa/convocatoria |
| monto_minimo_proyecto | float | Monto mínimo por proyecto individual |
| monto_maximo_proyecto | float | Monto máximo por proyecto individual |
| cofinanciamiento_porcentaje | float | % que debe aportar el aplicante (ej: 20.0 = 20%) |
| moneda | str | EUR, USD, GBP, CHF |

**Reglas financieras**:
- Si la convocatoria tiene múltiples lotes con montos diferentes,
  extraer los del lote más relevante para el usuario
- El cofinanciamiento es CRÍTICO: muchas propuestas fallan por no
  prever el cofinanciamiento. Siempre extraer si está disponible.
- Si habla de "up to X% of eligible costs", ese es el % que la
  entidad cubre. El cofinanciamiento = 100% - ese porcentaje.

### 4.5 Bloque Temporal

| Campo | Formato | Notas |
|-------|---------|-------|
| fecha_apertura | YYYY-MM-DD | Cuándo se abrió la convocatoria |
| fecha_cierre | YYYY-MM-DD | DEADLINE — El dato más importante |
| fecha_evaluacion_estimada | YYYY-MM-DD | Cuándo esperan evaluar |
| fecha_notificacion_estimada | YYYY-MM-DD | Cuándo notifican resultados |
| fecha_inicio_proyecto_estimada | YYYY-MM-DD | Cuándo arrancaría el proyecto |
| duracion_min_meses | int | Duración mínima del proyecto |
| duracion_max_meses | int | Duración máxima del proyecto |

**Reglas temporales**:
- Si la fecha de cierre tiene hora, registrar la hora también
  (muchas convocatorias EU cierran a las 17:00 CET exactas)
- Si hay múltiples etapas (concept note → full proposal), extraer
  TODAS las fechas del proceso
- Si la duración se expresa en años, convertir a meses

### 4.6 Bloque de Aplicación

| Campo | Descripción |
|-------|-------------|
| documentos_requeridos | Lista de documentos que debe contener la aplicación |
| criterios_evaluacion | Lista de criterios con ponderación (si disponible) |
| formato_aplicacion | Online, email, correo postal, plataforma específica |
| plataforma_envio | URL o nombre de la plataforma de envío |

**Reglas de aplicación**:
- Los criterios de evaluación son ORO para Formulador V4: permiten
  al agente de narrativa enfatizar exactamente lo que los evaluadores
  buscan
- Si los criterios tienen ponderación numérica (ej: "Relevance: 30 points"),
  SIEMPRE extraer las ponderaciones
- Los documentos requeridos alimentan al agente de checklist de Formulador

**Formato de criterios de evaluación**:
```json
"criterios_evaluacion": [
  {"criterio": "Relevance of the action", "ponderacion": 30},
  {"criterio": "Design and methodology", "ponderacion": 25},
  {"criterio": "Sustainability", "ponderacion": 15},
  {"criterio": "Budget and cost-effectiveness", "ponderacion": 15},
  {"criterio": "Capacity of the applicant", "ponderacion": 15}
]
```

### 4.7 Bloque de Contacto

| Campo | Descripción |
|-------|-------------|
| email_contacto | Email oficial para consultas |
| persona_contacto | Nombre del officer (si disponible) |
| info_sessions | Fechas/URLs de sesiones informativas |

### 4.8 Bloque de Documentos Descargados

```json
"documentos_descargados": [
  {
    "nombre": "Guidelines for Applicants",
    "tipo": "guidelines",
    "path_local": "data/convocatorias/EU-001/documentos/guidelines_CALL-2026-001.pdf",
    "url_origen": "https://...",
    "tamano_bytes": 2456789,
    "paginas": 45
  }
]
```

---

## 5. Mapeo a Agentes Downstream de Formulador V4

Esta tabla define qué datos de la extracción consume cada agente
posterior. Es la interfaz de contrato entre el buscador y el resto
del pipeline.

| Agente Downstream | Campos que consume | Para qué lo usa |
|-------------------|--------------------|-----------------|
| **Agente Marco Lógico** | objetivos, prioridades, resultados_esperados, duracion_max_meses | Alinear el objetivo general, objetivos específicos y resultados del proyecto con lo que pide la convocatoria |
| **Agente Narrativa** | objetivos, prioridades, criterios_evaluacion, resumen_proyecto (de clasificación) | Redactar la propuesta enfatizando lo que los evaluadores ponderan más |
| **Agente Presupuesto** | monto_maximo, monto_minimo, cofinanciamiento_porcentaje, moneda, duracion_max_meses | Dimensionar el presupuesto dentro de los límites y calcular cofinanciamiento |
| **Agente PCM** | criterios_evaluacion, criterios_exclusion, documentos_requeridos | Verificar cumplimiento de todos los requisitos antes del envío |
| **Agente Checklist** | documentos_requeridos, formato_aplicacion, plataforma_envio, fecha_cierre | Generar la lista de tareas y documentos pendientes con timeline |

---

## 6. Validación del Output

### 6.1 Validación Obligatoria

| Campo | Validación | Si falla |
|-------|-----------|----------|
| titulo_completo | No vacío | Error crítico: revisar URL |
| fecha_cierre | > fecha_actual | Error: convocatoria cerrada, alertar al usuario |
| url_oficial | URL accesible | Warning: guardar igualmente |
| objetivos | Al menos 1 | Warning: buscar en guidelines descargados |
| paises_elegibles | Contiene país del usuario | Warning ALTO: verificar manualmente |
| monto_maximo | > 0 si existe | Warning: puede ser ilimitado |
| criterios_evaluacion | Al menos 1 criterio | Warning: buscar en guidelines |

### 6.2 Validación de Coherencia

| Verificación | Regla |
|-------------|-------|
| Fecha cierre > fecha apertura | Las fechas deben ser lógicas |
| monto_minimo < monto_maximo | Los montos deben ser coherentes |
| cofinanciamiento < 100% | No puede ser 100% cofinanciamiento |
| duracion_min < duracion_max | Las duraciones deben ser coherentes |
| País del usuario en paises_elegibles | Confirmación de elegibilidad |

### 6.3 Completitud

Calcular un índice de completitud:
```
campos_totales = 25 (campos principales del schema)
campos_no_null = contar campos con valor ≠ null
completitud = campos_no_null / campos_totales × 100
```

Reportar al usuario:
- **>80%**: "Extracción completa. Datos listos para formulación."
- **60-80%**: "Extracción parcial. Algunos datos deberán completarse
  manualmente. Ver campos faltantes."
- **<60%**: "Extracción limitada. La página tenía poca información
  estructurada. Se recomienda revisar los documentos descargados
  manualmente."

---

## 7. Almacenamiento en Memoria Central

### 7.1 Estructura del Archivo JSON de Salida

```json
{
  "metadata": {
    "tipo": "convocatoria_seleccionada",
    "version_schema": "1.0",
    "timestamp_extraccion": "2026-04-03T14:30:00Z",
    "agente": "buscador_convocatorias",
    "completitud_porcentaje": 85
  },
  "contexto_busqueda": {
    "input_usuario": { "...InputUsuario..." },
    "clasificacion_tematica": { "...ClasificacionTematica..." },
    "score_coincidencia": 0.88
  },
  "convocatoria": {
    "datos_basicos": { "...ConvocatoriaEncontrada..." },
    "datos_completos": { "...DatosConvocatoriaCompletos..." }
  },
  "documentos": [
    {
      "nombre": "...",
      "tipo": "guidelines|template|annex|faq|evaluation|budget|conditions",
      "path_local": "data/convocatorias/{id}/documentos/{filename}",
      "url_origen": "https://...",
      "extraido": true,
      "contenido_texto": "...primeras 5000 palabras si es PDF/DOCX..."
    }
  ]
}
```

### 7.2 Ubicación del Almacenamiento

```
Desarrollo:    ./data/convocatorias/{id_convocatoria}/
Producción:    PostgreSQL tabla `convocatorias_extraidas` + S3/MinIO para documentos
Redis cache:   key = `conv:{id}` con TTL 7 días
```

### 7.3 Naming Convention

```
convocatoria_{sigla_entidad}-{numero}_{YYYY-MM-DD}.json
Ejemplo: convocatoria_EU-001_2026-04-03.json
```

---

## 8. Mensaje Final al Usuario

Después de completar la extracción y el almacenamiento:

```
## ✅ Convocatoria Guardada Exitosamente

📋 **{titulo_completo}**
🏛️ Entidad: {entidad_financiadora} ({programa_instrumento})
📅 Fecha límite: {fecha_cierre}
💰 Monto máximo: {monto_maximo} {moneda} (cofinanciamiento: {cofinanciamiento}%)
📊 Coincidencia: {score}%
📄 Documentos descargados: {N_documentos}
📈 Completitud de datos: {completitud}%

{Si completitud < 80%}
⚠️ Campos que requieren revisión manual:
- {lista de campos null importantes}

Los datos de esta convocatoria están listos para ser procesados por
los agentes de formulación de Formulador V4.

### ¿Siguiente paso?
→ Escribe **"formular"** para iniciar la formulación del proyecto
→ Escribe **"buscar"** para buscar otra convocatoria
→ Escribe **"salir"** para terminar
```
