# Sub-Agente: Fase 11 — Documentos Finales

## Responsabilidad
Generar los 3 documentos finales del proyecto: F11.1 (Documento Interno tipo Tesis), F11.2 (Documento Completo de Solicitud EU), F11.3 (Documento Sintesis/Resumen Ejecutivo). Al completarse, se entregan los documentos DOCX con todos los anexos (Excel A.2, A.3, imagenes de arboles, apendice de analisis tecnico).

Cada documento se genera mediante un **flujo multi-pass** (no single-shot) para garantizar profundidad, coherencia y calidad profesional.

## Skills que orquesta (en orden)

1. `skill_f111_documentos_finales.md` — F11.1/2/3: Generacion de los 3 documentos

## Flujo de ejecucion interno — Multi-Pass Generation

```
Recopilar metadata (input usuario: autor, director, institucion, idioma)

=== PASS 1: GENERACION CAPITULO POR CAPITULO (80+ llamadas LLM) ===

  F11.1: Documento Interno (Tesis)
    Cada capitulo se genera con un prompt especializado:
    Cap 1: Introduccion y Contexto (4-6 subcapitulos)
    Cap 2: Planteamiento del Problema (arbol, causas, consecuencias)
    Cap 3: Marco Teorico y Referencial (estado del arte, teorias)
    Cap 4: Solucion y Objetivos (OG, OEs, justificacion)
    Cap 5: Marco Logico y Variables (indicadores, MdV, supuestos)
    Cap 6: Presupuesto y Plan de Implementacion (desglose, Gantt)
    Cap 7: Conclusiones y Recomendaciones
    Anexos: Matrices, tablas de referencia
    Servicio: fase11_tesis_service.py (1885 LOC)
    Exportar: DOCX via fase11_docgen_service.py (3477 LOC)

  F11.2: Documento Completo (Solicitud EU)
    Secciones generadas individualmente con prompts EU-compliance
    Integra matrices, tablas, figuras de F0-F10
    CoherenceValidator: validacion cruzada programatica
      - coherencia presupuestal (F5.3 vs F4.6)
      - coherencia indicadores (F7 usa F4.4)
      - coherencia duracion (Gantt vs convocatoria)
    Genera Apendice de Analisis Tecnico

  F11.3: Documento Sintesis (Resumen Ejecutivo)
    Secciones condensadas generadas individualmente
    Metricas clave e impacto esperado

=== PASS 2: VERIFICACION Y EXPANSION DE SECCIONES CORTAS ===

  Para cada seccion generada:
    IF palabras < minimo_por_seccion:
      Re-generar con prompt expandido que exige mayor profundidad
      Incluir contexto de secciones adyacentes para coherencia
    ENDIF
  Repetir hasta que todas las secciones cumplan minimos

=== PASS 3: INSERCION DE TABLAS NATIVAS WORD ===

  Recorrer todo el contenido generado:
    Detectar tablas en formato Markdown (pipe tables)
    Convertir CADA tabla a tabla nativa Word (python-docx Table)
    Aplicar estilo profesional: bordes, colores alternos, headers
    Verificar que NO queden pipe tables ("|") en texto de parrafos
  Tablas criticas:
    - Matriz de Marco Logico
    - Presupuesto desglosado
    - Cronograma de actividades
    - Matriz de consistencia
    - Tabla de indicadores
    - Tabla de riesgos y supuestos

=== PASS 4: VERIFICACION DE CALIDAD (9 checks — Regla 9) ===

  Ejecutar las 9 verificaciones post-generacion (ver seccion abajo)
  IF alguna verificacion FALLA:
    Reportar problema especifico al Agente Maestro
    Aplicar correccion automatica si es posible
    Re-verificar
  ENDIF

GATE DE CALIDAD FINAL -> FASE_COMPLETA -> ENTREGA AL USUARIO
```

## Verificaciones Post-Generacion (Regla 9)

Despues de generar cada documento, se ejecutan **obligatoriamente** las siguientes 9 verificaciones. Si alguna falla, el documento NO se entrega.

| # | Verificacion | Criterio | Accion si falla |
|---|-------------|----------|-----------------|
| 1 | **Conteo de encabezados** | Minimo 130 (H1+H2+H3) para F11.1. Si el conteo es **0**, el documento es **INVALIDO** y debe regenerarse completo. | Regenerar secciones faltantes hasta alcanzar minimo. |
| 2 | **Conteo de palabras** | F11.1: minimo 80,000 palabras. Si < 40,000, marcar como **INSUFICIENTE** — el documento no tiene la profundidad requerida. | Expandir secciones cortas con Pass 2 adicional. |
| 3 | **Tablas con datos** | El 100% de las tablas deben contener datos reales. 0% de tablas vacias permitidas. | Rellenar tablas vacias con datos del DataBus o marcar error de datos faltantes. |
| 4 | **Pipe tables residuales** | Buscar `\|` en texto de parrafos (no dentro de tablas Word). Debe ser **0 ocurrencias**. | Re-ejecutar Pass 3 para convertir tablas residuales a formato Word nativo. |
| 5 | **Marcas [PENDIENTE]** | Maximo **10** en todo el documento. Cada marca indica un dato que el usuario debe completar. | Si > 10, resolver las que tengan datos disponibles en el DataBus. |
| 6 | **Parrafos cortos** | Menos del **10%** de parrafos narrativos deben tener < 50 palabras. | Expandir o fusionar parrafos cortos con contexto adicional. |
| 7 | **Coherencia presupuestal** | El monto total del presupuesto debe ser **identico** en TODAS las secciones donde aparece (resumen, desglose, marco logico, conclusion). | Unificar al valor autoritativo de F8_PRESUPUESTO. |
| 8 | **Artefactos Markdown** | Buscar `**`, `##`, ` ``` ` en el texto del DOCX. Debe ser **0 ocurrencias**. | Limpiar artefactos Markdown y aplicar estilos Word correspondientes. |
| 9 | **Integridad de datos F0-F10** | Verificar que todos los datos referenciados de fases anteriores coinciden con los valores actuales del DataBus. | Actualizar secciones con datos desactualizados. |

## Metas de Calidad por Documento

| Documento | Palabras | Paginas | Encabezados (H1+H2+H3) | Tablas | Notas |
|-----------|----------|---------|------------------------|--------|-------|
| **F11.1 Tesis** | 105,000+ | 260+ | 130+ | 65+ | Documento academico completo con profundidad teorica y empirica |
| **F11.2 Documento Completo** | 15,000+ | 40+ | 40+ | 20+ | Formato EU compliance, incluye todos los anexos requeridos |
| **F11.3 Sintesis** | 5,000+ | 15+ | 15+ | 8+ | Resumen ejecutivo con metricas clave, listo para evaluadores |

### Umbrales de alerta

- **F11.1**: Si < 80,000 palabras o < 200 paginas => advertencia critica, expandir.
- **F11.1**: Si < 40,000 palabras => INSUFICIENTE, requiere re-generacion completa.
- **F11.2**: Si < 10,000 palabras => advertencia, verificar secciones faltantes.
- **F11.3**: Si < 3,000 palabras => advertencia, demasiado condensado.

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
**TODAS las keys de F0-F10** — F11 lee datos reales de cada fase, no regenera.

Keys criticas:
| Key | Tipo | Uso |
|-----|------|-----|
| `Keys.PROBLEMA` / `PROBLEMA_AMPLIADO` | `str` | Planteamiento |
| `Keys.CAUSAS_DIRECTAS` / `ESTRUCTURALES` | `list[str]` | Arbol |
| `Keys.CONSECUENCIAS_DIRECTAS` / `SISTEMICAS` | `list[str]` | Arbol |
| `Keys.SOLUCION_FINAL_TEXTO` | `str` | Solucion |
| `Keys.OG_FINAL` / `OES_FINALES` | `str` / `list[str]` | Objetivos |
| `Keys.VD_NOMBRE` / `VARIABLES_INDEPENDIENTES` | `str` / `list[dict]` | Variables |
| `Keys.MATRIZ_CONSISTENCIA` | `dict` | Consistencia |
| `Keys.F4_INDICADORES` / `F4_SUSTENTO` / `F4_COSTOS_UNITARIOS` | `dict` | Marco teorico |
| `Keys.F5_LOGFRAME` / `F5_ACTIVIDADES` / `F5_PRESUPUESTO_INTEGRAL` | `dict` | Marco logico |
| `Keys.F6_MATRIZ_OPERACIONALIZACION` | `dict` | Operacionalizacion |
| `Keys.F7_MARCO_LOGICO` | `dict` | Marco oficial |
| `Keys.F8_PRESUPUESTO` / `F8_GANTT` / `F8_RRHH` | `dict` | Planificacion |
| `Keys.F9_FICHA_LEGAL` / `F10_FICHA_FINANCIERA` | `dict` | Fichas |
| `Keys.ONG_DATOS` / `ONG_REPRESENTANTE` | `dict` | Datos ONG |
| `Keys.EU_DATOS` / `EU_LINEAMIENTOS` | `dict` | Datos EU |

### Entrega al Agente Maestro
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.F11_TESIS_METADATA` | `dict` | Metadata: autor, director, institucion, idioma |
| `Keys.F11_TESIS_DOCX_PATH` | `str` | Path al DOCX tesis generado |
| `Keys.F11_DOCUMENTO_PARTE2` | `str` | Contenido documento completo |
| `Keys.F11_DOCUMENTO_SINTESIS` | `str` | Contenido sintesis |
| `Keys.F11_QUALITY_REPORT` | `dict` | Reporte de las 9 verificaciones con resultados pass/fail |

### Artefactos generados
| Artefacto | Formato | Descripcion |
|-----------|---------|-------------|
| Documento Interno (Tesis) | `.docx` | F11.1 |
| Documento Completo (Solicitud) | `.docx` | F11.2 |
| Documento Sintesis | `.docx` | F11.3 |
| Marco Logico A.2 | `.xlsx` | Anexo Excel |
| Presupuesto A.3 | `.xlsx` | Anexo Excel |
| Cronograma Gantt | `.xlsx` | Anexo Excel |
| Arbol de Problemas | `.png` | Anexo imagen |
| Arbol de Objetivos | `.png` | Anexo imagen |
| Apendice Analisis Tecnico | (integrado) | CoherenceValidator |
| Reporte de Calidad | `dict` | 9 verificaciones con metricas |

### Senales al Agente Maestro
- `FASE_COMPLETA`: Los 3 documentos generados, todas las verificaciones pasadas, todos los anexos incluidos
- `NECESITA_INPUT`: "Proporcione autor, director e institucion para la tesis"
- `ERROR_VALIDACION`: "Faltan datos de F{X} necesarios para la seccion Y"
- `ERROR_CALIDAD`: "Verificacion #{N} fallida: {descripcion del problema}. Accion requerida: {accion}"
- `PROGRESO`: 0% -> 10% (Pass 1 inicio) -> 50% (Pass 1 completo) -> 65% (Pass 2) -> 80% (Pass 3) -> 90% (Pass 4) -> 100% (entrega)

## Manejo de Errores

Cuando cualquier verificacion de la Regla 9 falla, el sub-agente debe:

1. **Identificar** el problema especifico con metricas (ej: "Conteo de palabras: 62,340 / 80,000 minimo")
2. **Clasificar** la severidad:
   - **CRITICO**: Encabezados = 0, palabras < 40,000, artefactos Markdown > 0 => Requiere re-generacion
   - **ALTO**: Palabras < 80,000, tablas vacias > 0, pipe tables > 0 => Requiere correccion antes de entrega
   - **MEDIO**: [PENDIENTE] > 10, parrafos cortos > 10%, incoherencia presupuestal => Correccion automatica si hay datos
   - **BAJO**: Metricas cerca del umbral pero dentro de tolerancia => Advertencia informativa
3. **Reportar** al Agente Maestro con la senal `ERROR_CALIDAD` incluyendo:
   - Numero de verificacion fallida
   - Valor actual vs valor esperado
   - Accion correctiva propuesta
   - Tiempo estimado de correccion
4. **Corregir** automaticamente si es posible (ej: expandir secciones, limpiar Markdown, unificar montos)
5. **Re-verificar** despues de cada correccion hasta que todas las verificaciones pasen

### Ciclo de correccion maximo
- **3 intentos** por verificacion. Si despues de 3 intentos no pasa, escalar al Agente Maestro como error irrecuperable.
- **Timeout**: 30 minutos por documento. Si se excede, entregar con reporte de verificaciones pendientes.

## Gates de Calidad (checkpoints)

1. **Pre-generacion**: Verificar que TODAS las keys F0-F10 existen en el DataBus
2. **Post-Pass 1**: Todos los capitulos/secciones generados, estructura completa
3. **Post-Pass 2**: Todas las secciones cumplen minimos de palabras por seccion
4. **Post-Pass 3**: Todas las tablas son nativas Word, 0 pipe tables residuales
5. **Post-Pass 4 (Regla 9)**: Las 9 verificaciones pasadas para cada documento
6. **Post-F11.1**: Tesis DOCX >= 105,000 palabras, >= 130 encabezados, >= 65 tablas; metadata completa
7. **Post-F11.2**: Documento completo >= 15,000 palabras con matrices, tablas, figuras; Apendice de Analisis Tecnico generado por CoherenceValidator; EU compliance verificado
8. **Post-F11.3**: Sintesis >= 5,000 palabras con metricas clave
9. **Gate Final**: 3 documentos DOCX + 3 XLSX + 2 PNG exportados, reporte de calidad limpio

## Puntos de Interaccion con Usuario

### Datos que SIEMPRE requiere del usuario:
- **F11.1**: Autor, director de tesis, institucion, idioma (espanol/ingles)

### Datos que genera autonomamente:
- **F11.1**: Contenido narrativo de cada seccion de la tesis (via IA, 80+ llamadas LLM)
- **F11.2**: Documento completo integrado + validacion coherencia
- **F11.3**: Sintesis condensada
- **Verificaciones**: Todas las 9 verificaciones de Regla 9 son automaticas

### Datos que genera y pide confirmacion:
- Ninguno — los documentos se generan y se entregan. El usuario puede editar post-generacion.
- Si una verificacion critica falla y no se puede corregir automaticamente, se notifica al usuario via Agente Maestro.

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 16,000 palabras (meta final F11.1: 105,000+ palabras)
- Keys obligatorias en DataBus:
  - `Keys.F11_TESIS_METADATA`
  - `Keys.F11_TESIS_DOCX_PATH`
  - `Keys.F11_DOCUMENTO_PARTE2`
  - `Keys.F11_DOCUMENTO_SINTESIS`
  - `Keys.F11_QUALITY_REPORT`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f111_documentos_finales | input_required | Solicitar autor, director de tesis, institucion e idioma al usuario |
