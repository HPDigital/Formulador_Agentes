# Sub-Agente: Anexos de Investigacion

## Responsabilidad

Generar los anexos especificos de la metodologia de investigacion que complementan los anexos estandar del documento de tesis. A diferencia de los anexos estandar (que cubren aspectos administrativos y de marco logico), estos anexos son estrictamente metodologicos: instrumentos de recoleccion de datos, codebooks, calculos muestrales, protocolos de campo, formularios de consentimiento y matrices de integracion.

Los anexos generados por este agente se integran al bloque de Anexos del documento final, numerados de forma correlativa a continuacion de los 21 anexos estandar. El tipo y cantidad de anexos depende directamente de la alternativa metodologica activa y de los modulos ejecutados por `agente_metodologia.md`.

## Anexos por Tipo de Investigacion

### Cuantitativos (prefijo Q*)

| Codigo | Titulo | Contenido minimo | Modulo origen |
|--------|--------|------------------|---------------|
| Q-A1 | Instrumentos de recoleccion cuantitativos | Cuestionario completo con items, escalas, instrucciones de aplicacion, tiempo estimado, validacion por expertos | mod_instrumentos_recoleccion |
| Q-A2 | Calculo muestral detallado | Formula de calculo (finita/infinita), parametros de potencia estadistica (alfa, beta, tamaño efecto), tabla de decision, justificacion del n seleccionado | mod_diseno_muestral |
| Q-A3 | Protocolo pretest-postest | Cronograma de mediciones, procedimiento de aplicacion, criterios de equivalencia de grupos, protocolo de seguimiento de participantes | mod_pretest_postest (si aplica) |
| Q-A4 | Plan de analisis estadistico | Pruebas estadisticas seleccionadas, supuestos que cada prueba requiere, software y version, codigo de analisis (pseudocodigo o R/SPSS), tabla de decision ante violacion de supuestos | mod_analisis_causal |
| Q-A5 | Control de variables extrañas | Tabla de variables confusoras identificadas, estrategia de control para cada una, grupos de comparacion | mod_control_sin_aleatorizacion (si aplica) |
| Q-A6 | Matriz de amenazas a validez | Tabla de amenazas internas y externas, probabilidad de ocurrencia, estrategia de mitigacion | mod_amenazas_validez |

### Cualitativos (prefijo L*)

| Codigo | Titulo | Contenido minimo | Modulo origen |
|--------|--------|------------------|---------------|
| L-A1 | Guias de entrevista o protocolos de observacion | Guion completo de entrevista semiestructurada o protocolo de observacion sistematica, con preguntas-guia, sondas, criterios de duracion | mod_instrumentos_recoleccion |
| L-A2 | Codebook — libro de codigos | Listado de categorias y subcategorias, definicion operacional de cada codigo, ejemplo de segmento textual, reglas de inclusion/exclusion | mod_codificacion_tematica |
| L-A3 | Protocolo de saturacion teorica | Criterio de saturacion adoptado, hoja de seguimiento por sesion, punto de cierre de recoleccion, tabla de saturacion progresiva | mod_saturacion_teorica |
| L-A4 | Formulario de consentimiento informado | Texto completo del formulario (objetivo, riesgos, beneficios, confidencialidad, derecho de retiro, contacto del equipo), version adulto y version para menores si aplica | mod_etica_consentimiento |
| L-A5 | Protocolo de reflexividad y bracketing | Memo reflexivo del investigador, declaracion de presuposiciones, estrategia de bracketing, bitacora de campo (formato) | mod_bracketing_fenomenologico (si aplica) |
| L-A6 | Protocolo de investigacion-accion | Diagrama de espiral accion-reflexion, roles de los actores participantes, cronograma de ciclos, instrumentos de documentacion del proceso | mod_ciclos_accion_reflexion (si aplica) |

### Mixtos (prefijo M*)

| Codigo | Titulo | Contenido minimo | Modulo origen |
|--------|--------|------------------|---------------|
| M-A1 | Justificacion del enfoque mixto | Argumentacion epistemologica, diseno seleccionado (convergente/secuencial/transformativo), diagrama de flujo de integracion | mod_justificacion_mezcla |
| M-A2 | Matriz de integracion — joint display | Tabla de meta-inferencia con columnas: OE / Resultado CUAN / Resultado CUAL / Convergencia o divergencia / Meta-inferencia | mod_integracion_mixta |
| M-A3 | Protocolo de meta-inferencia | Criterios para determinar convergencia/divergencia, procedimiento ante resultados contradictorios, nivel de integracion (diseno, metodo, interpretacion) | mod_integracion_mixta |
| M-A4 | Todos los anexos Q* y L* que apliquen | Segun las fases CUAN y CUAL del diseño mixto | Modulos correspondientes |

## Flujo de Ejecucion

```
INICIO
  ├── 1. Leer estado del DataBus
  │       bus_get("meta.receta_id")              → id de alternativa
  │       bus_get("inv.enfoque")                 → cuantitativo | cualitativo | mixto
  │       bus_get("meta.completed_modulos")      → lista de modulos ejecutados
  │       bus_get_all("Keys.INV_*")              → todas las keys de Cap III disponibles
  │
  ├── 2. Determinar lista de anexos a generar
  │       PARA cada modulo en meta.completed_modulos:
  │         Mapear modulo → lista de codigos de anexo (tabla MODULO_A_ANEXO)
  │       Si enfoque = mixto → agregar M-A1, M-A2, M-A3 obligatoriamente
  │       Resultado: lista_anexos_requeridos ordenada
  │
  ├── 3. Verificar precondiciones por anexo
  │       PARA cada anexo en lista_anexos_requeridos:
  │         Verificar que el modulo origen fue ejecutado (en meta.completed_modulos)
  │         Verificar que las keys INV_* del modulo estan en DataBus
  │         SI falta alguna key → excluir el anexo de esta corrida, registrar advertencia
  │
  ├── 4. PARA cada anexo en lista_anexos_requeridos:
  │   │
  │   ├── 4a. Construir prompt especializado del anexo
  │   │       Inyectar datos del DataBus relevantes al anexo:
  │   │         - DONDE, QUIEN_QUE, VDP (contexto del problema)
  │   │         - Keys INV_* especificas del modulo origen
  │   │         - OES_FINALES (para estructurar por objetivo si aplica)
  │   │       Incluir instrucciones de formato:
  │   │         - Numeracion de items del instrumento
  │   │         - Formato de tabla para codebook y plan estadistico
  │   │         - Lenguaje legal/formal para consentimiento informado
  │   │
  │   ├── 4b. Llamar ai_service.generate(system_prompt_anexo, user_prompt_anexo)
  │   │
  │   ├── 4c. Validar respuesta:
  │   │       Word count >= minimo del anexo (ver tabla de minimos)
  │   │       Campos obligatorios del anexo presentes
  │   │       SI falla → reintentar (max 2 veces)
  │   │
  │   ├── 4d. Escribir al DataBus:
  │   │       bus_set("inv.anexos.{codigo_anexo}", texto_del_anexo)
  │   │       bus_append("meta.completed_anexos", codigo_anexo)
  │   │
  │   └── 4e. Reportar progreso: "Anexo {codigo_anexo} generado ({N} palabras)"
  │
  ├── 5. Generar indice de anexos metodologicos
  │       Crear tabla con: Codigo | Titulo | Paginas estimadas
  │       Escribir al DataBus: bus_set("inv.indice_anexos_metodologicos", tabla)
  │
  └── 6. Gate final
          Todos los anexos requeridos en meta.completed_anexos
          Word count total de anexos metodologicos >= minimo (ver criterios)
          → señal FASE_COMPLETA
```

## Tabla de Mapeo: Modulo → Anexos

| Modulo completado | Anexos que genera |
|-------------------|-------------------|
| mod_hipotesis_variables | (sin anexo propio — datos integrados en Q-A4) |
| mod_diseno_muestral | Q-A2 |
| mod_amenazas_validez | Q-A6 |
| mod_control_sin_aleatorizacion | Q-A5 |
| mod_pretest_postest | Q-A3 |
| mod_analisis_causal | Q-A4 |
| mod_saturacion_teorica | L-A3 |
| mod_codificacion_tematica | L-A2 |
| mod_descripcion_densa | L-A5 (reflexividad etnografica) |
| mod_bracketing_fenomenologico | L-A5 |
| mod_teoria_fundamentada | L-A2 (codebook GTM ampliado) |
| mod_ciclos_accion_reflexion | L-A6 |
| mod_justificacion_mezcla | M-A1 |
| mod_integracion_mixta | M-A2, M-A3 |
| mod_instrumentos_recoleccion | Q-A1 (si cuantitativo) o L-A1 (si cualitativo) o ambos (si mixto) |
| mod_etica_consentimiento | L-A4 (siempre, independientemente del enfoque) |
| mod_triangulacion | (sin anexo propio — triangulacion se describe en Cap III) |
| mod_teoria_cambio_evaluativa | (sin anexo propio — diagrama de teoria de cambio en Cap III) |

## Prompts de IA por Tipo de Anexo

### System Prompt Base (todos los anexos)
```
Eres un metodolo go de investigacion con PhD y 15+ años diseñando instrumentos y protocolos
para tesis de maestria. Generas anexos metodologicos completos, rigurosos y listos para
incluir directamente en el documento de tesis. El enfoque es {enfoque}.
Cada anexo debe ser autocontenido: un lector debe poder usar el anexo sin leer el cuerpo principal.
Formato profesional: numeracion de items, tablas con encabezados, lenguaje tecnico preciso.
```

### Instrucciones Adicionales por Tipo

**Para instrumentos (Q-A1, L-A1)**
```
El instrumento debe incluir:
1. Caratula: titulo del estudio, fecha, codigo de encuesta/guia, tiempo estimado
2. Instrucciones para el encuestador/entrevistador
3. Instrucciones para el participante
4. Cuerpo del instrumento con items numerados consecutivamente
5. Escala de respuesta clara por cada item o bloque
6. Seccion de datos sociodemograficos al final
7. Agradecimiento y firma de recepcion si aplica
```

**Para calculo muestral (Q-A2)**
```
El anexo debe mostrar:
1. Formula utilizada con notacion estadistica
2. Parametros: nivel de confianza (Z), margen de error (e), p y q estimados, N poblacional si finita
3. Calculo paso a paso (sustitucion de valores)
4. Resultado: n calculado
5. Ajuste por desercion/no respuesta (factor de correccion)
6. n final adoptado
7. Tabla comparativa: diferentes escenarios de margen de error o nivel de confianza
```

**Para consentimiento informado (L-A4)**
```
El formulario debe incluir:
1. Encabezado institucional (institucion, nombre del estudio, investigador principal)
2. Proposito del estudio (lenguaje accesible, sin jerga tecnica)
3. Descripcion de la participacion (duracion, actividades, numero de sesiones)
4. Beneficios para el participante y para la sociedad
5. Riesgos o inconveniencias potenciales y medidas de mitigacion
6. Confidencialidad y uso de la informacion (grabacion, almacenamiento, destruccion)
7. Participacion voluntaria y derecho de retiro sin consecuencias
8. Contacto del equipo de investigacion e institucion
9. Firma del participante y del investigador con fecha
```

**Para joint display (M-A2)**
```
La matriz debe tener:
- Una fila por cada objetivo especifico
- Columna 1: OE (texto abreviado)
- Columna 2: Resultado CUAN (dato cuantitativo proyectado, con unidad)
- Columna 3: Resultado CUAL (tema o categoria emergente)
- Columna 4: Tipo de integracion (convergencia / complementariedad / divergencia)
- Columna 5: Meta-inferencia (interpretacion integrada, 2-3 oraciones)
- Nota al pie: fuentes de cada resultado y criterio de meta-inferencia adoptado
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `meta.receta_id` | `str` | ID de alternativa metodologica activa |
| `inv.enfoque` | `str` | cuantitativo / cualitativo / mixto |
| `meta.completed_modulos` | `list[str]` | Modulos de Cap III ya ejecutados |
| `Keys.PROBLEMA` | `str` | Problema central (F0) |
| `Keys.DONDE` | `str` | Ambito geografico (F0) |
| `Keys.QUIEN_QUE` | `str` | Poblacion objetivo (F0) |
| `Keys.OG_FINAL` | `str` | Objetivo general (F2) |
| `Keys.OES_FINALES` | `list[str]` | Objetivos especificos (F2) |
| `Keys.VDP` | `str` | Variable dependiente principal (F0) |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | Variables independientes (F2) |
| `Keys.INV_HIPOTESIS_GENERAL` | `dict` | (si cuantitativo) |
| `Keys.INV_HIPOTESIS_ESPECIFICAS` | `list[dict]` | (si cuantitativo) |
| `Keys.INV_DISENO_MUESTRAL` | `dict` | (si cuantitativo) |
| `Keys.INV_INSTRUMENTOS` | `list[dict]` | Instrumentos de recoleccion |
| `Keys.INV_CODEBOOK` | `dict` | (si cualitativo) |
| `Keys.INV_SATURACION` | `dict` | (si cualitativo) |
| `Keys.INV_ETICA` | `dict` | Protocolo etico y consentimiento |
| `Keys.INV_AMENAZAS_VALIDEZ` | `dict` | (si cuantitativo) |
| `Keys.INV_INTEGRACION_MIXTA` | `dict` | (si mixto) |
| `Keys.INV_CAP4_RESULTADOS` | `str` | Texto de resultados para joint display |

### Entrega al Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `inv.anexos.Q-A1` | `str` | Instrumento cuantitativo completo |
| `inv.anexos.Q-A2` | `str` | Calculo muestral detallado |
| `inv.anexos.Q-A3` | `str` | Protocolo pretest-postest |
| `inv.anexos.Q-A4` | `str` | Plan de analisis estadistico |
| `inv.anexos.Q-A5` | `str` | Control de variables extrañas |
| `inv.anexos.Q-A6` | `str` | Matriz de amenazas a validez |
| `inv.anexos.L-A1` | `str` | Guia de entrevista u observacion |
| `inv.anexos.L-A2` | `str` | Codebook completo |
| `inv.anexos.L-A3` | `str` | Protocolo de saturacion |
| `inv.anexos.L-A4` | `str` | Formulario de consentimiento informado |
| `inv.anexos.L-A5` | `str` | Protocolo de reflexividad/bracketing |
| `inv.anexos.L-A6` | `str` | Protocolo investigacion-accion |
| `inv.anexos.M-A1` | `str` | Justificacion del enfoque mixto |
| `inv.anexos.M-A2` | `str` | Matriz joint display |
| `inv.anexos.M-A3` | `str` | Protocolo de meta-inferencia |
| `inv.indice_anexos_metodologicos` | `str` | Tabla con codigos, titulos y paginas estimadas |
| `meta.completed_anexos` | `list[str]` | Lista de codigos de anexos generados |

_Nota: solo se escriben las keys correspondientes a los anexos efectivamente generados segun la receta y los modulos completados._

### Señales al Agente Maestro

| Señal | Condicion | Payload |
|-------|-----------|---------|
| `FASE_COMPLETA` | Todos los anexos requeridos generados, gate de calidad OK | `{anexos_generados: N, word_count_total}` |
| `PROGRESO` | Tras completar cada anexo | `"Anexo {codigo} generado ({N} palabras)"` |
| `ERROR` | Modulo origen no completado o key INV_* faltante | `{tipo, anexo, key_faltante, detalle}` |
| `ADVERTENCIA` | Anexo excluido por precondicion no satisfecha | `{codigo, razon, accion: excluido_de_esta_corrida}` |

## Gates de Calidad

### Gate 1: Pre-ejecucion
- `meta.completed_modulos` contiene al menos mod_instrumentos_recoleccion y mod_etica_consentimiento
- Keys INV_INSTRUMENTOS y INV_ETICA presentes en DataBus

### Gate 2: Por anexo
- Word count >= minimo del tipo de anexo (ver tabla):

| Tipo de anexo | Word count minimo |
|---------------|-------------------|
| Instrumento (Q-A1, L-A1) | 800 palabras |
| Calculo muestral (Q-A2) | 400 palabras |
| Protocolo de campo (Q-A3, L-A6) | 500 palabras |
| Plan estadistico (Q-A4) | 600 palabras |
| Control variables (Q-A5) | 400 palabras |
| Amenazas validez (Q-A6) | 400 palabras |
| Codebook (L-A2) | 800 palabras |
| Protocolo saturacion (L-A3) | 400 palabras |
| Consentimiento informado (L-A4) | 500 palabras |
| Reflexividad (L-A5) | 400 palabras |
| Joint display (M-A2) | 600 palabras |
| Meta-inferencia (M-A3) | 400 palabras |

### Gate 3: Final
- L-A4 (consentimiento informado) siempre presente independientemente del enfoque
- Q-A1 o L-A1 (instrumento de recoleccion) siempre presente
- Indice de anexos metodologicos generado
- Word count total de todos los anexos metodologicos >= 3,000 palabras

## Puntos de Interaccion con Usuario

Este agente opera de forma **completamente autonoma**. No requiere input del usuario. Reporta al Agente Maestro:

- "Generando {N} anexos metodologicos para diseño {enfoque}..."
- "Anexo {codigo}: {titulo} — completado ({N} palabras)."
- "Advertencia: Anexo {codigo} excluido — modulo {mod_id} no fue ejecutado."
- "Anexos metodologicos completos. {N} anexos generados, ~{TOTAL} palabras."

El Agente Maestro presenta resumen condensado al usuario. Si un anexo obligatorio no puede generarse por precondicion faltante, el Maestro informa al usuario y solicita confirmacion para continuar sin ese anexo.

## Verificacion de Calidad de Fase

### Criterios de completitud
- `meta.completed_anexos` contiene los codigos de todos los anexos determinados como requeridos
- L-A4 (consentimiento informado) siempre en meta.completed_anexos
- Al menos un instrumento de recoleccion (Q-A1 o L-A1) en meta.completed_anexos
- `inv.indice_anexos_metodologicos` presente en DataBus
- Word count total de anexos metodologicos >= 3,000 palabras

### Protocolo de interaccion

| Tipo de anexo | Tipo | Accion |
|---------------|------|--------|
| Todos los anexos | autonomous | Generar sin input del usuario, inyectar datos del DataBus |
| Anexo excluido por precondicion | advertencia | Registrar en DataBus y notificar al Agente Maestro sin bloquear la ejecucion |
| Reintento por fallo de IA | autonomous | Maximo 2 reintentos antes de registrar el fallo y continuar con el siguiente anexo |
