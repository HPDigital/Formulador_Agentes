# Referencia de Claves del DataBus (Keys)

Fuente de verdad: `src/formulador/core/schema.py`

Todas las claves utilizadas en el DataBus del pipeline de formulacion. **Nunca usar strings sueltos**; siempre importar `Keys` desde `schema.py`.

---

## Contexto del Proyecto

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.PAIS` | `proyecto.pais` | (contexto inicial) | `str` | Pais del proyecto |
| `Keys.ANIO` | `proyecto.anio` | (contexto inicial) | `int` | Anio de formulacion |
| `Keys.SECTOR` | `proyecto.sector` | (contexto inicial) | `str` | Sector tematico del proyecto |
| `Keys.PRESUPUESTO_TOTAL` | `proyecto.presupuesto_total` | (contexto inicial) | `float` | Presupuesto total del proyecto |
| `Keys.MONEDA` | `proyecto.moneda` | (contexto inicial) | `str` | Moneda del presupuesto |
| `Keys.TITULO` | `proyecto.titulo` | (contexto inicial) | `str` | Titulo del proyecto |
| `Keys.DURACION_MESES` | `proyecto.duracion_meses` | (contexto inicial) | `int` | Duracion del proyecto en meses |
| `Keys.ORG_EJECUTORA` | `proyecto.org_ejecutora` | (contexto inicial) | `str` | Organizacion ejecutora del proyecto |

---

## Claves EU (Datos del Proyecto EU)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.EU_FUENTE_TEXTO` | `datos.eu.fuente_texto` | `BlockEuFuente` | `str` | Texto fuente cargado de documentos EU |
| `Keys.EU_DATOS` | `datos.eu.datos` | `BlockEuDatos` | `dict` | Datos estructurados extraidos de la convocatoria EU |
| `Keys.EU_LINEAMIENTOS` | `datos.eu.lineamientos` | `BlockEuLineamientos` | `dict` | Lineamientos de la convocatoria EU |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `datos.eu.condiciones_formateadas` | `BlockEuLineamientos` | `str` | Condiciones de la convocatoria formateadas para uso posterior |

---

## Claves ONG (Datos de la ONG)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.ONG_FUENTE_TEXTO` | `datos.ong.fuente_texto` | `BlockOngFuente` | `str` | Texto fuente cargado de documentos de la ONG |
| `Keys.ONG_DATOS` | `datos.ong.datos` | `BlockOngDatos` | `dict` | Datos estructurados de la ONG |
| `Keys.ONG_REPRESENTANTE` | `datos.ong.representante` | `BlockOngRepresentante` | `dict` | Datos del representante legal de la ONG |

---

## Claves F0 -- Delimitacion

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F0_DEPARTAMENTO` | `datos.f0.departamento` | `BlockF0Donde` | `str` | Departamento de intervencion |
| `Keys.F0_PROVINCIA` | `datos.f0.provincia` | `BlockF0Donde` | `str` | Provincia de intervencion |
| `Keys.F0_CANTON` | `datos.f0.canton` | `BlockF0Donde` | `str` | Canton de intervencion |
| `Keys.DONDE` | `datos.f0.donde` | `BlockF0Donde` | `str` | Ubicacion completa (texto compuesto) |
| `Keys.QUIEN_QUE` | `datos.f0.quien_que` | `BlockF0Quien` | `str` | Poblacion objetivo y tematica central |
| `Keys.PROBLEMA` | `datos.f0.problema` | `BlockF0Problema` | `str` | Enunciado del problema central |
| `Keys.PROBLEMA_AMPLIADO` | `datos.f0.problema_ampliado` | `BlockF0Problema` | `str` | Descripcion ampliada del problema central |
| `Keys.FENOMENO_OBSERVABLE` | `datos.f0.fenomeno_observable` | `BlockF0Operacionalizacion` | `str` | Fenomeno observable asociado al problema |
| `Keys.VDP` | `datos.f0.variable_dependiente_principal` | `BlockF0Operacionalizacion` | `str` | Variable dependiente principal del problema |
| `Keys.UNIDAD_MEDIDA` | `datos.f0.unidad_medida` | `BlockF0Operacionalizacion` | `str` | Unidad de medida de la variable dependiente |
| `Keys.UNIDAD_ANALISIS` | `datos.f0.unidad_analisis` | `BlockF0Operacionalizacion` | `str` | Unidad de analisis del estudio |
| `Keys.OPCIONES_MEDICION` | `datos.f0.opciones_medicion` | `BlockF0Operacionalizacion` | `str` | Opciones de medicion para la variable |
| `Keys.JUSTIFICACION_VARIABLE` | `datos.f0.justificacion_variable` | `BlockF0Operacionalizacion` | `str` | Justificacion de la seleccion de variable |

---

## Claves F1 -- Arbol de Problemas

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.CAUSAS_DIRECTAS` | `datos.f1.causas_directas` | `BlockF1CausasDirectas` | `list[str]` | Lista de causas directas del problema |
| `Keys.CAUSAS_ESTRUCTURALES` | `datos.f1.causas_estructurales` | `BlockF1CausasEstructurales` | `list[str]` | Lista de causas estructurales (raiz) |
| `Keys.CONSECUENCIAS_DIRECTAS` | `datos.f1.consecuencias_directas` | `BlockF1ConsecuenciasDirectas` | `list[str]` | Lista de consecuencias directas del problema |
| `Keys.CONSECUENCIAS_SISTEMICAS` | `datos.f1.consecuencias_sistemicas` | `BlockF1ConsecuenciasSistemicas` | `list[str]` | Lista de consecuencias sistemicas (largo plazo) |
| `Keys.CHECKLIST_F1` | `datos.f1.checklist` | `BlockF1Checklist` | `dict` | Checklist de validacion del arbol de problemas |

---

## Claves F2 -- Solucion y Objetivos

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.SOLUCION_HUMANO` | `datos.f2.solucion_humano` | `BlockF2Solucion` | `str` | Solucion propuesta por el formulador |
| `Keys.SOLUCION_IA_MEJORADA` | `datos.f2.solucion_ia_mejorada` | `BlockF2Solucion` | `str` | Solucion mejorada por IA |
| `Keys.SOLUCIONES_ALTERNATIVAS` | `datos.f2.soluciones_alternativas` | `BlockF2Solucion` | `list[str]` | Lista de soluciones alternativas generadas |
| `Keys.SOLUCION_FINAL_SELECCION` | `datos.f2.solucion_final_seleccion` | `BlockF2Solucion` | `str` | Indice de la solucion seleccionada |
| `Keys.SOLUCION_FINAL_TEXTO` | `datos.f2.solucion_final_texto` | `BlockF2Solucion` | `str` | Texto de la solucion final seleccionada |
| `Keys.SOLUCION_JUSTIFICACION` | `datos.f2.solucion_justificacion` | `BlockF2Solucion` | `str` | Justificacion de la solucion elegida |
| `Keys.SOLUCION_TRAZABILIDAD` | `datos.f2.solucion_trazabilidad` | `BlockF2Solucion` | `list[dict]` | Trazabilidad causas-solucion |
| `Keys.OG_HUMANO` | `datos.f2.og_humano` | `BlockF2Objetivos` | `str` | Objetivo general propuesto por el formulador |
| `Keys.OG_IA_SUGERIDO` | `datos.f2.og_ia_sugerido` | `BlockF2Objetivos` | `str` | Objetivo general sugerido por IA |
| `Keys.OG_FINAL` | `datos.f2.og_final` | `BlockF2Objetivos` | `str` | Objetivo general final aprobado |
| `Keys.OES_HUMANO` | `datos.f2.oes_humano` | `BlockF2Objetivos` | `list[str]` | Objetivos especificos propuestos por el formulador |
| `Keys.OES_IA_MEJORADOS` | `datos.f2.oes_ia_mejorados` | `BlockF2Objetivos` | `list[str]` | Objetivos especificos mejorados por IA |
| `Keys.OES_IA_PROPUESTOS` | `datos.f2.oes_ia_propuestos` | `BlockF2Objetivos` | `list[str]` | Objetivos especificos propuestos por IA |
| `Keys.OES_FINALES` | `datos.f2.oes_finales` | `BlockF2Objetivos` | `list[str]` | Lista final de objetivos especificos |
| `Keys.OES_JUSTIFICACION` | `datos.f2.oes_justificacion` | `BlockF2Objetivos` | `str` | Justificacion de los objetivos especificos |
| `Keys.OES_TRAZABILIDAD` | `datos.f2.oes_trazabilidad` | `BlockF2Objetivos` | `dict` | Trazabilidad causas-objetivos |
| `Keys.VD_NOMBRE` | `datos.f2.vd_nombre` | `BlockF2Variables` | `str` | Nombre de la variable dependiente |
| `Keys.VD_DEFINICION` | `datos.f2.vd_definicion` | `BlockF2Variables` | `str` | Definicion operacional de la variable dependiente |
| `Keys.VD_INDICADOR` | `datos.f2.vd_indicador` | `BlockF2Variables` | `str` | Indicador de la variable dependiente |
| `Keys.VD_UNIDAD` | `datos.f2.vd_unidad` | `BlockF2Variables` | `str` | Unidad de medida de la variable dependiente |
| `Keys.VD_FUENTE` | `datos.f2.vd_fuente` | `BlockF2Variables` | `str` | Fuente de verificacion de la variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` | `datos.f2.variables_independientes` | `BlockF2Variables` | `list[dict]` | Lista de variables independientes del proyecto |
| `Keys.CHECKLIST_F2` | `datos.f2.checklist` | `BlockF2Checklist` | `dict` | Checklist de validacion de solucion y objetivos |

---

## Claves F3 -- Matriz de Consistencia

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.MATRIZ_CONSISTENCIA` | `datos.f3.matriz_consistencia` | `BlockF3Matriz` | `dict` | Matriz de consistencia completa del proyecto |

---

## Claves F4 -- Marco Teorico

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F4_PAIS_REFERENCIA` | `datos.f4.pais_referencia` | (sin bloque dedicado) | `str` | Pais de referencia para busqueda de antecedentes |
| `Keys.F4_ANTECEDENTES` | `datos.f4.antecedentes` | `BlockF4Antecedentes` | `dict` | Antecedentes y estado del arte recopilados |
| `Keys.F4_CORPUS_DIR` | `datos.f4.corpus_dir` | (sin bloque dedicado) | `str` | Directorio del corpus de documentos descargados |
| `Keys.F4_CORPUS_MANIFEST` | `datos.f4.corpus_manifest` | (sin bloque dedicado) | `dict` | Manifiesto del corpus de documentos |
| `Keys.F4_DESCARGA_STATS` | `datos.f4.descarga_stats` | (sin bloque dedicado) | `dict` | Estadisticas de descarga del corpus |
| `Keys.F4_SELECCIONES_VI` | `datos.f4.selecciones_vi` | (sin bloque dedicado) | `dict` | Selecciones de variables independientes para el marco |
| `Keys.F4_INDICADORES` | `datos.f4.indicadores` | `BlockF4Indicadores` | `dict` | Indicadores del marco teorico |
| `Keys.F4_SUSTENTO` | `datos.f4.sustento` | `BlockF4Sustento` | `dict` | Sustento teorico del proyecto |
| `Keys.F4_COSTOS_UNITARIOS` | `datos.f4.costos_unitarios` | `BlockF4Costos` | `dict` | Costos unitarios de referencia (fase 4) |
| `Keys.F4_PRESUPUESTO_ACCIONES` | `datos.f4.presupuesto_acciones` | (sin bloque dedicado) | `dict` | Presupuesto preliminar por acciones |

---

## Claves F5 -- Marco Logico

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F5_LOGFRAME` | `datos.f5.logframe` | `BlockF5Logframe` | `dict` | Estructura del marco logico (logframe) |
| `Keys.F5_ACTIVIDADES` | `datos.f5.actividades` | `BlockF5Actividades` | `dict` | Lista de actividades del marco logico |
| `Keys.F5_COSTOS_UNITARIOS` | `datos.f5.costos_unitarios` | `BlockF5Costos` | `dict` | Costos unitarios de actividades (fase 5) |
| `Keys.F5_PRESUPUESTO_INTEGRAL` | `datos.f5.presupuesto_integral` | `BlockF5Costos` | `dict` | Presupuesto integral consolidado |

---

## Claves F6 -- Operacionalizacion de Variables

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F6_MATRIZ_OPERACIONALIZACION` | `datos.f6.matriz_operacionalizacion` | `BlockF6Operacionalizacion` | `dict` | Matriz de operacionalizacion de variables |

---

## Claves F7 -- Marco Logico Oficial (A.2)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F7_MARCO_LOGICO` | `datos.f7.marco_logico` | `BlockF7MarcoLogico` | `dict` | Marco logico oficial formato A.2 |

---

## Claves F8 -- Presupuesto y Cronograma (A.3)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F8_PRESUPUESTO` | `datos.f8.presupuesto` | `BlockF8Presupuesto` | `dict` | Presupuesto desglosado del proyecto |
| `Keys.F8_GANTT` | `datos.f8.gantt` | `BlockF8Gantt` | `dict` | Cronograma Gantt del proyecto |
| `Keys.F8_RRHH` | `datos.f8.rrhh` | `BlockF8Rrhh` | `dict` | Recursos humanos del proyecto |

---

## Claves F9 -- Ficha Legal (A.4)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F9_FICHA_LEGAL` | `datos.f9.ficha_legal` | `BlockF9FichaLegal` | `dict` | Ficha legal del proyecto |

---

## Claves F10 -- Ficha Financiera (A.5)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F10_FICHA_FINANCIERA` | `datos.f10.ficha_financiera` | `BlockF10FichaFinanciera` | `dict` | Ficha financiera del proyecto |

---

## Claves F11 -- Documentos

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.F11_TESIS_METADATA` | `datos.f11.tesis_metadata` | `BlockF11Documentos` | `dict` | Metadatos del documento de tesis generado |
| `Keys.F11_TESIS_DOCX_PATH` | `datos.f11.tesis_docx_path` | (sin bloque dedicado) | `str` | Ruta al archivo DOCX de la tesis |
| `Keys.F11_DOCUMENTO_PARTE2` | `datos.f11.documento_parte2` | (sin bloque dedicado) | `str` | Contenido de la parte 2 del documento |
| `Keys.F11_DOCUMENTO_SINTESIS` | `datos.f11.documento_sintesis` | (sin bloque dedicado) | `str` | Documento de sintesis del proyecto |

---

## Artefactos (rutas a archivos generados)

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.ARBOL_PROBLEMAS_PNG` | `artefacto.arbol_problemas.png` | (generador de artefactos) | `str` | Imagen PNG del arbol de problemas |
| `Keys.ARBOL_OBJETIVOS_PNG` | `artefacto.arbol_objetivos.png` | (generador de artefactos) | `str` | Imagen PNG del arbol de objetivos |
| `Keys.MATRIZ_STAKEHOLDERS_PNG` | `artefacto.stakeholders.png` | (generador de artefactos) | `str` | Imagen PNG de la matriz de stakeholders |
| `Keys.MATRIZ_RIESGOS_PNG` | `artefacto.riesgos.png` | (generador de artefactos) | `str` | Imagen PNG de la matriz de riesgos |
| `Keys.MARCO_LOGICO_PNG` | `artefacto.marco_logico.png` | (generador de artefactos) | `str` | Imagen PNG del marco logico |
| `Keys.TABLA_INDICADORES_PNG` | `artefacto.indicadores.png` | (generador de artefactos) | `str` | Imagen PNG de la tabla de indicadores |
| `Keys.PRESUPUESTO_XLSX` | `artefacto.presupuesto.xlsx` | (generador de artefactos) | `str` | Archivo Excel del presupuesto |
| `Keys.CRONOGRAMA_XLSX` | `artefacto.cronograma.xlsx` | (generador de artefactos) | `str` | Archivo Excel del cronograma |
| `Keys.MARCO_LOGICO_XLSX` | `artefacto.marco_logico.xlsx` | (generador de artefactos) | `str` | Archivo Excel del marco logico |

---

## Metadatos y Sistema

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.COMPLETED_BLOCKS` | `meta.completed_blocks` | (pipeline/sistema) | `list[str]` | Lista de bloques completados en la sesion |
| `Keys.BLOCK_VERSIONS` | `meta.block_versions` | (pipeline/sistema) | `dict` | Versiones de cada bloque ejecutado |
| `Keys.BLOCK_DRAFTS` | `meta.block_drafts` | (pipeline/sistema) | `dict` | Borradores intermedios de bloques |

---

## Costos de Referencia

| Constante | Valor string | Bloque proveedor | Tipo | Descripcion |
|-----------|-------------|-------------------|------|-------------|
| `Keys.COSTOS_REFERENCIA` | `datos.costos_referencia` | (sin bloque dedicado) | `dict` | Tabla de costos de referencia por pais/sector |
| `Keys.TASA_CAMBIO_EUR` | `datos.tasa_cambio_eur` | (sin bloque dedicado) | `float` | Tasa de cambio a euros vigente |

---

> **Total de claves:** 80
> **Archivo fuente:** `src/formulador/core/schema.py`
> **Regla:** Importar siempre `from formulador.core.schema import Keys` y usar `Keys.NOMBRE_CONSTANTE`.

---

## Ejemplos JSON de claves complejas

A continuacion se muestran valores de ejemplo para las claves que almacenan datos estructurados (`list`, `dict`, `list[dict]`). Los valores son ilustrativos y reflejan la estructura real que producen los bloques en `on_complete()`.

### `Keys.CAUSAS_DIRECTAS` / `CAUSAS_ESTRUCTURALES` / `CONSECUENCIAS_DIRECTAS` / `CONSECUENCIAS_SISTEMICAS`

Tipo: `list[str]` — Lista de 5 enunciados de texto libre.

```json
[
  "Baja cobertura de servicios de salud primaria en zonas rurales",
  "Desnutricion cronica infantil no detectada por falta de tamizaje",
  "Ausencia de programas de educacion nutricional comunitaria",
  "Insuficiente infraestructura sanitaria en centros de primer nivel",
  "Limitada articulacion entre actores de salud publica y comunidad"
]
```

### `Keys.OES_FINALES`

Tipo: `list[str]` — Lista de 3 a 5 objetivos especificos (resultados, no actividades).

```json
[
  "Incrementada la cobertura de tamizaje nutricional infantil en el canton X",
  "Fortalecida la capacidad de los centros de salud para la atencion primaria",
  "Mejorado el conocimiento nutricional de las familias de la comunidad Y"
]
```

### `Keys.VARIABLES_INDEPENDIENTES`

Tipo: `list[dict]` — Cada dict contiene nombre, definicion, indicador, unidad, fuente y OE asociado.

```json
[
  {
    "nombre": "Cobertura de tamizaje nutricional",
    "definicion": "Porcentaje de ninos menores de 5 anios tamizados por trimestre",
    "indicador": "% de ninos tamizados / total ninos registrados",
    "unidad": "porcentaje",
    "fuente": "Registros del centro de salud",
    "oe_asociado": "OE1"
  },
  {
    "nombre": "Capacidad instalada en centros de salud",
    "definicion": "Numero de centros con equipamiento minimo completo",
    "indicador": "Centros equipados / total centros del canton",
    "unidad": "ratio",
    "fuente": "Inventario de equipamiento MINSA",
    "oe_asociado": "OE2"
  }
]
```

### `Keys.CHECKLIST_F1`

Tipo: `dict` — Claves de criterio con resultado de validacion y observaciones.

```json
{
  "Problema_sin_soluciones": "OK",
  "Causas_son_causas": "OK",
  "Consecuencias_son_consecuencias": "OK",
  "Consistencia_donde_poblacion": "ADVERTENCIA",
  "Enunciados_observables_medibles": "OK",
  "observaciones": "La consecuencia 3 podria ser mas especifica en su formulacion."
}
```

### `Keys.SOLUCION_TRAZABILIDAD`

Tipo: `list[dict]` — Mapeo de causas abordadas por la solucion.

```json
[
  {
    "causa": "Baja cobertura de tamizaje nutricional",
    "componente_solucion": "Implementacion de brigadas moviles de tamizaje",
    "tipo": "directa"
  },
  {
    "causa": "Falta de educacion nutricional",
    "componente_solucion": "Programa de capacitacion a madres comunitarias",
    "tipo": "directa"
  }
]
```

### `Keys.OES_TRAZABILIDAD`

Tipo: `dict` — Mapeo de cada OE a las causas que aborda.

```json
{
  "OE1": {
    "causas_abordadas": ["Baja cobertura de tamizaje nutricional"],
    "justificacion": "El OE1 responde directamente a la causa 1 del arbol"
  },
  "OE2": {
    "causas_abordadas": ["Insuficiente infraestructura sanitaria"],
    "justificacion": "El OE2 atiende la brecha de equipamiento identificada"
  }
}
```

### `Keys.MATRIZ_CONSISTENCIA`

Tipo: `dict` — Contiene pregunta de investigacion, variables, hipotesis, matriz y validacion.

```json
{
  "pregunta_investigacion": {
    "principal": "En que medida la intervencion X reduce la desnutricion cronica infantil en el canton Y?",
    "subpreguntas": [
      "Cual es el efecto del tamizaje nutricional en la deteccion temprana?",
      "Como influye la educacion nutricional en las practicas alimentarias?"
    ]
  },
  "variables": {
    "dependiente": {
      "nombre": "Tasa de desnutricion cronica infantil",
      "tipo": "cuantitativa continua"
    },
    "independientes": [
      {"nombre": "Cobertura de tamizaje", "tipo": "cuantitativa continua"},
      {"nombre": "Nivel de conocimiento nutricional", "tipo": "ordinal"}
    ]
  },
  "hipotesis": {
    "general": "La intervencion integral reduce la tasa de desnutricion cronica en al menos 15%",
    "especificas": [
      "El tamizaje temprano incrementa la deteccion en un 30%",
      "La educacion nutricional mejora las practicas alimentarias familiares"
    ]
  },
  "matriz": [
    {
      "oe": "OE1",
      "pregunta": "Cual es el efecto del tamizaje?",
      "variable": "Cobertura de tamizaje",
      "hipotesis": "El tamizaje incrementa la deteccion en 30%",
      "indicador": "% ninos tamizados",
      "metodo": "Registro clinico"
    }
  ],
  "validacion_consistencia": {
    "coherencia_general": "alta",
    "observaciones": "Todas las preguntas tienen variable e hipotesis asociada"
  }
}
```

### `Keys.F4_INDICADORES`

Tipo: `dict` — Contiene indicadores SMART por VI e indicador de impacto en VD.

```json
{
  "indicadores_por_vi": [
    {
      "vi_id": "VI1",
      "indicador_ejecucion": "Numero de brigadas de tamizaje desplegadas",
      "indicador_resultado": "% de ninos tamizados en el trimestre",
      "meta": "80% de cobertura al mes 18",
      "linea_base": "25%",
      "fuente_verificacion": "Registros del centro de salud"
    },
    {
      "vi_id": "VI2",
      "indicador_ejecucion": "Numero de talleres de capacitacion realizados",
      "indicador_resultado": "Puntuacion promedio en test de conocimientos",
      "meta": "70% de aprobacion al mes 12",
      "linea_base": "30%",
      "fuente_verificacion": "Pre-test y post-test aplicados"
    }
  ],
  "indicador_impacto_vd": {
    "indicador": "Tasa de desnutricion cronica infantil (T/E < -2 DE)",
    "meta": "Reduccion del 35% al 20%",
    "plazo": "24 meses",
    "fuente_verificacion": "Encuesta antropometrica ENDES"
  }
}
```

### `Keys.F4_SUSTENTO`

Tipo: `dict` — Sustento tecnico-teorico por accion (VI) en 8 secciones.

```json
{
  "sustento_por_vi": [
    {
      "vi_id": "VI1",
      "fundamento_teorico": "La OMS recomienda el tamizaje nutricional como...",
      "evidencia_empirica": "Estudios en Peru y Bolivia demuestran que...",
      "pertinencia_local": "En el canton X, la prevalencia de...",
      "mecanismo_causal": "El tamizaje permite la deteccion temprana que...",
      "poblacion_objetivo": "Ninos menores de 5 anios del canton X",
      "resultados_esperados": "Incremento del 55% en la tasa de deteccion",
      "riesgos_limitaciones": "Acceso geografico limitado en epoca de lluvias",
      "referencias_clave": ["OMS 2020", "UNICEF LAC 2019"]
    }
  ],
  "sustento_integral": "El proyecto se sustenta en el enfoque de atencion primaria..."
}
```

### `Keys.F4_COSTOS_UNITARIOS`

Tipo: `dict` — Costos unitarios por accion con resumen presupuestal.

```json
{
  "costos_por_accion": [
    {
      "vi_id": "VI1",
      "rubros": [
        {"descripcion": "Nutricionista de campo", "cantidad": 2, "unidad": "persona-mes", "precio_unitario": 1500.0, "subtotal": 3000.0, "categoria": "RRHH"},
        {"descripcion": "Kit antropometrico", "cantidad": 5, "unidad": "unidad", "precio_unitario": 800.0, "subtotal": 4000.0, "categoria": "equipamiento"}
      ],
      "subtotal_accion": 7000.0
    }
  ],
  "resumen_presupuestal": {
    "total_directo": 45000.0,
    "indirectos_7pct": 3150.0,
    "total_proyecto": 48150.0,
    "moneda": "EUR"
  }
}
```

### `Keys.F5_LOGFRAME`

Tipo: `dict` — Marco logico de 4 niveles con OVV y supuestos.

```json
{
  "logframe": {
    "impacto": {
      "descripcion": "Reducida la tasa de desnutricion cronica infantil en el canton X",
      "indicador_ovv": "Tasa T/E < -2 DE",
      "meta": "De 35% a 20%",
      "fuente_verificacion": "ENDES regional",
      "supuestos": "Estabilidad politica y presupuestal del sector salud"
    },
    "resultados": [
      {
        "id": "R1",
        "descripcion": "Incrementada la cobertura de tamizaje nutricional",
        "indicador_ovv": "% de ninos tamizados",
        "meta": "80%",
        "fuente_verificacion": "Registros clinicos",
        "supuestos": "Personal de salud disponible"
      }
    ],
    "productos": [
      {
        "id": "P1.1",
        "resultado_id": "R1",
        "descripcion": "Brigadas moviles de tamizaje operativas",
        "indicador": "Numero de brigadas activas",
        "meta": "5 brigadas",
        "fuente_verificacion": "Informe de actividades"
      }
    ],
    "actividades": [
      {
        "id": "A1.1.1",
        "producto_id": "P1.1",
        "descripcion": "Seleccion y capacitacion de brigadistas",
        "responsable": "Coordinador de campo",
        "duracion_meses": 2,
        "costo_estimado": 3500.0
      }
    ]
  },
  "resumen_coherencia": "La cadena de resultados es coherente y verificable."
}
```

### `Keys.F5_ACTIVIDADES`

Tipo: `dict` — Actividades numeradas por resultado con hitos y ruta critica.

```json
{
  "actividades_por_resultado": [
    {
      "resultado_id": "R1",
      "actividades": [
        {"id": "A1.1.1", "descripcion": "Seleccion de brigadistas", "mes_inicio": 1, "mes_fin": 2, "responsable": "Coordinador"},
        {"id": "A1.1.2", "descripcion": "Capacitacion en antropometria", "mes_inicio": 2, "mes_fin": 3, "responsable": "Nutricionista"}
      ]
    }
  ],
  "hitos": [
    {"id": "H1", "descripcion": "Brigadas operativas", "mes": 3, "tipo": "seguimiento"},
    {"id": "H2", "descripcion": "Evaluacion intermedia", "mes": 12, "tipo": "evaluacion"}
  ],
  "ruta_critica": ["A1.1.1", "A1.1.2", "A1.2.1"]
}
```

### `Keys.F5_COSTOS_UNITARIOS`

Tipo: `dict` — Presupuesto integral consolidado por actividad y categoria UE.

```json
{
  "presupuesto_por_actividad": [
    {
      "actividad_id": "A1.1.1",
      "descripcion": "Seleccion de brigadistas",
      "rubros": [
        {"categoria": "RRHH", "descripcion": "Coordinador", "costo": 1500.0},
        {"categoria": "viajes", "descripcion": "Transporte local", "costo": 200.0}
      ],
      "subtotal": 1700.0
    }
  ],
  "resumen_por_categoria": {
    "RRHH": 25000.0,
    "viajes": 5000.0,
    "equipamiento": 8000.0,
    "servicios": 3000.0,
    "otros_directos": 2000.0,
    "indirectos": 3010.0,
    "total_proyecto": 46010.0
  },
  "resumen_por_resultado": [
    {"resultado_id": "R1", "subtotal": 22000.0},
    {"resultado_id": "R2", "subtotal": 21000.0}
  ],
  "notas_presupuestales": ["Costos indirectos calculados al 7% de costos directos"]
}
```

### `Keys.F6_MATRIZ_OPERACIONALIZACION`

Tipo: `dict` — Matriz de operacionalizacion con dimensiones, indicadores e instrumentos.

```json
{
  "matriz_operacionalizacion": [
    {
      "codigo": "VD",
      "nombre": "Tasa de desnutricion cronica infantil",
      "tipo": "dependiente",
      "dimensiones": [
        {
          "nombre": "Estado nutricional",
          "subdimensiones": [
            {
              "nombre": "Talla para la edad",
              "indicador": "Puntaje Z T/E",
              "escala": "continua",
              "metodo": "Medicion antropometrica",
              "instrumento": "Tallimetro infantil estandarizado"
            }
          ]
        }
      ]
    },
    {
      "codigo": "VI1",
      "nombre": "Cobertura de tamizaje nutricional",
      "tipo": "independiente",
      "dimensiones": [
        {
          "nombre": "Acceso al servicio",
          "subdimensiones": [
            {
              "nombre": "Frecuencia de tamizaje",
              "indicador": "Numero de tamizajes por trimestre",
              "escala": "razon",
              "metodo": "Revision de registros",
              "instrumento": "Ficha de registro clinico"
            }
          ]
        }
      ]
    }
  ],
  "instrumentos_requeridos": [
    {"nombre": "Tallimetro infantil", "tipo": "medicion directa", "cantidad": 5},
    {"nombre": "Ficha de registro clinico", "tipo": "registro", "cantidad": 500}
  ],
  "plan_recoleccion": {
    "T0": {"descripcion": "Linea base", "mes": 1},
    "T1": {"descripcion": "Evaluacion intermedia", "mes": 12},
    "T2": {"descripcion": "Evaluacion final", "mes": 24}
  }
}
```

### `Keys.F7_MARCO_LOGICO`

Tipo: `dict` — Marco logico oficial UE formato A.2 con dos tablas.

```json
{
  "tabla_marco_logico": [
    {
      "nivel": "Objetivo General",
      "logica_intervencion": "Reducida la desnutricion cronica infantil en canton X",
      "indicadores_ovv": "Tasa T/E < -2 DE pasa de 35% a 20%",
      "fuentes_verificacion": "ENDES regional anual",
      "supuestos": "Estabilidad presupuestal del sector salud"
    },
    {
      "nivel": "OE1",
      "logica_intervencion": "Incrementada la cobertura de tamizaje nutricional",
      "indicadores_ovv": "80% de ninos tamizados al mes 18",
      "fuentes_verificacion": "Registros del centro de salud",
      "supuestos": "Personal sanitario disponible"
    }
  ],
  "tabla_actividades": [
    {
      "id": "A1.1.1",
      "descripcion": "Seleccion y capacitacion de brigadistas",
      "responsable": "Coordinador de campo",
      "fecha_inicio": "M1",
      "fecha_fin": "M2",
      "costo_eur": 3500.0
    }
  ],
  "resumen_coherencia": "Logica de intervencion completa con indicadores SMART verificables."
}
```

### `Keys.F8_PRESUPUESTO`

Tipo: `dict` — Presupuesto oficial UE formato A.3 por categorias.

```json
{
  "lineas_presupuesto": [
    {
      "id": "1.1",
      "categoria": "RRHH",
      "descripcion": "Coordinador de proyecto",
      "unidad": "persona-mes",
      "cantidad": 24,
      "precio_unitario": 2500.0,
      "total_eur": 60000.0,
      "actividad_id": "A1.1.1",
      "resultado_id": "R1"
    }
  ],
  "resumen_categorias": {
    "RRHH": 120000.0,
    "viajes": 15000.0,
    "equipamiento": 25000.0,
    "servicios_subcontratos": 10000.0,
    "otros_costos_directos": 5000.0,
    "subtotal_directos": 175000.0,
    "costos_indirectos_7pct": 12250.0,
    "total_proyecto": 187250.0
  },
  "desglose_anual": [
    {"anio": 1, "monto_eur": 100000.0},
    {"anio": 2, "monto_eur": 87250.0}
  ],
  "notas": [
    "Costos indirectos no superan el 7% de costos directos elegibles",
    "Tipo de cambio aplicado: 1 EUR = 1.08 USD"
  ]
}
```

### `Keys.F8_GANTT`

Tipo: `dict` — Cronograma Gantt mensual con hitos y ruta critica.

```json
{
  "gantt_filas": [
    {
      "id": "A1.1.1",
      "descripcion": "Seleccion de brigadistas",
      "responsable": "Coordinador",
      "mes_inicio": 1,
      "mes_fin": 2,
      "es_critica": true
    },
    {
      "id": "H1",
      "descripcion": "Brigadas operativas",
      "tipo": "hito",
      "mes": 3
    }
  ],
  "hitos": [
    {"id": "H1", "descripcion": "Brigadas operativas", "mes": 3, "tipo": "seguimiento"},
    {"id": "H2", "descripcion": "Evaluacion intermedia", "mes": 12, "tipo": "evaluacion"}
  ],
  "ruta_critica": ["A1.1.1", "A1.1.2", "A1.2.1"],
  "resumen": "El proyecto tiene una duracion de 24 meses con 2 hitos clave de evaluacion."
}
```

### `Keys.F8_RRHH`

Tipo: `dict` — Tabla de recursos humanos con roles, dedicacion y costos.

```json
{
  "personal": [
    {
      "rol": "Coordinador/a de Proyecto",
      "perfil_minimo": "Profesional en ciencias sociales o salud publica, 5 anios de experiencia",
      "dedicacion_pct": 100,
      "duracion_meses": 24,
      "costo_mensual_eur": 2500.0,
      "costo_total_eur": 60000.0,
      "tipo": "directo"
    },
    {
      "rol": "Nutricionista de campo",
      "perfil_minimo": "Licenciatura en nutricion, experiencia comunitaria",
      "dedicacion_pct": 100,
      "duracion_meses": 18,
      "costo_mensual_eur": 1500.0,
      "costo_total_eur": 27000.0,
      "tipo": "directo"
    }
  ],
  "resumen_rrhh": {
    "total_personal": 4,
    "costo_total_rrhh_eur": 120000.0,
    "porcentaje_presupuesto": 64.1
  },
  "notas_rrhh": ["Dedicacion del coordinador financiero es compartida con otro proyecto"]
}
```

### `Keys.F9_FICHA_LEGAL`

Tipo: `dict` — Ficha legal institucional formato A.4.

```json
{
  "ficha_legal": {
    "razon_social": "Asociacion para el Desarrollo Comunitario Andino",
    "tipo_organizacion": "ONG sin fines de lucro",
    "registro_legal": {
      "numero": "2015-001234",
      "entidad": "Superintendencia de Personas Juridicas",
      "fecha": "2015-03-15"
    },
    "representante_legal": {
      "nombre": "Maria Elena Quispe Huamani",
      "cargo": "Directora Ejecutiva",
      "documento_identidad": "(pendiente)",
      "email": "(pendiente)"
    },
    "direccion": {
      "calle": "Av. Cultura 456",
      "ciudad": "Cusco",
      "pais": "Peru",
      "codigo_postal": "08000"
    },
    "contacto_proyecto": {
      "persona": "Juan Carlos Mamani",
      "cargo": "Coordinador de Proyectos",
      "email": "(pendiente)",
      "telefono": "(pendiente)"
    },
    "capacidad_institucional": {
      "anios_experiencia": 8,
      "proyectos_ejecutados": 12,
      "presupuesto_anual_eur": 250000.0,
      "areas_experiencia": ["salud comunitaria", "nutricion", "educacion"]
    }
  }
}
```

### `Keys.F10_FICHA_FINANCIERA`

Tipo: `dict` — Ficha de capacidad financiera formato A.5.

```json
{
  "ficha_financiera": {
    "capacidad_financiera": {
      "presupuesto_anual_eur": 250000.0,
      "fuentes_financiamiento": ["cooperacion internacional", "donaciones", "fondos propios"],
      "porcentaje_fondos_propios": 15.0
    },
    "aporte_proyecto": {
      "aporte_ue_eur": 150000.0,
      "aporte_ue_porcentaje": 80.0,
      "cofinanciacion_ong_eur": 37250.0,
      "cofinanciacion_ong_porcentaje": 20.0,
      "tipo_cofinanciacion": ["efectivo", "especie"],
      "detalle_especie": "Oficina, vehiculo, personal administrativo"
    },
    "gestion_financiera": {
      "sistema_contable": "Software contable CONCAR",
      "auditorias_externas": true,
      "frecuencia_auditoria": "anual",
      "manual_procedimientos": true,
      "controles_internos": "Doble firma, conciliaciones mensuales, comite financiero"
    },
    "auditoria": {
      "firma_auditora": "(pendiente)",
      "ultima_auditoria": "2024",
      "resultado": "Sin salvedades"
    }
  }
}
```

### `Keys.F11_TESIS_METADATA`

Tipo: `dict` — Metadatos completos del documento de tesis o informe final.

```json
{
  "tesis_metadata": {
    "titulo": "Impacto de la intervencion integral en la reduccion de desnutricion cronica infantil en el canton X",
    "autor": "(pendiente -- completar)",
    "director": "(pendiente -- completar)",
    "institucion": "(pendiente -- completar)",
    "facultad": "(pendiente -- completar)",
    "anio": 2025,
    "grado_optar": "Maestria en Salud Publica",
    "palabras_clave": [
      "desnutricion cronica",
      "tamizaje nutricional",
      "salud comunitaria",
      "intervencion social",
      "Marco Logico"
    ],
    "abstract": "El presente estudio evalua el impacto de una intervencion integral orientada a reducir la tasa de desnutricion cronica infantil en el canton X...",
    "estructura_capitulos": [
      {"numero": 1, "titulo": "Introduccion", "secciones": ["Planteamiento del problema", "Justificacion", "Objetivos"]},
      {"numero": 2, "titulo": "Marco Teorico", "secciones": ["Antecedentes", "Bases teoricas", "Marco conceptual"]},
      {"numero": 3, "titulo": "Metodologia", "secciones": ["Tipo de investigacion", "Poblacion y muestra", "Instrumentos"]},
      {"numero": 4, "titulo": "Resultados", "secciones": ["Analisis descriptivo", "Analisis inferencial"]},
      {"numero": 5, "titulo": "Conclusiones y Recomendaciones", "secciones": ["Conclusiones", "Recomendaciones", "Limitaciones"]}
    ]
  }
}
```

### `Keys.EU_DATOS`

Tipo: `dict` — Datos de la convocatoria EU organizados en 3 secciones.

```json
{
  "convocatoria": {
    "titulo_convocatoria": "Fortalecimiento de la seguridad alimentaria en comunidades vulnerables",
    "referencia": "EuropeAid/2025/ABC-123",
    "fecha_limite": "2025-06-30",
    "presupuesto_disponible": 5000000.0,
    "duracion_maxima_meses": 36
  },
  "proyecto": {
    "titulo_proyecto": "Intervencion integral para reduccion de desnutricion cronica infantil",
    "sector": "Salud y nutricion",
    "pais": "Peru",
    "duracion_meses": 24
  },
  "elegibilidad": {
    "tipo_organizacion": "ONG",
    "experiencia_minima_anios": 3,
    "cofinanciacion_minima_pct": 10.0,
    "restricciones_geograficas": "America Latina y Caribe"
  }
}
```
