"""Prompt para extraccion de datos ONG (ONG.2 + ONG.3)."""

SYSTEM_PROMPT = (
    "Eres un asistente experto en cooperacion internacional (UE / EuropeAid)."
)

ONG_DATOS_PROMPT = """\
Se te proporciona un TEXTO fuente que contiene informacion sobre una ONG boliviana \
y/o su representante legal. Tu tarea es EXTRAER toda la informacion relevante \
y devolverla como JSON estructurado.

TEXTO FUENTE:
---
{texto_fuente}
---

{rag_context}

Extrae la informacion y devuelve SOLO un JSON valido con esta estructura exacta.
Si un campo no se encuentra en el texto, pon "" (cadena vacia). NO inventes datos.

{{
  "ong": {{
    "razon_social": "",
    "siglas": "",
    "nit": "",
    "tipo_entidad": "",
    "fecha_constitucion": "",
    "personeria_juridica": "",
    "domicilio_legal": "",
    "ciudad": "",
    "departamento": "",
    "telefono": "",
    "email": "",
    "web": "",
    "mision": "",
    "vision": "",
    "sector_actividad": "",
    "ambito_geografico": "",
    "anio_inicio_actividades": "",
    "registro_ong_vipfe": "",
    "cuenta_bancaria_entidad": "",
    "experiencia_cooperacion": ""
  }},
  "representante": {{
    "nombre_completo": "",
    "cargo": "",
    "ci": "",
    "ci_expedido": "",
    "nacionalidad": "",
    "profesion": "",
    "domicilio": "",
    "telefono": "",
    "email": "",
    "poder_notarial": "",
    "fecha_nombramiento": ""
  }}
}}

Responde SOLO con JSON valido. Sin texto adicional.
"""

# ── Campos ONG (19 fields) ──────────────────────────────────
ONG_FIELDS = [
    {"name": "razon_social", "label": "Razon Social (nombre oficial)", "type": "text", "required": True, "placeholder": "Ej: Fundacion para el Desarrollo Sostenible"},
    {"name": "siglas", "label": "Siglas / Acronimo", "type": "text", "placeholder": "Ej: FUNDESOL"},
    {"name": "nit", "label": "NIT", "type": "text", "placeholder": "Ej: 1234567890"},
    {"name": "tipo_entidad", "label": "Tipo de Entidad", "type": "text", "placeholder": "Asociacion | Fundacion | ONG | Cooperativa | IPDS"},
    {"name": "fecha_constitucion", "label": "Fecha de Constitucion", "type": "text", "placeholder": "DD/MM/AAAA"},
    {"name": "personeria_juridica", "label": "Personeria Juridica (Nro. Resolucion)", "type": "text", "placeholder": "Ej: RM 123/2005"},
    {"name": "domicilio_legal", "label": "Domicilio Legal", "type": "text", "placeholder": "Calle, numero, zona, ciudad"},
    {"name": "ciudad", "label": "Ciudad", "type": "text", "placeholder": "Ej: Cochabamba"},
    {"name": "departamento", "label": "Departamento", "type": "text", "placeholder": "Ej: Cochabamba"},
    {"name": "telefono", "label": "Telefono", "type": "text", "placeholder": "+591 ..."},
    {"name": "email", "label": "Email Institucional", "type": "text", "placeholder": "contacto@ong.org"},
    {"name": "web", "label": "Sitio Web", "type": "text", "placeholder": "https://www.ong.org"},
    {"name": "mision", "label": "Mision", "type": "textarea", "height": 60},
    {"name": "vision", "label": "Vision", "type": "textarea", "height": 60},
    {"name": "sector_actividad", "label": "Sector(es) de Actividad", "type": "text", "placeholder": "Educacion, salud, agropecuario..."},
    {"name": "ambito_geografico", "label": "Ambito Geografico de Operacion", "type": "text"},
    {"name": "anio_inicio_actividades", "label": "Anio de Inicio de Actividades", "type": "text", "placeholder": "Ej: 2005"},
    {"name": "registro_ong_vipfe", "label": "Registro ONG-VIPFE (si aplica)", "type": "text"},
    {"name": "cuenta_bancaria_entidad", "label": "Entidad Bancaria", "type": "text"},
    {"name": "experiencia_cooperacion", "label": "Experiencia en Cooperacion Internacional", "type": "textarea", "height": 80},
]

# ── Campos Representante Legal (11 fields) ───────────────────
REP_FIELDS = [
    {"name": "nombre_completo", "label": "Nombre Completo", "type": "text", "required": True},
    {"name": "cargo", "label": "Cargo en la ONG", "type": "text", "placeholder": "Director/a Ejecutivo/a, Presidente/a..."},
    {"name": "ci", "label": "Carnet de Identidad (CI)", "type": "text"},
    {"name": "ci_expedido", "label": "Expedido en", "type": "text"},
    {"name": "nacionalidad", "label": "Nacionalidad", "type": "text", "placeholder": "Ej: Boliviana"},
    {"name": "profesion", "label": "Profesion / Titulo", "type": "text"},
    {"name": "domicilio", "label": "Domicilio Personal", "type": "text"},
    {"name": "telefono", "label": "Telefono / Celular", "type": "text", "placeholder": "+591 ..."},
    {"name": "email", "label": "Email", "type": "text", "placeholder": "correo@ejemplo.com"},
    {"name": "poder_notarial", "label": "Poder Notarial (Nro. y fecha)", "type": "text", "placeholder": "Ej: Testimonio 234/2023 de 15/03/2023"},
    {"name": "fecha_nombramiento", "label": "Fecha de Nombramiento", "type": "text", "placeholder": "DD/MM/AAAA"},
]
