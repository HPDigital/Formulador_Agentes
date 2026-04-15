"""Prompt para extraccion de datos de convocatoria EU (EU.2)."""

SYSTEM_PROMPT = (
    "Eres un experto en convocatorias de cooperacion internacional "
    "de la Union Europea (EuropeAid / DG INTPA / DG NEAR)."
)

EU_DATOS_PROMPT = """\
Se te proporciona un TEXTO fuente que contiene informacion de una convocatoria \
de subvenciones EU y/o documentos del proyecto. Tu tarea es EXTRAER todos los \
datos identificativos y parametros del proyecto.

TEXTO FUENTE:
---
{texto_fuente}
---

{rag_context}

Extrae la informacion y devuelve SOLO un JSON valido con esta estructura exacta.
Si un campo no se encuentra en el texto, pon "" (cadena vacia). NO inventes datos.
Para campos numericos que no encuentres, pon 0.

{{
  "convocatoria": {{
    "referencia": "",
    "titulo_convocatoria": "",
    "organo_contratacion": "",
    "pais_organo": "",
    "programa_financiacion": "",
    "linea_presupuestaria": "",
    "fecha_publicacion": "",
    "fecha_limite_concept_note": "",
    "fecha_limite_full_application": "",
    "fecha_inicio_prevista": "",
    "lote": "",
    "titulo_lote": ""
  }},
  "proyecto": {{
    "titulo_proyecto": "",
    "id_proyecto": "",
    "objetivo_general_convocatoria": "",
    "objetivos_especificos_convocatoria": "",
    "sectores_tematicos": "",
    "zona_geografica_elegible": "",
    "duracion_minima_meses": 0,
    "duracion_maxima_meses": 0,
    "presupuesto_total_convocatoria_eur": 0,
    "subvencion_minima_eur": 0,
    "subvencion_maxima_eur": 0,
    "porcentaje_cofinanciacion_minimo": 0,
    "porcentaje_cofinanciacion_maximo": 0,
    "porcentaje_financiacion_eu_minimo": 0,
    "porcentaje_financiacion_eu_maximo": 0,
    "moneda": "EUR",
    "numero_subvenciones_previstas": 0
  }},
  "elegibilidad": {{
    "tipo_entidades_elegibles": "",
    "nacionalidad_solicitantes": "",
    "paises_ejecucion": "",
    "co_solicitantes_obligatorios": "",
    "experiencia_minima_anios": 0,
    "requisitos_financieros": "",
    "numero_maximo_propuestas": 0,
    "acciones_elegibles": "",
    "acciones_no_elegibles": "",
    "costes_elegibles": "",
    "costes_no_elegibles": ""
  }}
}}

Responde SOLO con JSON valido. Sin texto adicional.
"""

# Campos del formulario agrupados por seccion
CONV_FIELDS = [
    {"name": "referencia", "label": "Referencia de la Convocatoria", "type": "text", "placeholder": "EuropeAid/170-123/L/ACT/BO"},
    {"name": "titulo_convocatoria", "label": "Titulo de la Convocatoria", "type": "text", "required": True},
    {"name": "organo_contratacion", "label": "Organo de Contratacion", "type": "text"},
    {"name": "pais_organo", "label": "Pais del Organo", "type": "text"},
    {"name": "programa_financiacion", "label": "Programa de Financiacion", "type": "text", "placeholder": "DCI, NDICI, IcSP..."},
    {"name": "linea_presupuestaria", "label": "Linea Presupuestaria", "type": "text"},
    {"name": "fecha_publicacion", "label": "Fecha de Publicacion", "type": "text", "placeholder": "DD/MM/AAAA"},
    {"name": "fecha_limite_concept_note", "label": "Fecha Limite Nota Conceptual", "type": "text", "placeholder": "DD/MM/AAAA"},
    {"name": "fecha_limite_full_application", "label": "Fecha Limite Solicitud Completa", "type": "text", "placeholder": "DD/MM/AAAA"},
    {"name": "fecha_inicio_prevista", "label": "Fecha Inicio Prevista", "type": "text", "placeholder": "DD/MM/AAAA"},
    {"name": "lote", "label": "Lote (si aplica)", "type": "text"},
    {"name": "titulo_lote", "label": "Titulo del Lote", "type": "text"},
]

PROY_FIELDS = [
    {"name": "titulo_proyecto", "label": "Titulo del Proyecto", "type": "text", "required": True},
    {"name": "id_proyecto", "label": "ID del Proyecto", "type": "text"},
    {"name": "objetivo_general_convocatoria", "label": "Objetivo General de la Convocatoria", "type": "textarea", "height": 60},
    {"name": "objetivos_especificos_convocatoria", "label": "Objetivos Especificos de la Convocatoria", "type": "textarea", "height": 60},
    {"name": "sectores_tematicos", "label": "Sectores Tematicos Prioritarios", "type": "text"},
    {"name": "zona_geografica_elegible", "label": "Zona Geografica Elegible", "type": "text"},
    {"name": "duracion_minima_meses", "label": "Duracion Minima (meses)", "type": "number", "placeholder": "0"},
    {"name": "duracion_maxima_meses", "label": "Duracion Maxima (meses)", "type": "number", "placeholder": "0"},
    {"name": "presupuesto_total_convocatoria_eur", "label": "Presupuesto Total Convocatoria (EUR)", "type": "number", "placeholder": "0"},
    {"name": "subvencion_minima_eur", "label": "Subvencion Minima (EUR)", "type": "number", "placeholder": "0"},
    {"name": "subvencion_maxima_eur", "label": "Subvencion Maxima (EUR)", "type": "number", "placeholder": "0"},
    {"name": "porcentaje_cofinanciacion_minimo", "label": "Cofinanciacion Minima (%)", "type": "number", "placeholder": "0"},
    {"name": "porcentaje_cofinanciacion_maximo", "label": "Cofinanciacion Maxima (%)", "type": "number", "placeholder": "0"},
    {"name": "porcentaje_financiacion_eu_minimo", "label": "Financiacion EU Minima (%)", "type": "number", "placeholder": "0"},
    {"name": "porcentaje_financiacion_eu_maximo", "label": "Financiacion EU Maxima (%)", "type": "number", "placeholder": "0"},
    {"name": "moneda", "label": "Moneda", "type": "text", "placeholder": "EUR"},
    {"name": "numero_subvenciones_previstas", "label": "Nro. Subvenciones Previstas", "type": "number", "placeholder": "0"},
]

ELEG_FIELDS = [
    {"name": "tipo_entidades_elegibles", "label": "Tipo de Entidades Elegibles", "type": "textarea", "height": 60},
    {"name": "nacionalidad_solicitantes", "label": "Nacionalidad de Solicitantes", "type": "text"},
    {"name": "paises_ejecucion", "label": "Paises de Ejecucion", "type": "text"},
    {"name": "co_solicitantes_obligatorios", "label": "Co-solicitantes Obligatorios", "type": "text"},
    {"name": "experiencia_minima_anios", "label": "Experiencia Minima (anios)", "type": "number", "placeholder": "0"},
    {"name": "requisitos_financieros", "label": "Requisitos Financieros", "type": "text"},
    {"name": "numero_maximo_propuestas", "label": "Max. Propuestas por Solicitante", "type": "number", "placeholder": "0"},
    {"name": "acciones_elegibles", "label": "Acciones Elegibles", "type": "textarea", "height": 80},
    {"name": "acciones_no_elegibles", "label": "Acciones NO Elegibles", "type": "textarea", "height": 60},
    {"name": "costes_elegibles", "label": "Costes Elegibles", "type": "textarea", "height": 60},
    {"name": "costes_no_elegibles", "label": "Costes NO Elegibles", "type": "textarea", "height": 60},
]

# Secciones para la UI
SECTIONS = [
    ("convocatoria", "Datos de la Convocatoria", CONV_FIELDS),
    ("proyecto", "Datos del Proyecto", PROY_FIELDS),
    ("elegibilidad", "Elegibilidad", ELEG_FIELDS),
]

# Schema esperado para validacion
EXPECTED_SECTIONS = ("convocatoria", "proyecto", "elegibilidad")
