"""Agente A02: Datos de la ONG.

Recopila datos institucionales de la ONG y datos del representante legal.
Opcionalmente puede extraer datos de texto institucional pegado usando LLM.
"""
import json
import logging
import re
import time
from pathlib import Path

from canonical_keys import K
from ai_service import get_ai_service

logger = logging.getLogger(__name__)

BASE_SYSTEM_PROMPT = """\
Eres un experto en documentacion institucional de ONGs con mas de 20 anios \
de experiencia en fortalecimiento institucional y cumplimiento documental. Tu especialidad es analizar \
documentos institucionales (estatutos, personeria juridica, memorias, \
paginas web) y extraer datos estructurados de la organizacion.

Tu tarea es analizar el texto institucional proporcionado y extraer \
datos estructurados en formato JSON.

INSTRUCCIONES ESTRICTAS:
1. Lee el texto completo proporcionado.
2. Extrae TODOS los campos solicitados. Si un dato no esta disponible, usa null.
3. Para la mision y vision, transcribe textualmente si estan disponibles.
4. Para areas de trabajo, usa un array JSON.
5. Para experiencia, resume los proyectos/programas mas relevantes.
6. Responde UNICAMENTE con el JSON, sin texto adicional.

FORMATO DE RESPUESTA (JSON):
{
    "ONG_001": "nombre completo de la organizacion",
    "ONG_002": "siglas o acronimo",
    "ONG_003": "NIT o numero de identificacion tributaria",
    "ONG_004": "tipo de entidad (asociacion, fundacion, ONG, etc.)",
    "ONG_005": "fecha de constitucion (YYYY-MM-DD)",
    "ONG_006": "numero/referencia de personeria juridica",
    "ONG_007": "direccion fisica",
    "ONG_008": "ciudad",
    "ONG_009": "departamento/estado/provincia",
    "ONG_010": "telefono",
    "ONG_011": "correo electronico institucional",
    "ONG_012": "sitio web",
    "ONG_013": "mision institucional (texto completo)",
    "ONG_014": "vision institucional (texto completo)",
    "ONG_015": ["area de trabajo 1", "area de trabajo 2"],
    "ONG_016": "ambito geografico de actuacion",
    "ONG_017": "resumen de experiencia relevante",
    "ONG_018": "numero de registro VIPFE (si aplica)",
    "ONG_019": "datos de cuenta bancaria institucional",
    "ONG_020": "nombre completo del representante legal",
    "ONG_021": "cargo del representante legal",
    "ONG_022": "numero de CI/DNI del representante",
    "ONG_023": "lugar de expedicion de CI",
    "ONG_024": "nacionalidad del representante",
    "ONG_025": "profesion del representante",
    "ONG_026": "domicilio del representante",
    "ONG_027": "telefono del representante",
    "ONG_028": "email del representante",
    "ONG_029": "numero/referencia del poder de representacion",
    "ONG_030": "fecha de nombramiento (YYYY-MM-DD)",
    "ONG_031": "fuente del texto analizado"
}
"""

SKILL_FILES = [
    'agente_contexto_eu_ong.md',
    'skill_ong_1_captura_fuente.md',
    'skill_ong_1_extraccion_estructurada.md',
    'skill_ong_2_curaduria_formulario.md',
    'skill_ong_2_validacion_formulario.md',
    'skill_ong_3_curaduria_formulario.md',
    'skill_ong_3_validacion_formulario.md',
]


def _build_system_prompt() -> str:
    skills_dir = Path(__file__).resolve().parent / 'skills'
    fragments = []
    for filename in SKILL_FILES:
        path = skills_dir / filename
        if path.exists():
            fragments.append(path.read_text(encoding='utf-8').strip())
    if not fragments:
        return BASE_SYSTEM_PROMPT
    return (
        BASE_SYSTEM_PROMPT.strip()
        + "\n\nMARCO OPERATIVO DEL AGENTE:\n"
        + "\n\n".join(fragments)
    )


SYSTEM_PROMPT = _build_system_prompt()



class AgentDatosONG:
    """Agente A02: recopila datos institucionales de la ONG."""

    AGENT_ID = 'A03'
    AGENT_NAME = 'Datos ONG'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente responsable de recopilar los datos institucionales de la ONG ejecutora. Contiene nombre, mision, vision, experiencia, capacidad operativa, registro legal, equipo tecnico y trayectoria de la organizacion. Buscar cuando se necesite informacion sobre la capacidad institucional del solicitante o datos de la organizacion ejecutora."
    AGENT_ROLE_TAGS = ["datos ONG", "organizacion", "capacidad institucional", "experiencia", "mision", "equipo", "registro legal"]
    NARRATIVE_PLACEHOLDER = "{{ONG_INSTITUTIONAL_DATA}}"
    MEMORY_FILENAME = "datos_ong"

    def __init__(self, store):
        self.store = store
        self.ai = get_ai_service()

    # ── Métodos v2: memoria central enriquecida ──

    def save_results(self, project_id, result):
        """Guarda canonical_data en formato enriquecido con contexto semántico."""
        if not result.get('success') or not result.get('canonical_data'):
            return 0
        return self.store.save_enriched_batch(
            project_id,
            result['canonical_data'],
            K.METADATA,
            self.AGENT_ID,
            allowed_keys=K.ALL_KEYS,
        )

    def _resolve_inputs(self, project_id):
        """Resuelve inputs usando búsqueda semántica con fallback a código."""
        if not K.REQUIRES_SEMANTIC:
            return {}, []
        return self.store.resolve_semantic(project_id, K.REQUIRES_SEMANTIC)

    def get_questions(self):
        """Retorna la lista de preguntas para el usuario."""
        return [
            # --- Datos Institucionales ---
            {'field_key': 'nombre', 'label': 'Nombre completo de la ONG',
             'field_type': 'text', 'required': True,
             'help_text': 'Nombre legal completo de la organizacion',
             'placeholder': 'Ej: Fundacion para el Desarrollo Comunitario'},
            {'field_key': 'siglas', 'label': 'Siglas o acronimo',
             'field_type': 'text', 'required': False,
             'help_text': 'Acronimo o nombre corto de la organizacion',
             'placeholder': 'Ej: FUNDECO'},
            {'field_key': 'nit', 'label': 'NIT / Identificacion tributaria',
             'field_type': 'text', 'required': True,
             'help_text': 'Numero de identificacion tributaria',
             'placeholder': 'Ej: 1234567890'},
            {'field_key': 'tipo_entidad', 'label': 'Tipo de entidad',
             'field_type': 'text', 'required': True,
             'help_text': 'Tipo juridico: asociacion, fundacion, ONG, etc.',
             'placeholder': 'Ej: Fundacion sin fines de lucro'},
            {'field_key': 'fecha_constitucion', 'label': 'Fecha de constitucion',
             'field_type': 'text', 'required': False,
             'help_text': 'Fecha de constitucion legal (YYYY-MM-DD)',
             'placeholder': 'Ej: 2005-03-15'},
            {'field_key': 'personeria', 'label': 'Personeria juridica',
             'field_type': 'text', 'required': False,
             'help_text': 'Numero o referencia de la personeria juridica',
             'placeholder': 'Ej: Resolucion Prefectural 123/2005'},
            {'field_key': 'direccion', 'label': 'Direccion',
             'field_type': 'text', 'required': True,
             'help_text': 'Direccion fisica de la sede principal',
             'placeholder': 'Ej: Av. America 456, Zona Norte'},
            {'field_key': 'ciudad', 'label': 'Ciudad',
             'field_type': 'text', 'required': True,
             'help_text': 'Ciudad de la sede principal',
             'placeholder': 'Ej: Ciudad principal'},
            {'field_key': 'departamento', 'label': 'Departamento / Estado',
             'field_type': 'text', 'required': True,
             'help_text': 'Departamento o estado de la sede principal',
             'placeholder': 'Ej: Ciudad principal'},
            {'field_key': 'telefono', 'label': 'Telefono institucional',
             'field_type': 'text', 'required': False,
             'help_text': 'Telefono de la sede principal',
             'placeholder': 'Ej: +591-4-4567890'},
            {'field_key': 'email', 'label': 'Correo electronico institucional',
             'field_type': 'text', 'required': True,
             'help_text': 'Email oficial de la organizacion',
             'placeholder': 'Ej: info@fundeco.org'},
            {'field_key': 'web', 'label': 'Sitio web',
             'field_type': 'text', 'required': False,
             'help_text': 'URL del sitio web institucional',
             'placeholder': 'Ej: https://www.fundeco.org'},
            {'field_key': 'mision', 'label': 'Mision institucional',
             'field_type': 'textarea', 'required': True,
             'help_text': 'Declaracion de mision de la organizacion',
             'placeholder': ''},
            {'field_key': 'vision', 'label': 'Vision institucional',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Declaracion de vision de la organizacion',
             'placeholder': ''},
            {'field_key': 'areas', 'label': 'Areas de trabajo',
             'field_type': 'text', 'required': True,
             'help_text': 'Areas tematicas de trabajo (separadas por coma)',
             'placeholder': 'Ej: salud, educacion, medio ambiente'},
            {'field_key': 'ambito_geo', 'label': 'Ambito geografico',
             'field_type': 'text', 'required': False,
             'help_text': 'Ambito geografico de actuacion',
             'placeholder': 'Ej: Nacional, regional o multinacional'},
            {'field_key': 'experiencia', 'label': 'Experiencia relevante',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Resumen de experiencia en proyectos similares',
             'placeholder': ''},
            {'field_key': 'registro_vipfe', 'label': 'Registro VIPFE',
             'field_type': 'text', 'required': False,
             'help_text': 'Numero de registro nacional o sectorial, si aplica',
             'placeholder': ''},
            {'field_key': 'cuenta_bancaria', 'label': 'Cuenta bancaria institucional',
             'field_type': 'text', 'required': False,
             'help_text': 'Datos de la cuenta bancaria institucional',
             'placeholder': 'Ej: Banco Nacional, Cta. 12345678'},
            # --- Representante Legal ---
            {'field_key': 'rep_nombre', 'label': 'Nombre del representante legal',
             'field_type': 'text', 'required': True,
             'help_text': 'Nombre completo del representante legal',
             'placeholder': 'Ej: Juan Perez Garcia'},
            {'field_key': 'rep_cargo', 'label': 'Cargo del representante',
             'field_type': 'text', 'required': True,
             'help_text': 'Cargo que ocupa en la organizacion',
             'placeholder': 'Ej: Director Ejecutivo'},
            {'field_key': 'rep_ci', 'label': 'CI / DNI del representante',
             'field_type': 'text', 'required': True,
             'help_text': 'Numero de carnet de identidad o documento nacional',
             'placeholder': 'Ej: 1234567'},
            {'field_key': 'rep_ci_exp', 'label': 'CI expedido en',
             'field_type': 'text', 'required': False,
             'help_text': 'Lugar de expedicion del CI',
             'placeholder': 'Ej: Ciudad principal'},
            {'field_key': 'rep_nacionalidad', 'label': 'Nacionalidad',
             'field_type': 'text', 'required': False,
             'help_text': 'Nacionalidad del representante legal',
             'placeholder': 'Ej: Nacionalidad segun documento'},
            {'field_key': 'rep_profesion', 'label': 'Profesion',
             'field_type': 'text', 'required': False,
             'help_text': 'Profesion del representante legal',
             'placeholder': 'Ej: Ingeniero Agronomo'},
            {'field_key': 'rep_domicilio', 'label': 'Domicilio del representante',
             'field_type': 'text', 'required': False,
             'help_text': 'Domicilio del representante legal',
             'placeholder': ''},
            {'field_key': 'rep_telefono', 'label': 'Telefono del representante',
             'field_type': 'text', 'required': False,
             'help_text': 'Telefono personal/profesional del representante',
             'placeholder': ''},
            {'field_key': 'rep_email', 'label': 'Email del representante',
             'field_type': 'text', 'required': False,
             'help_text': 'Correo electronico del representante',
             'placeholder': ''},
            {'field_key': 'rep_poder', 'label': 'Poder de representacion',
             'field_type': 'text', 'required': False,
             'help_text': 'Numero o referencia del poder notarial de representacion',
             'placeholder': 'Ej: Poder No. 456/2020, Notaria 5ta'},
            {'field_key': 'rep_fecha_nomb', 'label': 'Fecha de nombramiento',
             'field_type': 'text', 'required': False,
             'help_text': 'Fecha de nombramiento del representante (YYYY-MM-DD)',
             'placeholder': 'Ej: 2020-01-15'},
            # --- Texto institucional ---
            {'field_key': 'texto_institucional', 'label': 'Texto institucional',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Pegue texto institucional (estatutos, memoria, web) '
                          'para extraccion automatica con IA',
             'placeholder': 'Pegue el texto institucional aqui...'},
        ]

    # Mapping from field_key to canonical key
    FIELD_MAP = {
        'nombre': K.ONG_NOMBRE,
        'siglas': K.ONG_SIGLAS,
        'nit': K.ONG_NIT,
        'tipo_entidad': K.ONG_TIPO_ENTIDAD,
        'fecha_constitucion': K.ONG_FECHA_CONST,
        'personeria': K.ONG_PERSONERIA,
        'direccion': K.ONG_DIRECCION,
        'ciudad': K.ONG_CIUDAD,
        'departamento': K.ONG_DEPARTAMENTO,
        'telefono': K.ONG_TELEFONO,
        'email': K.ONG_EMAIL,
        'web': K.ONG_WEB,
        'mision': K.ONG_MISION,
        'vision': K.ONG_VISION,
        'areas': K.ONG_AREAS,
        'ambito_geo': K.ONG_AMBITO_GEO,
        'experiencia': K.ONG_EXPERIENCIA,
        'registro_vipfe': K.ONG_REGISTRO_VIPFE,
        'cuenta_bancaria': K.ONG_CUENTA_BANCARIA,
        'rep_nombre': K.ONG_REP_NOMBRE,
        'rep_cargo': K.ONG_REP_CARGO,
        'rep_ci': K.ONG_REP_CI,
        'rep_ci_exp': K.ONG_REP_CI_EXP,
        'rep_nacionalidad': K.ONG_REP_NACIONALIDAD,
        'rep_profesion': K.ONG_REP_PROFESION,
        'rep_domicilio': K.ONG_REP_DOMICILIO,
        'rep_telefono': K.ONG_REP_TELEFONO,
        'rep_email': K.ONG_REP_EMAIL,
        'rep_poder': K.ONG_REP_PODER,
        'rep_fecha_nomb': K.ONG_REP_FECHA_NOMB,
    }

    FIELD_KEY_ALIASES = {
        'areas_trabajo': 'areas',
        'sitio_web': 'web',
        'personeria_juridica': 'personeria',
        'rep_ci_expedido': 'rep_ci_exp',
        'nombre_completo': 'nombre',
        'correo': 'email',
        'telefono_institucional': 'telefono',
    }

    def validate(self, canonical_data):
        """Valida los datos canonicos producidos."""
        errors = []
        nombre = canonical_data.get(K.ONG_NOMBRE, '')
        if not nombre:
            errors.append('ONG_001: El nombre de la ONG es obligatorio')

        nit = canonical_data.get(K.ONG_NIT, '')
        if not nit:
            errors.append('ONG_003: El NIT es obligatorio')

        tipo = canonical_data.get(K.ONG_TIPO_ENTIDAD, '')
        if not tipo:
            errors.append('ONG_004: El tipo de entidad es obligatorio')

        direccion = canonical_data.get(K.ONG_DIRECCION, '')
        if not direccion:
            errors.append('ONG_007: La direccion es obligatoria')

        ciudad = canonical_data.get(K.ONG_CIUDAD, '')
        if not ciudad:
            errors.append('ONG_008: La ciudad es obligatoria')

        email = canonical_data.get(K.ONG_EMAIL, '')
        if not email:
            errors.append('ONG_011: El email institucional es obligatorio')
        elif '@' not in str(email):
            errors.append('ONG_011: El email institucional no tiene formato valido')

        mision = canonical_data.get(K.ONG_MISION, '')
        if not mision:
            errors.append('ONG_013: La mision institucional es obligatoria')

        areas = canonical_data.get(K.ONG_AREAS, '')
        if not areas:
            errors.append('ONG_015: Las areas de trabajo son obligatorias')

        rep_nombre = canonical_data.get(K.ONG_REP_NOMBRE, '')
        if not rep_nombre:
            errors.append('ONG_020: El nombre del representante legal es obligatorio')

        rep_cargo = canonical_data.get(K.ONG_REP_CARGO, '')
        if not rep_cargo:
            errors.append('ONG_021: El cargo del representante es obligatorio')

        rep_ci = canonical_data.get(K.ONG_REP_CI, '')
        if not rep_ci:
            errors.append('ONG_022: El CI del representante es obligatorio')

        return errors

    def is_ready(self, project_id):
        """A02 no requiere datos previos."""
        return True

    def get_missing_requirements(self, project_id):
        """A02 no tiene dependencias upstream."""
        return []

    def _map_manual_inputs(self, user_inputs):
        """Mapea inputs directos del usuario a claves canonicas."""
        canonical = {}
        for field_key, canon_key in self.FIELD_MAP.items():
            val = user_inputs.get(field_key)
            if val is None or val == '':
                continue
            # Areas como lista
            if canon_key == K.ONG_AREAS and isinstance(val, str):
                val = [s.strip() for s in val.split(',') if s.strip()]
            canonical[canon_key] = val
        return canonical

    def _extract_from_text(self, text):
        """Usa el LLM para extraer datos institucionales del texto."""
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': (
                'Analiza el siguiente texto institucional de una ONG y extrae '
                'todos los datos estructurados en formato JSON.\n\n'
                f'TEXTO INSTITUCIONAL:\n\n{text}'
            )},
        ]
        return self.ai.generate(messages, max_tokens=4000, temperature=0.1)

    def _parse_llm_response(self, content):
        """Parsea la respuesta JSON del LLM."""
        content = content.strip()
        json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', content, re.DOTALL)
        if json_match:
            content = json_match.group(1).strip()
        if not content.startswith('{'):
            brace_start = content.find('{')
            if brace_start >= 0:
                content = content[brace_start:]
        if content.startswith('{'):
            depth = 0
            for i, ch in enumerate(content):
                if ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        content = content[:i + 1]
                        break
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error('Error parseando JSON del LLM: %s', e)
            return {}

    def execute(self, project_id, user_inputs):
        """Ejecuta el agente: recopila datos de la ONG."""
        start_time = time.time()
        errors = []
        warnings = []
        tokens_used = 0
        latency_ms = 0

        # Normalizar aliases de field keys
        if user_inputs:
            normalized = {}
            for key, val in user_inputs.items():
                canonical_key = self.FIELD_KEY_ALIASES.get(key, key)
                normalized[canonical_key] = val
            user_inputs = normalized

        # 1. Mapear inputs directos
        canonical = self._map_manual_inputs(user_inputs)

        # 2. Si hay texto institucional, extraer con LLM
        inst_text = user_inputs.get('texto_institucional', '').strip()
        if inst_text:
            llm_result = self._extract_from_text(inst_text)
            tokens_used = llm_result.tokens_in + llm_result.tokens_out
            latency_ms = llm_result.latency_ms

            if llm_result.success:
                llm_data = self._parse_llm_response(llm_result.content)
                if llm_data:
                    for key, value in llm_data.items():
                        if key not in canonical or not canonical[key]:
                            if value is not None:
                                canonical[key] = value
                    if K.ONG_FUENTE_TEXTO not in canonical:
                        canonical[K.ONG_FUENTE_TEXTO] = 'Texto institucional pegado por el usuario'
                else:
                    warnings.append('No se pudo parsear la respuesta del LLM')
            else:
                errors.append(f'Error en LLM: {llm_result.error}')
                warnings.append('Los datos institucionales no fueron extraidos automaticamente')

        # 3. Validar
        validation_errors = self.validate(canonical)
        if validation_errors:
            errors.extend(validation_errors)

        total_ms = int((time.time() - start_time) * 1000)

        return {
            'success': len(errors) == 0,
            'canonical_data': canonical,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': tokens_used,
            'latency_ms': latency_ms or total_ms,
            'keys_produced': list(canonical.keys()),
            'keys_count': len(canonical),
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG con 3 bloques semanticos.

        Produce 3 bloques granulares para busqueda RAG precisa:
        - ONG_IDENTIDAD: datos legales, contacto, registros
        - ONG_PERFIL: mision, vision, areas, experiencia
        - ONG_REPRESENTANTE: datos del representante legal
        """
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # ── 3 bloques semanticos ──
        data_section = {}

        data_section['ONG_IDENTIDAD'] = {
            'tag': 'ong_identidad_legal',
            'descripcion': ('Identidad legal y datos de contacto de la ONG: razon '
                            'social, NIT, tipo de entidad, personeria juridica, '
                            'direccion, telefono, email, web'),
            'narrative_hint': ('Para caratula del documento, formularios de '
                               'elegibilidad y datos administrativos del solicitante. '
                               'Requerido por todos los financiadores.'),
            'valor': {
                'nombre': canonical.get(K.ONG_NOMBRE),
                'siglas': canonical.get(K.ONG_SIGLAS),
                'nit': canonical.get(K.ONG_NIT),
                'tipo_entidad': canonical.get(K.ONG_TIPO_ENTIDAD),
                'fecha_constitucion': canonical.get(K.ONG_FECHA_CONST),
                'personeria': canonical.get(K.ONG_PERSONERIA),
                'direccion': canonical.get(K.ONG_DIRECCION),
                'ciudad': canonical.get(K.ONG_CIUDAD),
                'departamento': canonical.get(K.ONG_DEPARTAMENTO),
                'telefono': canonical.get(K.ONG_TELEFONO),
                'email': canonical.get(K.ONG_EMAIL),
                'web': canonical.get(K.ONG_WEB),
                'registro_vipfe': canonical.get(K.ONG_REGISTRO_VIPFE),
                'cuenta_bancaria': canonical.get(K.ONG_CUENTA_BANCARIA),
            },
        }

        data_section['ONG_PERFIL'] = {
            'tag': 'ong_perfil_institucional',
            'descripcion': ('Perfil institucional de la ONG: mision, vision, areas '
                            'de trabajo, ambito geografico de operaciones y '
                            'experiencia acumulada'),
            'narrative_hint': ('Para seccion de capacidad institucional del documento. '
                               'Financiadores EU evaluan capacidad operativa (20% peso). '
                               'A20 redactor usa para describir al solicitante.'),
            'valor': {
                'mision': canonical.get(K.ONG_MISION),
                'vision': canonical.get(K.ONG_VISION),
                'areas_trabajo': canonical.get(K.ONG_AREAS),
                'ambito_geografico': canonical.get(K.ONG_AMBITO_GEO),
                'experiencia': canonical.get(K.ONG_EXPERIENCIA),
            },
        }

        data_section['ONG_REPRESENTANTE'] = {
            'tag': 'ong_representante_legal',
            'descripcion': ('Datos del representante legal de la ONG: nombre completo, '
                            'cargo, documento de identidad, poder notarial, datos de '
                            'contacto'),
            'narrative_hint': ('Para firma de contratos y formularios administrativos '
                               'del financiador. No se incluye en el documento '
                               'narrativo.'),
            'valor': {
                'rep_nombre': canonical.get(K.ONG_REP_NOMBRE),
                'rep_cargo': canonical.get(K.ONG_REP_CARGO),
                'rep_ci': canonical.get(K.ONG_REP_CI),
                'rep_ci_exp': canonical.get(K.ONG_REP_CI_EXP),
                'rep_nacionalidad': canonical.get(K.ONG_REP_NACIONALIDAD),
                'rep_profesion': canonical.get(K.ONG_REP_PROFESION),
                'rep_domicilio': canonical.get(K.ONG_REP_DOMICILIO),
                'rep_telefono': canonical.get(K.ONG_REP_TELEFONO),
                'rep_email': canonical.get(K.ONG_REP_EMAIL),
                'rep_poder': canonical.get(K.ONG_REP_PODER),
                'rep_fecha_nombramiento': canonical.get(K.ONG_REP_FECHA_NOMB),
            },
        }

        # ── Narrative summary ──
        nombre = canonical.get(K.ONG_NOMBRE, '')
        tipo = canonical.get(K.ONG_TIPO_ENTIDAD, '')
        mision = canonical.get(K.ONG_MISION, '')
        experiencia = canonical.get(K.ONG_EXPERIENCIA, '')
        areas = canonical.get(K.ONG_AREAS, '')
        ambito = canonical.get(K.ONG_AMBITO_GEO, '')

        summary_parts = []
        if nombre:
            summary_parts.append(f"{nombre} ({tipo})" if tipo else nombre)
        if mision:
            mision_short = mision[:120] + '...' if len(str(mision)) > 120 else mision
            summary_parts.append(f"Mision: {mision_short}")
        if experiencia:
            exp_short = experiencia[:100] + '...' if len(str(experiencia)) > 100 else experiencia
            summary_parts.append(f"Experiencia: {exp_short}")
        if areas:
            areas_str = ', '.join(areas) if isinstance(areas, list) else str(areas)
            summary_parts.append(f"Areas: {areas_str}")
        if ambito:
            summary_parts.append(f"Ambito: {ambito}")

        narrative_content = '. '.join(summary_parts) + '.' if summary_parts else 'Sin datos disponibles.'

        return {
            'agent_name': self.AGENT_NAME,
            'agent_description': self.AGENT_DESCRIPTION,
            'agent_role_tags': self.AGENT_ROLE_TAGS,
            'data': data_section,
            'for_narrative_agent': {
                'placeholder': self.NARRATIVE_PLACEHOLDER,
                'content': narrative_content,
            },
            'trazabilidad': {
                'timestamp': datetime.now().isoformat(),
                'status': 'completed' if result.get('success') else 'error',
                'confianza': 'alta' if result.get('success') and not result.get('warnings') else 'media',
                'limitaciones': '; '.join(result.get('warnings', [])) or 'Ninguna',
                'fuentes': [{'descripcion': f"Datos procesados por {self.AGENT_NAME}"}],
            },
        }
