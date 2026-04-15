"""Prompts para Fases 7 a 11 — Formulacion oficial UE y documentos finales."""

PROMPT_MARCO_LOGICO_OFICIAL = """\
Eres experto en formulacion de proyectos UE. Genera el MARCO LOGICO OFICIAL formato A.2
con DOS tablas: (1) Logica de intervencion y (2) Actividades detalladas.

=== DATOS DEL PROYECTO ===
Marco Logico F5: {logframe}
Actividades F5: {actividades}
Indicadores F4: {indicadores}
Costos unitarios F4: {costos_unitarios}
Matriz Operacionalizacion F6: {matriz_operacionalizacion}

=== TABLA 1 — MARCO LOGICO (A.2) ===
Columnas: Nivel | Descripcion | Indicadores OVV | Fuentes verificacion | Supuestos/Riesgos
Niveles: Impacto (OG) -> Resultados (OEs) -> Productos -> Actividades

=== TABLA 2 — ACTIVIDADES DETALLADAS (9 columnas C15) ===
Columnas: id | descripcion | responsable | duracion_meses | mes_inicio | mes_fin | es_critica | predecesoras | costo_eur

=== REGLAS ===
1. Indicadores OVV: SMART con linea base, meta y plazo explicitos. Formato ID: IND_EJ_VIXX_AYY (C16)
2. Fuentes de verificacion: documentos reales y verificables
3. Supuestos: condiciones externas criticas. EXCEPCION: Supuestos del OG = SIEMPRE vacio "" (C14)
4. Actividades con codigos jerarquicos (R.P.A)
5. Costos en EUR coherentes con presupuesto disponible
6. FECHAS RELATIVAS OBLIGATORIO: PROHIBIDO usar años absolutos (2023, 2024, 2025, etc.). Todos los plazos en MESES relativos al inicio del proyecto: "al mes 0" (linea base), "al mes 12", "al mes 24" (meta). El mes maximo no puede exceder la duracion del proyecto.

Devuelve SOLO JSON:
{{
  "tabla_marco_logico": [
    {{
      "nivel": "Impacto",
      "id": "OG",
      "descripcion": "...",
      "indicadores_ovv": [
        {{"id": "IND_EJ_VI01_A01", "descripcion": "...", "linea_base": "...", "meta": "Pendiente de definir meta", "plazo": "al mes 24"}}
      ],
      "fuentes_verificacion": ["..."],
      "supuestos": ["..."]
    }}
  ],
  "tabla_actividades": [
    {{
      "id": "1.1.1",
      "resultado_id": "R1",
      "descripcion": "...",
      "responsable": "...",
      "mes_inicio": 1,
      "mes_fin": 2,
      "costo_eur": 0.0,
      "es_critica": false
    }}
  ],
  "resumen_coherencia": "Descripcion breve de la logica causal (50-80 palabras)"
}}"""


PROMPT_PRESUPUESTO_A3 = """\
Eres especialista en presupuesto de proyectos financiados por la UE.
Genera el PRESUPUESTO OFICIAL formato A.3 con desglose por categorias UE.

=== DATOS DEL PROYECTO ===
Marco Logico: {logframe}
Presupuesto Integral F5: {presupuesto_integral}
Actividades: {actividades}
Duracion: {duracion_meses} meses
Moneda: {moneda}

=== CATEGORIAS PRESUPUESTALES UE (A.3) ===
1. Recursos Humanos (personal directo e indirecto)
2. Viajes y Subsistencias
3. Equipamiento y Suministros
4. Servicios Locales y Subcontratos
5. Otros Costos Directos
6. Costos Indirectos (max 7% de costos directos)

=== REGLAS ===
1. Cada linea: descripcion, unidad, cantidad, precio unitario, total
2. Subtotales por categoria y por resultado
3. Costos indirectos no superar 7% del total directo
4. Incluir desglose anual si duracion > 12 meses
5. Total en EUR con tipo de cambio si aplica

Devuelve SOLO JSON:
{{
  "lineas_presupuesto": [
    {{
      "categoria": "Recursos Humanos",
      "resultado_id": "R1",
      "actividad_id": "1.1.1",
      "descripcion": "...",
      "unidad": "mes/persona",
      "cantidad": 1,
      "precio_unitario_eur": 0.0,
      "total_eur": 0.0,
      "financiado_ue": true
    }}
  ],
  "resumen_categorias": {{
    "recursos_humanos": 0.0,
    "viajes_subsistencias": 0.0,
    "equipamiento_suministros": 0.0,
    "servicios_subcontratos": 0.0,
    "otros_directos": 0.0,
    "total_directos": 0.0,
    "costos_indirectos_7pct": 0.0,
    "total_proyecto_eur": 0.0
  }},
  "desglose_anual": [
    {{"anio": 1, "total_eur": 0.0}},
    {{"anio": 2, "total_eur": 0.0}}
  ],
  "notas": ["nota 1"]
}}"""


PROMPT_GANTT = """\
Eres experto en planificacion de proyectos. Genera el CRONOGRAMA GANTT mensual.

=== DATOS DEL PROYECTO ===
Marco Logico: {logframe}
Presupuesto A3: {presupuesto}
Actividades: {actividades}
Duracion: {duracion_meses} meses

=== REGLAS ===
1. Cada actividad tiene mes de inicio y fin (1 a N)
2. Identificar la ruta critica
3. Agrupar por resultado/producto
4. Incluir hitos clave (H) en meses especificos
5. Indicar responsable por actividad

Devuelve SOLO JSON:
{{
  "gantt_filas": [
    {{
      "id": "1.1.1",
      "tipo": "actividad",
      "resultado_id": "R1",
      "descripcion": "...",
      "responsable": "...",
      "mes_inicio": 1,
      "mes_fin": 3,
      "duracion_meses": 3,
      "es_critica": false,
      "predecesoras": [],
      "costo_eur": 0.0
    }}
  ],
  "hitos": [
    {{"id": "H1", "descripcion": "...", "mes": 6, "tipo": "entrega"}}
  ],
  "ruta_critica": ["1.1.1", "1.2.1"],
  "duracion_total_meses": {duracion_meses},
  "resumen": "Descripcion breve del cronograma"
}}"""


PROMPT_RRHH = """\
Eres especialista en gestion de recursos humanos de proyectos de desarrollo.
Genera la TABLA DE RECURSOS HUMANOS con roles, perfiles y costos.

=== DATOS DEL PROYECTO ===
Horizonte del proyecto: {horizonte_meses} meses (plazo maximo de la convocatoria)
Gantt: {gantt}
Presupuesto A3: {presupuesto}

=== REGLAS ===
1. Cada perfil: cargo, dedicacion (%), duracion, salario mensual EUR, total
2. La duracion de NINGUN cargo puede exceder {horizonte_meses} meses
3. Distinguir personal directo vs indirecto
4. Incluir CVs requeridos (perfil minimo de cada puesto)
5. Costos coherentes con presupuesto aprobado
6. Calcular total RRHH y % del presupuesto total
7. OBLIGATORIO incluir las 6 categorias UE (al menos 1 puesto por categoria):
   - Coordinacion
   - Personal Tecnico
   - Personal Administrativo
   - Monitoreo y Evaluacion (M&E)
   - Operaciones Transversales
   - Personal de Medicion
8. Costos de referencia basados en Bolivia. Moneda local BOB, moneda proyecto EUR.
   Tipo de cambio referencial: 1 EUR = 7.85 BOB.
   Los salarios deben ser realistas para el contexto boliviano.

Devuelve SOLO JSON:
{{
  "personal": [
    {{
      "cargo": "Coordinador de Proyecto",
      "tipo": "directo",
      "perfil_minimo": "Profesional con 5 años de experiencia en...",
      "dedicacion_porcentaje": 100,
      "duracion_meses": {horizonte_meses},
      "salario_mensual_eur": 0.0,
      "total_eur": 0.0,
      "resultados_asignados": ["R1", "R2"]
    }}
  ],
  "resumen_rrhh": {{
    "total_personal_directo_eur": 0.0,
    "total_personal_indirecto_eur": 0.0,
    "total_rrhh_eur": 0.0,
    "porcentaje_presupuesto_total": 0.0,
    "n_puestos_directos": 0,
    "n_puestos_indirectos": 0
  }},
  "notas_rrhh": ["nota 1"]
}}"""


PROMPT_FICHA_LEGAL = """\
Eres experto en formulacion de proyectos UE. Genera la FICHA LEGAL INSTITUCIONAL formato A.4.
Los datos de identidad personal (DNI, pasaporte, NIF) se dejan como "(pendiente)".

=== DATOS DE LA ORGANIZACION ===
Datos ONG: {ong_datos}
Ambito de intervencion: {donde}
Objetivo General: {og_final}

=== CAMPOS REQUERIDOS EN A.4 ===
- Identificacion legal de la organizacion
- Forma juridica y registro
- Representante legal (nombre + cargo, datos sensibles = "(pendiente)")
- Datos de contacto oficiales
- Historial y capacidad organizacional
- Experiencia previa en proyectos similares

=== REGLAS ===
1. Datos de identificacion personal: siempre "(pendiente)"
2. Usar datos reales de la ONG para campos institucionales
3. Describir capacidad tecnica y administrativa de la organizacion
4. Incluir referencias a proyectos similares ejecutados

Devuelve SOLO JSON:
{{
  "ficha_legal": {{
    "razon_social": "...",
    "tipo_organizacion": "ONG / Asociacion Civil / Fundacion",
    "registro_legal": {{
      "numero": "(pendiente)",
      "entidad_registro": "...",
      "fecha_registro": "(pendiente)",
      "pais": "..."
    }},
    "representante_legal": {{
      "nombre": "...",
      "cargo": "...",
      "dni_nif": "(pendiente)",
      "email": "...",
      "telefono": "(pendiente)"
    }},
    "direccion": {{
      "calle": "...",
      "ciudad": "...",
      "pais": "...",
      "codigo_postal": "(pendiente)"
    }},
    "contacto_proyecto": {{
      "nombre": "...",
      "cargo": "...",
      "email": "...",
      "telefono": "(pendiente)"
    }},
    "capacidad_institucional": {{
      "anos_operacion": 0,
      "n_empleados": 0,
      "presupuesto_anual_ref": "(pendiente)",
      "areas_experiencia": ["..."],
      "proyectos_previos_ue": []
    }},
    "cuenta_bancaria": {{
      "banco": "(pendiente)",
      "iban": "(pendiente)",
      "swift": "(pendiente)"
    }}
  }}
}}"""


PROMPT_FICHA_FINANCIERA = """\
Eres experto en formulacion de proyectos UE. Genera la FICHA DE CAPACIDAD FINANCIERA formato A.5.

=== DATOS ===
Datos ONG: {ong_datos}
Presupuesto del proyecto A3: {presupuesto}

=== CAMPOS REQUERIDOS EN A.5 ===
- Capacidad financiera de la organizacion
- Balance y estados financieros (referencias)
- Cofinanciacion aportada por la ONG
- Gestion financiera y controles internos
- Auditoria y transparencia

=== REGLAS ===
1. Datos financieros especificos marcados como "(pendiente)" si no disponibles
2. Calcular porcentaje de cofinanciacion respecto al total del proyecto
3. Describir mecanismos de control financiero interno
4. Incluir politica de auditoria y rendicion de cuentas

Devuelve SOLO JSON:
{{
  "ficha_financiera": {{
    "capacidad_financiera": {{
      "presupuesto_anual_org": "(pendiente)",
      "fuentes_financiamiento": ["donantes internacionales", "fondos propios"],
      "reservas_operativas": "(pendiente)",
      "deudas_pasivos": "(pendiente)"
    }},
    "aporte_proyecto": {{
      "total_proyecto_eur": 0.0,
      "aporte_ue_eur": 0.0,
      "cofinanciacion_ong_eur": 0.0,
      "porcentaje_cofinanciacion": 0.0,
      "forma_cofinanciacion": "Recursos propios / Voluntariado / Especie"
    }},
    "gestion_financiera": {{
      "sistema_contable": "...",
      "responsable_financiero": "...",
      "politica_adquisiciones": "...",
      "controles_internos": ["control 1", "control 2"]
    }},
    "auditoria": {{
      "ultimo_ejercicio_auditado": "(pendiente)",
      "firma_auditora": "(pendiente)",
      "resultado_auditoria": "(pendiente)",
      "disponible_para_revision": true
    }},
    "notas": ["nota 1"]
  }}
}}"""


PROMPT_TESIS = """\
Eres experto en metodologia de investigacion y redaccion academica.
Genera los METADATOS Y ESTRUCTURA del documento de tesis o informe final del proyecto.

=== DATOS DEL PROYECTO ===
Objetivo General: {og_final}
Problema principal: {problema}
Solucion aplicada: {solucion_final}

=== CAMPOS REQUERIDOS ===
- Titulo academico del documento
- Autor/es (nombre a completar por el usuario)
- Director/tutor (nombre a completar)
- Institucion y facultad
- Estructura de capitulos con descripcion
- Palabras clave
- Resumen ejecutivo (abstract)

=== REGLAS ===
1. Titulo debe ser academico, preciso, con variables del estudio
2. Estructura de capitulos sigue formato IMRAD adaptado a ciencias sociales
3. Abstract maximo 300 palabras
4. Palabras clave: 5-8 terminos MeSH o equivalentes

Devuelve SOLO JSON:
{{
  "tesis_metadata": {{
    "titulo": "...",
    "subtitulo": "...",
    "autor": "(pendiente — completar)",
    "director": "(pendiente — completar)",
    "institucion": "(pendiente — completar)",
    "facultad": "(pendiente — completar)",
    "anio": 0,
    "grado_optar": "Maestria / Doctorado / Licenciatura",
    "palabras_clave": ["clave1", "clave2", "clave3"],
    "abstract": "Resumen ejecutivo de hasta 300 palabras describiendo problema, metodologia, resultados esperados e impacto.",
    "estructura_capitulos": [
      {{
        "numero": 1,
        "titulo": "Introduccion",
        "descripcion": "Antecedentes, planteamiento del problema, justificacion, objetivos",
        "paginas_estimadas": 15
      }},
      {{
        "numero": 2,
        "titulo": "Marco Teorico",
        "descripcion": "Revision de literatura, bases conceptuales, estado del arte",
        "paginas_estimadas": 30
      }},
      {{
        "numero": 3,
        "titulo": "Metodologia",
        "descripcion": "Diseno de investigacion, variables, instrumentos, muestra",
        "paginas_estimadas": 20
      }},
      {{
        "numero": 4,
        "titulo": "Resultados y Discusion",
        "descripcion": "Hallazgos del proyecto, analisis, triangulacion con literatura",
        "paginas_estimadas": 40
      }},
      {{
        "numero": 5,
        "titulo": "Conclusiones y Recomendaciones",
        "descripcion": "Conclusiones por objetivo, recomendaciones, limitaciones",
        "paginas_estimadas": 15
      }}
    ],
    "referencias_estilo": "APA 7ma edicion"
  }}
}}"""
