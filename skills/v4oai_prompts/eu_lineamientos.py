"""Prompt para extraccion de lineamientos EU (EU.3)."""

SYSTEM_PROMPT = (
    "Eres un experto en convocatorias de cooperacion internacional "
    "de la Union Europea (EuropeAid / DG INTPA / DG NEAR)."
)

EU_LINEAMIENTOS_PROMPT = """\
Se te proporciona un TEXTO fuente de una convocatoria de subvenciones EU. \
Tu tarea es generar un RESUMEN ESTRUCTURADO de todos los lineamientos, \
condiciones, criterios de evaluacion y requisitos que el proyecto debe cumplir \
para ser evaluado favorablemente.

TEXTO FUENTE:
---
{texto_fuente}
---

{rag_context}

Genera un JSON con esta estructura exacta. Extrae TODA la informacion relevante. \
Si un campo no se encuentra, pon "" o []. NO inventes datos.

{{
  "criterios_evaluacion": {{
    "relevancia": {{
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0,
      "puntuacion_minima_aprobacion": 0
    }},
    "diseno_metodologia": {{
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    }},
    "sostenibilidad": {{
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    }},
    "capacidad_operativa": {{
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    }},
    "presupuesto_eficiencia": {{
      "peso_pct": 0,
      "sub_criterios": [],
      "puntuacion_maxima": 0
    }},
    "puntuacion_total_maxima": 0,
    "puntuacion_minima_global": 0
  }},
  "requisitos_propuesta": {{
    "formato_nota_conceptual": "",
    "formato_solicitud_completa": "",
    "idioma": "",
    "paginas_maximas_concepto": 0,
    "paginas_maximas_solicitud": 0,
    "documentos_requeridos": [],
    "sistema_presentacion": ""
  }},
  "condiciones_ejecucion": {{
    "periodo_ejecucion_max_meses": 0,
    "costes_indirectos_max_pct": 0,
    "reserva_imprevistos_max_pct": 0,
    "comunicacion_visibilidad": "",
    "auditorias": "",
    "informes_requeridos": [],
    "plazo_informes_dias": 0,
    "subcontratacion_max_pct": 0,
    "compras_reglas": ""
  }},
  "prioridades_transversales": {{
    "genero": "",
    "medio_ambiente": "",
    "derechos_humanos": "",
    "gobernanza": "",
    "otros": ""
  }},
  "marco_logico_requerido": {{
    "formato": "",
    "niveles": "",
    "indicadores_requeridos": "",
    "linea_base_requerida": ""
  }},
  "resumen_ejecutivo": ""
}}

Responde SOLO con JSON valido. Sin texto adicional.
"""

# ── Criterios de evaluacion (para UI cards) ──────────────────
CRITERIOS_EVAL = [
    ("relevancia", "Relevancia"),
    ("diseno_metodologia", "Diseno y Metodologia"),
    ("sostenibilidad", "Sostenibilidad"),
    ("capacidad_operativa", "Capacidad Operativa"),
    ("presupuesto_eficiencia", "Presupuesto y Eficiencia"),
]

# ── Campos de formulario por seccion ─────────────────────────
REQUISITOS_FIELDS = [
    {"name": "formato_nota_conceptual", "label": "Formato de Nota Conceptual", "type": "text"},
    {"name": "formato_solicitud_completa", "label": "Formato de Solicitud Completa", "type": "text"},
    {"name": "idioma", "label": "Idioma(s) de Presentacion", "type": "text"},
    {"name": "paginas_maximas_concepto", "label": "Paginas Max. Nota Conceptual", "type": "number", "placeholder": "0"},
    {"name": "paginas_maximas_solicitud", "label": "Paginas Max. Solicitud Completa", "type": "number", "placeholder": "0"},
    {"name": "documentos_requeridos", "label": "Documentos Requeridos (uno por linea)", "type": "textarea", "height": 80},
    {"name": "sistema_presentacion", "label": "Sistema de Presentacion", "type": "text", "placeholder": "PROSPECT / PADOR / email"},
]

CONDICIONES_FIELDS = [
    {"name": "periodo_ejecucion_max_meses", "label": "Periodo Max. Ejecucion (meses)", "type": "number", "placeholder": "0"},
    {"name": "costes_indirectos_max_pct", "label": "Costes Indirectos Max. (%)", "type": "number", "placeholder": "0"},
    {"name": "reserva_imprevistos_max_pct", "label": "Reserva Imprevistos Max. (%)", "type": "number", "placeholder": "0"},
    {"name": "comunicacion_visibilidad", "label": "Comunicacion y Visibilidad EU", "type": "textarea", "height": 60},
    {"name": "auditorias", "label": "Auditorias / Verificacion de Gastos", "type": "text"},
    {"name": "informes_requeridos", "label": "Informes Requeridos (uno por linea)", "type": "textarea", "height": 60},
    {"name": "plazo_informes_dias", "label": "Plazo Informes (dias)", "type": "number", "placeholder": "0"},
    {"name": "subcontratacion_max_pct", "label": "Subcontratacion Max. (%)", "type": "number", "placeholder": "0"},
    {"name": "compras_reglas", "label": "Reglas de Adquisiciones", "type": "text"},
]

PRIORIDADES_FIELDS = [
    {"name": "genero", "label": "Igualdad de Genero", "type": "text"},
    {"name": "medio_ambiente", "label": "Medio Ambiente", "type": "text"},
    {"name": "derechos_humanos", "label": "Derechos Humanos", "type": "text"},
    {"name": "gobernanza", "label": "Gobernanza", "type": "text"},
    {"name": "otros", "label": "Otras Prioridades", "type": "text"},
]

MARCO_LOGICO_FIELDS = [
    {"name": "formato", "label": "Formato Requerido (EU PCM, A.2, etc.)", "type": "text"},
    {"name": "niveles", "label": "Niveles (Impacto, Efectos, Productos, Actividades)", "type": "text"},
    {"name": "indicadores_requeridos", "label": "Tipo de Indicadores Requeridos", "type": "text"},
    {"name": "linea_base_requerida", "label": "Linea Base Requerida", "type": "text"},
]

# Secciones para la UI (no incluye criterios_evaluacion ni resumen que son especiales)
FORM_SECTIONS = [
    ("requisitos_propuesta", "Requisitos de la Propuesta", REQUISITOS_FIELDS),
    ("condiciones_ejecucion", "Condiciones de Ejecucion", CONDICIONES_FIELDS),
    ("prioridades_transversales", "Prioridades Transversales", PRIORIDADES_FIELDS),
    ("marco_logico_requerido", "Marco Logico Requerido", MARCO_LOGICO_FIELDS),
]

# Todas las secciones esperadas en el JSON
EXPECTED_SECTIONS = (
    "criterios_evaluacion",
    "requisitos_propuesta",
    "condiciones_ejecucion",
    "prioridades_transversales",
    "marco_logico_requerido",
    "resumen_ejecutivo",
)
