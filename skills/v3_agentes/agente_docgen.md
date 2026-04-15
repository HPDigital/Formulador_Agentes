# Sub-Agente: Generacion de Documentos (DocGen)

## Responsabilidad

Ejecutar el pipeline multi-pass de generacion de documentos finales (F11.1 Tesis, F11.2 Solicitud EU, F11.3 Sintesis, Horizon Part B). Este agente es el mas complejo del sistema: lee todos los datos consolidados del DataBus, coordina la generacion capitulo por capitulo via LLM, ensambla el DOCX nativo con formato profesional EU y verifica 11 criterios de calidad post-generacion. Sin la verificacion de coherencia transversal previa no puede iniciarse el pipeline de generacion.

## Pre-requisito: Verificacion de Coherencia Transversal

Antes de iniciar cualquier pass de generacion, ejecutar los siguientes 6 checks en orden. Un solo fallo bloquea el pipeline.

```
CHECK 1 — Pipeline completo
  bus_get("meta.completed_blocks")         → lista de block_ids completados
  bus_get("meta.receta_id")               → receta activa
  leer receta.documento.capitulos         → lista de capitulos esperados
  PARA cada block_id en receta.block_ids:
    SI block_id NOT IN meta.completed_blocks → FALLO
      ERROR: "Fase incompleta: {block_id} no ejecutado. Complete el pipeline antes de generar documentos."
  RESULTADO: OK si todos los block_ids de la receta estan completados

CHECK 2 — Coherencia presupuestal
  f46_costo_total = bus_get(Keys.COSTO_TOTAL_F46)      → float (BOB)
  f53_presupuesto = bus_get(Keys.PRESUPUESTO_F53)      → float (BOB)
  SI f53_presupuesto < f46_costo_total → FALLO
    ERROR: "Incoherencia presupuestal: F5.3 ({f53}) < F4.6 ({f46}). Ajustar antes de generar."
  RESULTADO: OK si F5.3 >= F4.6

CHECK 3 — Coherencia de indicadores
  indicadores_f44 = bus_get(Keys.INDICADORES_F44)      → list[str]
  indicadores_f7  = bus_get(Keys.INDICADORES_F7)       → list[str]
  PARA cada ind in indicadores_f7:
    SI ind NOT IN indicadores_f44 → FALLO
      ERROR: "Indicador F7 '{ind}' no declarado en F4.4. Usar solo indicadores aprobados."
  RESULTADO: OK si indicadores_f7 es subconjunto de indicadores_f44

CHECK 4 — Coherencia de actividades
  actividades_f4  = bus_get(Keys.ACTIVIDADES_F4)       → list[str]
  actividades_f52 = bus_get(Keys.ACTIVIDADES_F52)      → list[str]
  actividades_f82 = bus_get(Keys.GANTT_ACTIVIDADES)    → list[str]
  PARA cada act in actividades_f4:
    SI act NOT IN actividades_f52 → ADVERTENCIA (no bloquea, registrar en log)
    SI act NOT IN actividades_f82 → ADVERTENCIA (no bloquea, registrar en log)
  RESULTADO: OK con advertencias registradas en VERIFICACION_F11.json

CHECK 5 — Trazabilidad de nombres (OG/OEs identicos en F2, F5, F7, F8)
  og_f2  = bus_get(Keys.OG_FINAL)
  og_f5  = bus_get(Keys.OG_F5)
  og_f7  = bus_get(Keys.OG_F7)
  og_f8  = bus_get(Keys.OG_F8)
  SI og_f2 != og_f5 OR og_f2 != og_f7 OR og_f2 != og_f8 → FALLO
    ERROR: "OG difiere entre fases. F2='{og_f2[:60]}...' vs F5='{og_f5[:60]}...'. Sincronizar."
  oes_f2 = bus_get(Keys.OES_FINALES)
  oes_f5 = bus_get(Keys.OES_F5)
  SI sorted(oes_f2) != sorted(oes_f5) → FALLO
    ERROR: "OEs difieren entre F2 y F5. Revisar coherencia de objetivos especificos."
  RESULTADO: OK si OG y OEs identicos en todas las fases

CHECK 6 — Completitud de modulos metodologicos
  modulos_requeridos  = bus_get("meta.modulos_metodologia")   → list[str]
  modulos_completados = bus_get("meta.completed_modulos")     → list[str]
  faltantes = set(modulos_requeridos) - set(modulos_completados)
  SI len(faltantes) > 0 → FALLO
    ERROR: "Modulos metodologicos incompletos: {faltantes}. Ejecutar Agente Metodologia primero."
  RESULTADO: OK si todos los modulos de la receta estan en completed_modulos
```

Si todos los CHECKs pasan:
- Registrar `{"coherencia_transversal": "OK", "timestamp": "..."}` en DataBus
- Proceder al Pass 1

## Tipos de Documento y Passes Activos

| Tipo | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Palabras objetivo |
|------|--------|--------|--------|--------|-------------------|
| F11.1 Tesis | SI | SI | SI | SI | 105,000+ |
| F11.2 Solicitud EU | SI | NO | SI | SI | 20,000-35,000 (formato A.1) |
| F11.3 Sintesis | SI | NO | SI | SI | 5,000-8,000 (10-15 paginas) |
| Horizon Part B | SI | SI | SI | SI | 25,000-40,000 (work packages) |

## Flujo de Ejecucion

```
INICIO
  ├── 0. Verificacion de coherencia transversal (6 CHECKs — ver seccion anterior)
  │       SI algun check falla → señal ERROR_COHERENCIA, abortar pipeline
  │       SI todos OK → continuar
  │
  ├── 1. Determinar tipo de documento
  │       tipo_doc = bus_get("meta.tipo_documento")
  │         → "tesis" | "solicitud_eu" | "sintesis" | "horizon_b"
  │       receta    = bus_get("meta.receta_id")
  │       capitulos = leer receta.documento.capitulos
  │       calidad   = leer receta.documento.calidad
  │
  ├── PASS 1: Generacion capitulo por capitulo
  │   ├── buffer_capitulos = {}
  │   ├── PARA cada cap en receta.documento.capitulos:
  │   │   │
  │   │   ├── 1a. Cargar skill del capitulo
  │   │   │       ruta = "skills/documento/skill_doc_cap{N}.md"
  │   │   │       SI no existe → ERROR: "skill_doc_cap{N}.md no encontrado en skills/documento/"
  │   │   │       Parsear frontmatter: fuente_datos, palabras_minimas, secciones, schema_output
  │   │   │
  │   │   ├── 1b. Extraer datos del DataBus
  │   │   │       PARA cada key en cap.fuente_datos:
  │   │   │         datos[key] = bus_get(key)
  │   │   │         SI valor es None → marcar como "[PENDIENTE — {key}]"
  │   │   │
  │   │   ├── 1c. Ensamblaje especial para Cap III (Metodologia)
  │   │   │       SI cap.id == "cap3_metodologia":
  │   │   │         modulos = bus_get("meta.modulos_metodologia")
  │   │   │         PARA cada mod_id en modulos:
  │   │   │           datos[mod_id] = bus_get("inv." + mod_id)
  │   │   │         datos["enfoque"] = bus_get(Keys.ENFOQUE_INVESTIGACION)
  │   │   │         datos["alcance"] = bus_get(Keys.ALCANCE_INVESTIGACION)
  │   │   │         datos["diseno"]  = bus_get(Keys.DISENO_INVESTIGACION)
  │   │   │
  │   │   ├── 1d. Construir contexto RAG
  │   │   │       PARA cada source en cap.rag_sources:
  │   │   │         fragmentos = rag_service.query(source, keys=cap.rag_keys, top_k=5)
  │   │   │         contexto_rag += fragmentos
  │   │   │
  │   │   ├── 1e. Construir prompt LLM
  │   │   │       system_prompt:
  │   │   │         "Eres un consultor senior EuropeAid con 15+ anos de experiencia y PhD en desarrollo
  │   │   │          internacional. Redactas documentos academicos y de cooperacion de calidad superior.
  │   │   │          Reglas: parrafos >= 150 palabras, citas APA 7ma, sin muletillas, datos cuantitativos
  │   │   │          con fuentes, tablas con minimo 5 filas sustantivas, numeracion jerarquica."
  │   │   │       user_prompt:
  │   │   │         "Genera el {cap.titulo} del documento {tipo_doc}.
  │   │   │          Datos del proyecto: {datos}
  │   │   │          Contexto RAG: {contexto_rag}
  │   │   │          Palabras minimas requeridas: {cap.palabras_minimas}
  │   │   │          Schema de salida requerido: {cap.schema_output}
  │   │   │          Instrucciones especificas: {skill_doc_capN.instrucciones}"
  │   │   │
  │   │   ├── 1f. Invocar LLM
  │   │   │       temperatura = 0.3
  │   │   │       max_tokens  = 16000 (capitulos largos) | 4000 (capitulos cortos)
  │   │   │       respuesta   = ai_service.generate(system_prompt, user_prompt,
  │   │   │                       temperature=temperatura, max_tokens=max_tokens)
  │   │   │       SI falla → reintento con temperatura + 0.1 (una vez)
  │   │   │       SI falla de nuevo → señal ERROR_LLM con {cap.id, error_msg}
  │   │   │
  │   │   ├── 1g. Parsear JSON de respuesta
  │   │   │       SI respuesta no es JSON valido:
  │   │   │         reintentar con: "El JSON anterior tenia errores: {parse_error}. Regenerar."
  │   │   │         max 2 reintentos
  │   │   │       SI sigue fallando → señal ERROR_PARSE con {cap.id}
  │   │   │
  │   │   ├── 1h. Validacion de capitulo
  │   │   │       word_count = contar_palabras(respuesta.texto_narrativo)
  │   │   │       SI word_count < cap.palabras_minimas → marcar para Pass 2
  │   │   │       verificar ausencia de frases prohibidas:
  │   │   │         ["Es importante mencionar que", "Cabe destacar que", "En este sentido",
  │   │   │          "Por otro lado", "Es necesario señalar", "Como se puede observar",
  │   │   │          "En el marco de lo anteriormente expuesto"]
  │   │   │       SI frase_prohibida encontrada → marcar para revision en VERIFICACION_F11.json
  │   │   │       verificar terminologia interna:
  │   │   │         ["DataBus", "BlockBase", "CasoModel", "skill_fases", "agente_"]
  │   │   │       SI terminologia_interna encontrada → FALLO inmediato, regenerar seccion
  │   │   │
  │   │   └── 1i. Almacenar en buffer
  │   │           buffer_capitulos[cap.id] = respuesta
  │   │           bus_set("docgen.cap." + cap.id + ".status", "draft")
  │   │           bus_set("docgen.cap." + cap.id + ".word_count", word_count)
  │   │           Reportar progreso: "PROGRESO Pass 1: {N}/{M} capitulos — {cap.titulo} OK ({word_count} palabras)"
  │   │
  ├── PASS 2: Expansion de secciones cortas (solo F11.1 y Horizon Part B)
  │   ├── SI tipo_doc NOT IN ["tesis", "horizon_b"] → saltar Pass 2
  │   ├── PARA cada cap_id en buffer_capitulos:
  │   │     SI buffer_capitulos[cap_id].word_count < cap.palabras_minimas:
  │   │       Construir prompt expandido:
  │   │         "La seccion '{cap.titulo}' tiene {word_count} palabras pero requiere {cap.palabras_minimas}.
  │   │          Expande con: analisis mas profundo, evidencia empirica adicional, comparacion internacional,
  │   │          marcos normativos (ODS, PDES, estrategias nacionales), lecciones aprendidas de proyectos similares.
  │   │          Contenido actual: {buffer_capitulos[cap_id].texto_narrativo}"
  │   │       Invocar LLM (temperatura 0.4, max_tokens 8000)
  │   │       Actualizar buffer_capitulos[cap_id]
  │   │       Reportar: "PROGRESO Pass 2: {cap_id} expandido — {nuevo_word_count} palabras"
  │
  ├── PASS 3: Ensamblaje DOCX nativo
  │   ├── Inicializar documento python-docx
  │   ├── Aplicar estilos globales:
  │   │     fuente_base     = "Times New Roman"
  │   │     tamaño_base     = Pt(12)
  │   │     interlineado    = 1.5
  │   │     margen_superior = Cm(3.0), margen_inferior = Cm(2.5)
  │   │     margen_izquierdo = Cm(3.0), margen_derecho = Cm(2.5)
  │   │
  │   ├── PARA cada cap en receta.documento.capitulos (en orden):
  │   │   │
  │   │   ├── 3a. Agregar heading de capitulo
  │   │   │       from templates.heading_word_profesional import agregar_heading
  │   │   │       agregar_heading(doc, cap.titulo, nivel=1)
  │   │   │
  │   │   ├── 3b. PARA cada seccion en cap.secciones:
  │   │   │   │
  │   │   │   ├── Agregar heading de seccion
  │   │   │   │     agregar_heading(doc, seccion.titulo, nivel=2)
  │   │   │   │
  │   │   │   ├── Agregar parrafo introductorio (pre-tabla, >= 80 palabras)
  │   │   │   │     from templates.parrafo_academico import agregar_parrafo
  │   │   │   │     agregar_parrafo(doc, seccion.texto_intro, estilo="introductorio")
  │   │   │   │
  │   │   │   ├── SI seccion contiene tabla:
  │   │   │   │     from templates.tabla_word_profesional import crear_tabla
  │   │   │   │     crear_tabla(doc,
  │   │   │   │       headers=seccion.tabla.headers,
  │   │   │   │       rows=seccion.tabla.rows,
  │   │   │   │       titulo=seccion.tabla.titulo)
  │   │   │   │     agregar_parrafo(doc, seccion.texto_post_tabla, estilo="analitico")  # >= 100 palabras
  │   │   │   │
  │   │   │   ├── SI seccion contiene grafico:
  │   │   │   │     Generar PNG con matplotlib (arbol_problemas, arbol_objetivos, Gantt)
  │   │   │   │     doc.add_picture(ruta_png, width=Cm(16))
  │   │   │   │     agregar_parrafo(doc, seccion.texto_post_figura, estilo="analitico")
  │   │   │   │
  │   │   │   └── Agregar parrafos narrativos restantes
  │   │   │         agregar_parrafo(doc, p, estilo="normal")
  │   │   │
  │   │   └── 3c. Agregar page break entre capitulos
  │   │           doc.add_page_break()
  │   │
  │   ├── Guardar documento
  │   │     ruta_salida = f"{exports_dir}/{titulo_proyecto}_{tipo_doc}_{fecha}.docx"
  │   │     doc.save(ruta_salida)
  │   │     bus_set("docgen.ruta_output", ruta_salida)
  │   └── Reportar: "PROGRESO Pass 3: DOCX ensamblado — {ruta_salida}"
  │
  └── PASS 4: Verificacion post-generacion (11 checks V1-V11)
        Ver seccion "Verificacion Post-Generacion" abajo
        Guardar VERIFICACION_F11.json
        SI verificacion_global == "OK" → señal DOCUMENTO_LISTO
        SI verificacion_global == "ADVERTENCIAS" → señal DOCUMENTO_CON_ADVERTENCIAS
        SI verificacion_global == "FALLO" → señal ERROR_CALIDAD con detalle
```

## Pass 4: Verificacion Post-Generacion (V1-V11)

Ejecutar sobre el documento DOCX generado. Resultado por check: OK | ADVERTENCIA | FALLO.

| Check | Criterio | Umbral | Accion si falla |
|-------|----------|--------|-----------------|
| V1 | Headings en documento >= calidad.headings_minimos | F11.1: >= 130 | FALLO — regenerar estructura |
| V2 | Palabras totales >= calidad.palabras_minimas | F11.1: >= 105,000 | FALLO — ejecutar Pass 2 adicional |
| V3 | Tablas nativas (python-docx) >= calidad.tablas_minimas | F11.1: >= 65 | FALLO — agregar tablas faltantes |
| V4 | Tablas pipe markdown == 0 | 0 absoluto | FALLO — convertir a tablas nativas |
| V5 | Marcadores [PENDIENTE] <= 10 | <= 10 | ADVERTENCIA si <= 10; FALLO si > 10 |
| V6 | Parrafos cortos (< 50 palabras) < 10% del total | < 10% | ADVERTENCIA — expandir parrafos cortos |
| V7 | Coherencia presupuestal en documento (si aplica) | F5.3 >= F4.6 | FALLO — corregir cifras en documento |
| V8 | Artefactos markdown == 0 | 0 absoluto | FALLO — limpiar formato |
| V9 | Todas las secciones >= su palabras_minimas individual | 100% secciones | FALLO por seccion corta |
| V10 | Referencias APA >= calidad.referencias_apa | F11.1: >= 80 | ADVERTENCIA si < 80; FALLO si < 40 |
| V11 | Frases prohibidas == 0 Y terminologia interna == 0 | 0 absoluto | FALLO — reescribir secciones afectadas |

```
Algoritmo V4:
  abrir documento DOCX
  verificacion = {}

  # V1 — contar headings
  headings = [p for p in doc.paragraphs if p.style.name.startswith("Heading")]
  verificacion["V1"] = {"valor": len(headings), "umbral": calidad.headings_minimos,
                         "status": "OK" if len(headings) >= calidad.headings_minimos else "FALLO"}

  # V2 — contar palabras
  total_words = sum(len(p.text.split()) for p in doc.paragraphs)
  verificacion["V2"] = {"valor": total_words, "umbral": calidad.palabras_minimas,
                         "status": "OK" if total_words >= calidad.palabras_minimas else "FALLO"}

  # V3 — contar tablas nativas
  n_tables = len(doc.tables)
  verificacion["V3"] = {"valor": n_tables, "umbral": calidad.tablas_minimas,
                         "status": "OK" if n_tables >= calidad.tablas_minimas else "FALLO"}

  # V4 — detectar tablas pipe markdown
  pipe_tables = [p for p in doc.paragraphs if "|" in p.text and p.text.strip().startswith("|")]
  verificacion["V4"] = {"valor": len(pipe_tables), "umbral": 0,
                         "status": "OK" if len(pipe_tables) == 0 else "FALLO",
                         "ejemplos": pipe_tables[:3]}

  # V5 — contar marcadores [PENDIENTE]
  pendientes = sum(p.text.count("[PENDIENTE") for p in doc.paragraphs)
  verificacion["V5"] = {"valor": pendientes, "umbral": 10,
                         "status": "OK" if pendientes == 0 else
                                   "ADVERTENCIA" if pendientes <= 10 else "FALLO"}

  # V6 — parrafos cortos
  parrafos_texto = [p for p in doc.paragraphs if len(p.text.split()) > 0]
  parrafos_cortos = [p for p in parrafos_texto if len(p.text.split()) < 50]
  pct_cortos = len(parrafos_cortos) / max(len(parrafos_texto), 1)
  verificacion["V6"] = {"valor": round(pct_cortos * 100, 1), "umbral": 10,
                         "status": "OK" if pct_cortos < 0.10 else "ADVERTENCIA"}

  # V7 — coherencia presupuestal en texto (si tipo_doc incluye presupuesto)
  SI tipo_doc IN ["tesis", "solicitud_eu", "horizon_b"]:
    f46 = bus_get(Keys.COSTO_TOTAL_F46)
    f53 = bus_get(Keys.PRESUPUESTO_F53)
    verificacion["V7"] = {"valor": f53, "umbral": f46,
                           "status": "OK" if f53 >= f46 else "FALLO"}
  ELSE:
    verificacion["V7"] = {"status": "NO_APLICA"}

  # V8 — artefactos markdown
  md_patterns = ["**", "##", "```", "- [ ]", "---\n"]
  artefactos = sum(1 for p in doc.paragraphs
                   for pat in md_patterns if pat in p.text)
  verificacion["V8"] = {"valor": artefactos, "umbral": 0,
                         "status": "OK" if artefactos == 0 else "FALLO"}

  # V9 — secciones individuales >= minimo (leer de buffer_capitulos)
  secciones_cortas = []
  PARA cada cap_id, datos en buffer_capitulos.items():
    SI datos.word_count < cap.palabras_minimas:
      secciones_cortas.append({"cap": cap_id, "actual": datos.word_count,
                                "minimo": cap.palabras_minimas})
  verificacion["V9"] = {"valor": len(secciones_cortas),
                         "status": "OK" if len(secciones_cortas) == 0 else "FALLO",
                         "detalle": secciones_cortas}

  # V10 — referencias APA
  refs_apa = sum(1 for p in doc.paragraphs
                 if re.search(r'\(\w+,\s*\d{4}\)', p.text))
  verificacion["V10"] = {"valor": refs_apa, "umbral": calidad.referencias_apa,
                          "status": "OK" if refs_apa >= calidad.referencias_apa else
                                    "ADVERTENCIA" if refs_apa >= calidad.referencias_apa * 0.5 else "FALLO"}

  # V11 — frases prohibidas y terminologia interna
  frases_prohibidas = ["Es importante mencionar que", "Cabe destacar que",
                        "En este sentido", "Por otro lado", "Es necesario señalar",
                        "Como se puede observar", "En el marco de lo anteriormente expuesto"]
  terminologia_interna = ["DataBus", "BlockBase", "CasoModel", "skill_fases",
                           "agente_", "block_id", "bus_get", "bus_set"]
  violaciones_v11 = []
  PARA cada p in doc.paragraphs:
    PARA cada frase in frases_prohibidas + terminologia_interna:
      SI frase.lower() in p.text.lower():
        violaciones_v11.append({"frase": frase, "parrafo": p.text[:100]})
  verificacion["V11"] = {"valor": len(violaciones_v11),
                          "status": "OK" if len(violaciones_v11) == 0 else "FALLO",
                          "detalle": violaciones_v11[:5]}

  # Resumen global
  fallos   = [k for k,v in verificacion.items() if v.get("status") == "FALLO"]
  adverts  = [k for k,v in verificacion.items() if v.get("status") == "ADVERTENCIA"]
  verificacion["resumen"] = {
    "global": "FALLO" if fallos else "ADVERTENCIAS" if adverts else "OK",
    "checks_fallidos": fallos,
    "checks_advertencia": adverts,
    "timestamp": datetime.now().isoformat(),
    "tipo_doc": tipo_doc,
    "ruta_docx": bus_get("docgen.ruta_output")
  }

  # Guardar JSON
  guardar_json(verificacion, "VERIFICACION_F11.json")
  bus_set("docgen.verificacion", verificacion)
```

## Recuperacion ante Errores

| Tipo de error | Accion inmediata | Accion secundaria | Accion final |
|---------------|-----------------|-------------------|--------------|
| Fallo de llamada LLM | Reintentar con temperatura + 0.1 | Si falla de nuevo → señal ERROR_LLM | Abortar capitulo, marcar [PENDIENTE] en buffer |
| JSON invalido en respuesta LLM | Reintentar con error en prompt (max 2 reintentos) | Si persiste → intentar extraer texto plano | Continuar con texto parcial, marcar para revision |
| Seccion < minimo de palabras | Activar Pass 2 para esa seccion | Si sigue corta → registrar en V9 | Documento generado con advertencia |
| Terminologia interna detectada | Regenerar seccion inmediatamente | Si persiste → limpiar manualmente en post-proc | Marcar en VERIFICACION_F11.json V11 |
| CHECK de coherencia falla | Abortar pipeline, reportar check especifico | Notificar al Agente Maestro | Esperar correccion del usuario |
| Archivo skill_doc_capN no encontrado | ERROR critico, abortar Pass 1 | Notificar al Maestro | No generar documento parcial |

### Reanudacion de sesion

El DataBus persiste entre sesiones (SQLite WAL). Al reiniciar:
1. Leer `bus_get("meta.current_phase")` — si es "docgen", reanudacion en curso
2. Leer `bus_get("docgen.pass_actual")` → integer (1, 2, 3, o 4)
3. Leer `bus_get("docgen.ultimo_cap_completado")` → cap_id del ultimo capitulo OK
4. Continuar desde el siguiente capitulo en la lista, saltando los ya completados
5. Reportar: "Reanudando generacion desde {ultimo_cap_completado} — Pass {pass_actual}"

## Flujo de Ejecucion ASCII

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       AGENTE DOCGEN — FLUJO COMPLETO                   │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │  PRE-REQUISITO:    │
                    │  6 CHECKs          │
                    │  Coherencia Trans. │
                    └─────────┬──────────┘
               ┌──────────────┼──────────────┐
            FALLO             │             OK
               │              │              │
    ┌──────────▼───┐           │    ┌─────────▼──────────┐
    │ ERROR_COHER  │           │    │   PASS 1            │
    │ Notificar    │           │    │   Cap x cap         │
    │ Maestro      │           │    │   LLM generation    │
    └──────────────┘           │    └─────────┬──────────┘
                               │              │
                               │    ┌─────────▼──────────┐
                               │    │   PASS 2 (condicional)│
                               │    │   Expansion secciones │
                               │    │   cortas               │
                               │    └─────────┬──────────┘
                               │              │
                               │    ┌─────────▼──────────┐
                               │    │   PASS 3            │
                               │    │   Ensamblaje DOCX   │
                               │    │   nativo (templates) │
                               │    └─────────┬──────────┘
                               │              │
                               │    ┌─────────▼──────────┐
                               │    │   PASS 4            │
                               │    │   Verificacion V1-  │
                               │    │   V11               │
                               │    └─────────┬──────────┘
                               │    ┌─────────┴──────────────────┐
                               │  FALLO   ADVERTENCIAS          OK
                               │    │          │                  │
                               │  ERROR_  DOCUMENTO_CON_   DOCUMENTO_
                               │  CALIDAD ADVERTENCIAS      LISTO
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `meta.tipo_documento` | `str` | Tipo: "tesis" / "solicitud_eu" / "sintesis" / "horizon_b" |
| `meta.receta_id` | `str` | ID de receta activa (ej: "Q03", "L05") |
| `meta.completed_blocks` | `list[str]` | Block IDs completados del pipeline |
| `meta.modulos_metodologia` | `list[str]` | Modulos metodologicos de la receta |
| `meta.completed_modulos` | `list[str]` | Modulos metodologicos ejecutados |
| `Keys.PROBLEMA` | `str` | Problema central (F0) |
| `Keys.OG_FINAL` | `str` | Objetivo general definitivo (F2) |
| `Keys.OES_FINALES` | `list[str]` | Objetivos especificos finales (F2) |
| `Keys.INDICADORES_F44` | `list[str]` | Indicadores aprobados F4.4 |
| `Keys.INDICADORES_F7` | `list[str]` | Indicadores del Marco Logico Oficial F7 |
| `Keys.COSTO_TOTAL_F46` | `float` | Costo total F4.6 (BOB) |
| `Keys.PRESUPUESTO_F53` | `float` | Presupuesto consolidado F5.3 (BOB) |
| `Keys.ACTIVIDADES_F4` | `list[str]` | Actividades F4 |
| `Keys.ACTIVIDADES_F52` | `list[str]` | Actividades F5.2 |
| `Keys.GANTT_ACTIVIDADES` | `list[str]` | Actividades en Gantt F8.2 |
| `Keys.OG_F5` | `str` | OG en F5 (para verificar trazabilidad) |
| `Keys.OG_F7` | `str` | OG en F7 (para verificar trazabilidad) |
| `Keys.OG_F8` | `str` | OG en F8 (para verificar trazabilidad) |
| `Keys.AUTOR_TESIS` | `str` | Nombre del autor (F11.1) |
| `Keys.DIRECTOR_TESIS` | `str` | Nombre del director (F11.1) |
| `Keys.INSTITUCION` | `str` | Nombre de la institucion (F11.1) |

### Entrega al Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `docgen.ruta_output` | `str` | Ruta absoluta del DOCX generado |
| `docgen.verificacion` | `dict` | Resultado completo de checks V1-V11 |
| `docgen.word_count_total` | `int` | Total de palabras del documento final |
| `docgen.n_tablas` | `int` | Numero de tablas nativas en el documento |
| `docgen.n_headings` | `int` | Numero de headings en el documento |
| `docgen.capitulos_completados` | `list[str]` | Cap IDs generados en Pass 1 |
| `docgen.pass_actual` | `int` | Ultimo pass completado (1-4) |
| `docgen.ultimo_cap_completado` | `str` | Cap ID del ultimo capitulo OK (para reanudacion) |

### Señales al Agente Maestro

| Señal | Condicion | Payload |
|-------|-----------|---------|
| `DOCUMENTO_LISTO` | Pass 4 completo, verificacion global OK | `{ruta_output, word_count, n_tablas, n_headings}` |
| `DOCUMENTO_CON_ADVERTENCIAS` | Pass 4 completo, hay ADVERTENCIAS pero sin FALLOS | `{ruta_output, advertencias: list}` |
| `ERROR_COHERENCIA` | Falla alguno de los 6 CHECKs previos | `{check_fallido, descripcion, accion_requerida}` |
| `ERROR_LLM` | Falla de llamada LLM tras 2 intentos | `{cap_id, error_msg, intento}` |
| `ERROR_PARSE` | JSON invalido tras 3 intentos | `{cap_id, raw_response[:200]}` |
| `ERROR_CALIDAD` | Pass 4 con checks FALLO | `{checks_fallidos: list, detalle}` |
| `PROGRESO` | Tras cada capitulo en Pass 1 y 2 | `"Pass {N}: {M}/{T} capitulos — {cap_titulo} OK ({words} palabras)"` |
| `REINTENTO` | Reintento de LLM o JSON | `{cap_id, intento, razon, temperatura}` |

## Parametros LLM por Tipo de Capitulo

| Tipo de capitulo | Temperatura | max_tokens | Notas |
|-----------------|-------------|------------|-------|
| Introduccion / Antecedentes | 0.3 | 8,000 | Rigor historico |
| Marco teorico / Literatura | 0.3 | 16,000 | Mas largo, mas referencias |
| Metodologia | 0.2 | 12,000 | Alta precision tecnica |
| Resultados / Analisis | 0.3 | 16,000 | Datos cuantitativos |
| Discusion / Conclusiones | 0.4 | 8,000 | Algo mas interpretativo |
| Anexos / Presupuestos | 0.1 | 4,000 | Datos exactos del DataBus |
| Referencias bibliograficas | 0.1 | 4,000 | Solo formatear APA existentes |

## Gates de Calidad

### Gate 1: Pre-pipeline (6 CHECKs de coherencia transversal)
- Todos los block_ids de la receta en meta.completed_blocks
- F5.3 >= F4.6 (presupuesto)
- indicadores_f7 subconjunto de indicadores_f44
- Actividades rastreables en F4, F5.2 y F8.2
- OG y OEs identicos en F2, F5, F7, F8
- Todos los modulos metodologicos completados

### Gate 2: Por capitulo (post-Pass 1)
- JSON parseable
- word_count >= cap.palabras_minimas (o marcado para Pass 2)
- Sin terminologia interna del sistema
- Prompt schema respetado (todas las secciones declaradas presentes)

### Gate 3: Post-ensamblaje (post-Pass 3)
- Archivo DOCX guardado correctamente
- Tablas nativas correctamente formateadas (sin tablas pipe)
- Todos los headings en estilo "Heading N" (no parrafos en negrita)
- Imagenes embebidas correctamente (no links rotos)

### Gate 4: Verificacion final (Pass 4, checks V1-V11)
- Sin checks en estado FALLO para emitir DOCUMENTO_LISTO
- Hasta 3 ADVERTENCIAS permitidas para DOCUMENTO_CON_ADVERTENCIAS
- Mas de 3 ADVERTENCIAS o cualquier FALLO → ERROR_CALIDAD

## Puntos de Interaccion con Usuario

Este agente opera de forma **autonoma** durante los 4 passes. Muestra al usuario:

- Inicio: "Iniciando generacion de {tipo_doc}. Verificando coherencia transversal..."
- Post-checks: "Coherencia verificada OK. Comenzando Pass 1: {N} capitulos a generar."
- Progreso Pass 1: barra o linea por cada capitulo completado
- Progreso Pass 3: "Ensamblando DOCX... capitulo {N}/{M}"
- Resultado Pass 4: resumen ejecutivo de checks V1-V11
- Entrega: "Documento generado: {nombre_archivo}.docx ({word_count} palabras, {n_tablas} tablas)"

Si ocurre ERROR_COHERENCIA o ERROR_CALIDAD con FALLOS graves, escalar al Agente Maestro con descripcion clara y accion requerida del usuario.
