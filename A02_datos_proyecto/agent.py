"""Agente A01: Datos del Proyecto + Convocatoria.

Recopila datos basicos del proyecto y extrae parametros
estructurados del texto de convocatoria usando LLM.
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
Eres un consultor experto en PCM (Project Cycle Management) con mas de 20 anios \
de experiencia formulando proyectos de cooperacion internacional para ONGs, \
agencias multilaterales, fundaciones, financiadores publicos y cooperacion bilateral.

Tu tarea es analizar el texto de una convocatoria de financiacion y extraer \
datos estructurados en formato JSON.

INSTRUCCIONES ESTRICTAS:
1. Lee el texto completo de la convocatoria proporcionada.
2. Extrae TODOS los campos solicitados. Si un dato no esta disponible en el texto, \
   usa null.
3. Los montos deben ser numericos (sin simbolos de moneda).
4. Los porcentajes deben ser numericos (ej: 80, no "80%").
5. Las duraciones deben estar en meses (numero entero).
6. Las fechas deben estar en formato YYYY-MM-DD o como texto descriptivo si no hay fecha exacta.
7. Para listas (sectores, acciones, criterios), usa arrays JSON.
8. Responde UNICAMENTE con el JSON, sin texto adicional.
9. CONV_007 es el monto MINIMO y CONV_008 es el monto MAXIMO de subvencion por proyecto en EUR. Nunca inviertas estos valores.
10. CONV_009 y CONV_010 son PORCENTAJES (0-100), NO montos en euros. CONV_009 es el porcentaje maximo del financiador, CONV_010 es el porcentaje minimo local.
11. CONV_009 + CONV_010 deben sumar aproximadamente 100.
12. CONV_011 es la duracion MINIMA y CONV_012 es la duracion MAXIMA en meses. CONV_011 debe ser menor o igual a CONV_012.

FORMATO DE RESPUESTA (JSON):
{
    "CONV_001": "referencia de la convocatoria",
    "CONV_002": "titulo completo de la convocatoria",
    "CONV_003": "nombre completo del financiador",
    "CONV_004": "programa o instrumento de financiacion",
    "CONV_005": "lote o componente especifico",
    "CONV_006": "fechas clave (apertura, cierre, etc.)",
    "CONV_007": 0,
    "CONV_008": 0,
    "CONV_009": 0,
    "CONV_010": 0,
    "CONV_011": 0,
    "CONV_012": 0,
    "CONV_013": ["sector1", "sector2"],
    "CONV_014": "zona geografica elegible",
    "CONV_015": "criterios de elegibilidad del solicitante",
    "CONV_016": ["accion elegible 1", "accion elegible 2"],
    "CONV_017": ["accion NO elegible 1"],
    "CONV_018": ["coste elegible 1", "coste elegible 2"],
    "CONV_019": ["coste NO elegible 1"],
    "CONV_020": ["criterio evaluacion 1 (peso%)", "criterio 2 (peso%)"],
    "CONV_021": "condiciones de ejecucion",
    "CONV_022": ["prioridad transversal 1", "prioridad 2"],
    "CONV_023": "requisitos de la propuesta (documentos, formatos)",
    "CONV_024": true/false,
    "CONV_025": "fuente del texto"
}
"""

SKILL_FILES = [
    'agente_contexto_eu_ong.md',
    'skill_eu_1_captura_fuente.md',
    'skill_eu_1_extraccion_estructurada.md',
    'skill_eu_2_curaduria_formulario.md',
    'skill_eu_2_validacion_formulario.md',
    'skill_eu_3_curaduria_formulario.md',
    'skill_eu_3_validacion_formulario.md',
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

MAX_RETRIES = 2

# ── Keywords regex para extracción focalizada por bloques ──

FINANCIAL_KEYWORDS = re.compile(
    r'(EUR|\bsubvenci|grant|minimum|maximum|m[ií]nim|m[aá]xim|'
    r'co-?financ|cofinanc|porcentaje|percentage|duraci[oó]n|duration|'
    r'meses|months|marco\s*l[oó]gico|logframe|logical\s*framework|'
    r'\b\d{2,3}[\.\,]\d{3}\b)',
    re.IGNORECASE
)

THEMATIC_KEYWORDS = re.compile(
    r'(sector|priorit|tem[aá]tic|elegib|no\s+elegib|coste|gasto|'
    r'transversal|g[eé]nero|ambiente|inclusi[oó]n|prioridad|'
    r'acci[oó]n\s+elegib|actividad\s+elegib|gender|environment|'
    r'cross-?cutting)',
    re.IGNORECASE
)

EVALUATION_KEYWORDS = re.compile(
    r'(elegibilidad|evaluaci[oó]n|criterio|puntuaci[oó]n|score|'
    r'requisito|propuesta|presentaci[oó]n|formato|idioma|condici[oó]n|'
    r'assessment|submission|application\s+form)',
    re.IGNORECASE
)

# ── Prompts focalizados por bloque ──

FINANCIAL_PROMPT = """\
Extrae UNICAMENTE los datos financieros y de duracion del texto de convocatoria.
Responde SOLO con JSON valido, sin texto adicional.

{
    "CONV_007": <monto MINIMO de subvencion en EUR (numero entero, sin simbolos)>,
    "CONV_008": <monto MAXIMO de subvencion en EUR (numero entero, sin simbolos)>,
    "CONV_009": <porcentaje MAXIMO que aporta el financiador (0-100)>,
    "CONV_010": <porcentaje MINIMO de aporte local (0-100)>,
    "CONV_011": <duracion MINIMA del proyecto en meses (entero)>,
    "CONV_012": <duracion MAXIMA del proyecto en meses (entero)>,
    "CONV_024": <true si se requiere Marco Logico, false si no>
}

REGLAS CRITICAS:
- CONV_007 SIEMPRE menor que CONV_008 (minimo < maximo)
- CONV_009 + CONV_010 deben sumar aproximadamente 100
- CONV_011 <= CONV_012
- Si dice "EUR 100.000" significa 100000 EUR (punto como separador de miles)
- Si un dato no aparece en el texto, usa null
"""

THEMATIC_PROMPT = """\
Extrae UNICAMENTE los datos tematicos y de elegibilidad del texto de convocatoria.
Responde SOLO con JSON valido, sin texto adicional.

{
    "CONV_013": ["sector prioritario 1", "sector prioritario 2"],
    "CONV_016": ["accion elegible 1", "accion elegible 2"],
    "CONV_017": ["accion NO elegible 1"],
    "CONV_018": ["coste elegible 1", "coste elegible 2"],
    "CONV_019": ["coste NO elegible 1"],
    "CONV_022": ["prioridad transversal 1 (ej: genero, ambiente)"]
}

REGLAS:
- Cada campo es una LISTA de strings
- Incluir TODOS los items mencionados, no resumir
- Si un dato no aparece, usa []
"""

EVALUATION_PROMPT = """\
Extrae UNICAMENTE los criterios de evaluacion, elegibilidad y requisitos formales.
Responde SOLO con JSON valido, sin texto adicional.

{
    "CONV_015": "criterios de elegibilidad del solicitante (tipo organizacion, nacionalidad, experiencia)",
    "CONV_020": ["criterio de evaluacion 1 (peso%)", "criterio 2 (peso%)"],
    "CONV_021": "condiciones especiales de ejecucion",
    "CONV_023": "requisitos formales (documentos, formatos, idiomas, paginas)"
}

REGLAS:
- CONV_020 es una LISTA de criterios con sus pesos porcentuales
- CONV_015, CONV_021, CONV_023 son textos descriptivos
- Si un dato no aparece, usa null o []
"""

GENERAL_PROMPT = """\
Extrae los datos de identificacion de la convocatoria.
Responde SOLO con JSON valido, sin texto adicional.

{{
    "CONV_001": "codigo de referencia de la convocatoria",
    "CONV_002": "titulo completo de la convocatoria",
    "CONV_003": "nombre completo del organismo financiador",
    "CONV_004": "programa o instrumento de financiacion",
    "CONV_005": "lote o componente especifico",
    "CONV_006": "fechas clave (apertura, cierre)",
    "CONV_014": "zona geografica elegible"
}}

Si un dato no aparece, usa null.
"""



class AgentDatosProyecto:
    """Agente A01: recopila datos del proyecto y extrae datos de convocatoria."""

    AGENT_ID = 'A02'
    AGENT_NAME = 'Datos del Proyecto'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente responsable de recopilar los datos basicos del proyecto y extraer parametros estructurados de la convocatoria de financiamiento. Contiene nombre del proyecto, financiador, presupuesto, duracion, pais, sector, y todos los parametros de la convocatoria (montos, plazos, elegibilidad, criterios de evaluacion). Buscar este agente cuando se necesite informacion sobre los datos fundamentales del proyecto o las reglas de la convocatoria."
    AGENT_ROLE_TAGS = ["datos del proyecto", "convocatoria", "financiador", "presupuesto", "duracion", "pais", "elegibilidad", "criterios evaluacion"]
    NARRATIVE_PLACEHOLDER = "{{PROJECT_AND_CALL_DATA}}"
    MEMORY_FILENAME = "datos_proyecto_convocatoria"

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
            # --- Datos del Proyecto (10) ---
            {
                'field_key': 'nombre_proyecto',
                'label': 'Nombre del proyecto',
                'field_type': 'text',
                'required': True,
                'help_text': 'Nombre descriptivo del proyecto (min 10 caracteres)',
                'placeholder': 'Ej: Fortalecimiento de capacidades productivas...',
                'maps_to': K.PROY_NOMBRE,
            },
            {
                'field_key': 'financiador',
                'label': 'Financiador principal',
                'field_type': 'text',
                'required': True,
                'help_text': 'Nombre del financiador o donante principal',
                'placeholder': 'Ej: Fondo de Cooperacion Internacional',
                'maps_to': K.PROY_FINANCIADOR,
            },
            {
                'field_key': 'presupuesto_max',
                'label': 'Presupuesto maximo (moneda del financiador)',
                'field_type': 'number',
                'required': True,
                'help_text': 'Monto maximo segun la moneda del financiador',
                'placeholder': 'Ej: 500000',
                'maps_to': K.PROY_PRESUPUESTO_MAX,
            },
            {
                'field_key': 'duracion',
                'label': 'Duracion estimada (meses)',
                'field_type': 'number',
                'required': True,
                'help_text': 'Duracion del proyecto en meses',
                'placeholder': 'Ej: 36',
                'maps_to': K.PROY_DURACION,
            },
            {
                'field_key': 'pais',
                'label': 'Pais de ejecucion',
                'field_type': 'text',
                'required': True,
                'help_text': 'Pais principal donde se ejecutara el proyecto',
                'placeholder': 'Ej: Peru',
                'maps_to': K.PROY_PAIS,
            },
            {
                'field_key': 'region',
                'label': 'Region o departamento',
                'field_type': 'text',
                'required': True,
                'help_text': 'Region, departamento o estado principal',
                'placeholder': 'Ej: Region o provincia principal',
                'maps_to': K.PROY_REGION,
            },
            {
                'field_key': 'sector',
                'label': 'Sector tematico',
                'field_type': 'text',
                'required': True,
                'help_text': 'Sector principal del proyecto (salud, educacion, WASH, seguridad alimentaria, etc.)',
                'placeholder': 'Ej: Seguridad alimentaria',
                'maps_to': K.PROY_SECTOR,
            },
            {
                'field_key': 'ods',
                'label': 'ODS principal',
                'field_type': 'text',
                'required': False,
                'help_text': 'Objetivo de Desarrollo Sostenible principal (1-17)',
                'placeholder': 'Ej: ODS 2 - Hambre Cero',
                'maps_to': K.PROY_ODS,
            },
            {
                'field_key': 'moneda_local',
                'label': 'Moneda local',
                'field_type': 'text',
                'required': False,
                'help_text': 'Moneda local del pais de ejecucion',
                'placeholder': 'Ej: PEN, COP, BOB, GTQ',
                'maps_to': K.PROY_MONEDA_LOCAL,
            },
            {
                'field_key': 'tipo_cambio',
                'label': 'Tipo de cambio (1 unidad de moneda financiador = X moneda local)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Tipo de cambio aproximado entre la moneda del financiador y la moneda local',
                'placeholder': 'Ej: 7.5',
                'maps_to': K.PROY_TIPO_CAMBIO,
            },
            # --- Texto de convocatoria ---
            {
                'field_key': 'texto_convocatoria',
                'label': 'Texto de la convocatoria',
                'field_type': 'textarea',
                'required': False,
                'help_text': 'Pegue aqui el texto completo de la convocatoria. '
                             'El agente extraera automaticamente los parametros.',
                'placeholder': 'Pegue el texto de la convocatoria aqui...',
                'maps_to': None,
            },
            # --- Datos manuales de convocatoria (si no hay texto) ---
            {
                'field_key': 'conv_referencia',
                'label': 'Referencia de la convocatoria',
                'field_type': 'text',
                'required': False,
                'help_text': 'Codigo de referencia de la convocatoria',
                'placeholder': 'Ej: REF-2026-001',
                'maps_to': K.CONV_REFERENCIA,
            },
            {
                'field_key': 'conv_titulo',
                'label': 'Titulo de la convocatoria',
                'field_type': 'text',
                'required': False,
                'help_text': 'Titulo oficial de la convocatoria',
                'placeholder': '',
                'maps_to': K.CONV_TITULO,
            },
            {
                'field_key': 'conv_subvencion_min',
                'label': 'Subvencion minima (moneda del financiador)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Monto minimo de subvencion',
                'placeholder': 'Ej: 200000',
                'maps_to': K.CONV_SUBVENCION_MIN,
            },
            {
                'field_key': 'conv_subvencion_max',
                'label': 'Subvencion maxima (moneda del financiador)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Monto maximo de subvencion',
                'placeholder': 'Ej: 750000',
                'maps_to': K.CONV_SUBVENCION_MAX,
            },
            {
                'field_key': 'conv_cofin_eu_pct',
                'label': 'Cofinanciacion del financiador (%)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Porcentaje maximo de cofinanciacion del financiador',
                'placeholder': 'Ej: 80',
                'maps_to': K.CONV_COFIN_EU_PCT,
            },
            {
                'field_key': 'conv_cofin_local_pct',
                'label': 'Cofinanciacion local (%)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Porcentaje minimo de cofinanciacion local requerido',
                'placeholder': 'Ej: 20',
                'maps_to': K.CONV_COFIN_LOCAL_PCT,
            },
            {
                'field_key': 'conv_duracion_min',
                'label': 'Duracion minima (meses)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Duracion minima permitida',
                'placeholder': 'Ej: 24',
                'maps_to': K.CONV_DURACION_MIN,
            },
            {
                'field_key': 'conv_duracion_max',
                'label': 'Duracion maxima (meses)',
                'field_type': 'number',
                'required': False,
                'help_text': 'Duracion maxima permitida',
                'placeholder': 'Ej: 48',
                'maps_to': K.CONV_DURACION_MAX,
            },
            {
                'field_key': 'conv_sectores',
                'label': 'Sectores prioritarios',
                'field_type': 'text',
                'required': False,
                'help_text': 'Sectores prioritarios (separados por coma)',
                'placeholder': 'Ej: salud, educacion, agua',
                'maps_to': K.CONV_SECTORES_PRIORITARIOS,
            },
            {
                'field_key': 'conv_zona_geo',
                'label': 'Zona geografica elegible',
                'field_type': 'text',
                'required': False,
                'help_text': 'Zona geografica elegible para la convocatoria',
                'placeholder': 'Ej: America Latina',
                'maps_to': K.CONV_ZONA_GEOGRAFICA,
            },
            {
                'field_key': 'conv_elegibilidad',
                'label': 'Criterios de elegibilidad',
                'field_type': 'textarea',
                'required': False,
                'help_text': 'Quien puede solicitar: tipo de organizacion, nacionalidad, etc.',
                'placeholder': '',
                'maps_to': K.CONV_ELEGIBILIDAD,
            },
            {
                'field_key': 'conv_acciones_elegibles',
                'label': 'Acciones elegibles',
                'field_type': 'textarea',
                'required': False,
                'help_text': 'Tipos de acciones que pueden financiarse',
                'placeholder': '',
                'maps_to': K.CONV_ACCIONES_ELEGIBLES,
            },
            {
                'field_key': 'conv_ml_requerido',
                'label': 'Se requiere Marco Logico?',
                'field_type': 'boolean',
                'required': False,
                'help_text': 'La convocatoria exige Marco Logico? (si/no)',
                'placeholder': 'si',
                'maps_to': K.CONV_ML_REQUERIDO,
            },
            {
                'field_key': 'conv_fuente',
                'label': 'Fuente del texto de convocatoria',
                'field_type': 'text',
                'required': False,
                'help_text': 'URL o referencia de donde se obtuvo el texto',
                'placeholder': 'Ej: https://sitio-del-financiador.org/convocatoria',
                'maps_to': K.CONV_FUENTE_TEXTO,
            },
        ]

    def validate(self, canonical_data):
        """Valida los datos canonicos producidos."""
        errors = []
        nombre = canonical_data.get(K.PROY_NOMBRE, '')
        if not nombre or len(str(nombre)) < 10:
            errors.append('PROY_001: El nombre del proyecto debe tener al menos 10 caracteres')

        presupuesto = canonical_data.get(K.PROY_PRESUPUESTO_MAX)
        if presupuesto is not None:
            try:
                if float(presupuesto) <= 0:
                    errors.append('PROY_003: El presupuesto debe ser mayor a 0')
            except (ValueError, TypeError):
                errors.append('PROY_003: El presupuesto debe ser un numero valido')

        duracion = canonical_data.get(K.PROY_DURACION)
        if duracion is not None:
            try:
                if int(duracion) <= 0:
                    errors.append('PROY_004: La duracion debe ser mayor a 0 meses')
            except (ValueError, TypeError):
                errors.append('PROY_004: La duracion debe ser un numero entero')

        pais = canonical_data.get(K.PROY_PAIS, '')
        if not pais:
            errors.append('PROY_005: El pais de ejecucion es obligatorio')

        region = canonical_data.get(K.PROY_REGION, '')
        if not region:
            errors.append('PROY_006: La region o departamento es obligatorio')

        sector = canonical_data.get(K.PROY_SECTOR, '')
        if not sector:
            errors.append('PROY_007: El sector tematico es obligatorio')

        financiador = canonical_data.get(K.PROY_FINANCIADOR, '')
        if not financiador:
            errors.append('PROY_002: El financiador es obligatorio')

        # Validar coherencia subvencion min/max
        sub_min = canonical_data.get(K.CONV_SUBVENCION_MIN)
        sub_max = canonical_data.get(K.CONV_SUBVENCION_MAX)
        if sub_min is not None and sub_max is not None:
            try:
                if float(sub_min) > float(sub_max):
                    errors.append('CONV_007/008: La subvencion minima no puede ser mayor que la maxima')
            except (ValueError, TypeError):
                pass

        # Validar coherencia duracion min/max
        dur_min = canonical_data.get(K.CONV_DURACION_MIN)
        dur_max = canonical_data.get(K.CONV_DURACION_MAX)
        if dur_min is not None and dur_max is not None:
            try:
                if int(dur_min) > int(dur_max):
                    errors.append('CONV_011/012: La duracion minima no puede ser mayor que la maxima')
            except (ValueError, TypeError):
                pass

        # ── Validaciones cruzadas ──

        # C1. PROY_003 dentro del rango CONV_007..CONV_008
        if presupuesto is not None and sub_min is not None and sub_max is not None:
            try:
                p = float(presupuesto)
                lo = float(sub_min)
                hi = float(sub_max)
                if p < lo:
                    errors.append(
                        f'PROY_003 vs CONV_007: Presupuesto ({p:,.0f}) menor que '
                        f'subvencion minima ({lo:,.0f})'
                    )
                if p > hi:
                    errors.append(
                        f'PROY_003 vs CONV_008: Presupuesto ({p:,.0f}) mayor que '
                        f'subvencion maxima ({hi:,.0f})'
                    )
            except (ValueError, TypeError):
                pass

        # C2. PROY_004 dentro de CONV_011..CONV_012
        if duracion is not None and dur_min is not None and dur_max is not None:
            try:
                d = int(duracion)
                dlo = int(dur_min)
                dhi = int(dur_max)
                if d < dlo:
                    errors.append(
                        f'PROY_004 vs CONV_011: Duracion ({d} meses) menor que '
                        f'duracion minima permitida ({dlo} meses)'
                    )
                if d > dhi:
                    errors.append(
                        f'PROY_004 vs CONV_012: Duracion ({d} meses) mayor que '
                        f'duracion maxima permitida ({dhi} meses)'
                    )
            except (ValueError, TypeError):
                pass

        # C3. CONV_009 + CONV_010 ≈ 100%
        cofin_eu = canonical_data.get(K.CONV_COFIN_EU_PCT)
        cofin_local = canonical_data.get(K.CONV_COFIN_LOCAL_PCT)
        if cofin_eu is not None and cofin_local is not None:
            try:
                total_pct = float(cofin_eu) + float(cofin_local)
                if abs(total_pct - 100) > 5:
                    errors.append(
                        f'CONV_009+CONV_010: Los porcentajes suman {total_pct}%, '
                        f'deberian sumar ~100%'
                    )
            except (ValueError, TypeError):
                pass

        # C4. CONV_024 vs CONV_021 coherencia
        ml_requerido = canonical_data.get(K.CONV_ML_REQUERIDO)
        condiciones = str(canonical_data.get(K.CONV_CONDICIONES_EJECUCION, ''))
        cond_lower = condiciones.lower()
        ml_mentioned = 'marco' in cond_lower or 'logframe' in cond_lower
        if ml_requerido is False and ml_mentioned:
            # CONV_021 dice "marco logico" pero CONV_024 dice false → corregir
            logger.warning('CONV_024=false contradice CONV_021 que menciona marco logico')

        # C5. Sanity check de montos
        for key_label, key in [('CONV_007', K.CONV_SUBVENCION_MIN),
                                ('CONV_008', K.CONV_SUBVENCION_MAX),
                                ('PROY_003', K.PROY_PRESUPUESTO_MAX)]:
            val = canonical_data.get(key)
            if val is not None:
                try:
                    v = float(val)
                    if 0 < v < 1000:
                        errors.append(
                            f'{key_label}: Valor {v:,.0f} parece muy bajo para EUR '
                            f'(posible confusion miles/unidades)'
                        )
                    if v > 50_000_000:
                        errors.append(
                            f'{key_label}: Valor {v:,.0f} parece excesivamente alto '
                            f'(>50M EUR, verificar)'
                        )
                except (ValueError, TypeError):
                    pass

        return errors

    def is_ready(self, project_id):
        """A01 no requiere datos previos, siempre esta listo."""
        return True

    def get_missing_requirements(self, project_id):
        """A01 no tiene dependencias upstream."""
        return []

    def _map_manual_inputs(self, user_inputs):
        """Mapea inputs del usuario a claves canonicas (datos directos, sin LLM)."""
        canonical = {}
        questions = self.get_questions()
        for q in questions:
            maps_to = q.get('maps_to')
            if not maps_to:
                continue
            val = user_inputs.get(q['field_key'])
            if val is None or val == '':
                continue
            # Conversion de tipos
            if q['field_type'] == 'number':
                try:
                    val = float(val) if '.' in str(val) else int(val)
                except (ValueError, TypeError):
                    pass
            elif q['field_type'] == 'boolean':
                val = str(val).lower() in ('si', 'yes', 'true', '1', 's')
            # Sectores como lista
            if maps_to == K.CONV_SECTORES_PRIORITARIOS and isinstance(val, str):
                val = [s.strip() for s in val.split(',') if s.strip()]
            canonical[maps_to] = val
        return canonical

    # ── Extracción focalizada por bloques ──

    def _find_relevant_chunks(self, text, keywords_regex, context_lines=3):
        """Extrae párrafos relevantes del texto usando regex de keywords.

        Incluye context_lines lineas antes y despues de cada match.
        Retorna texto concatenado o '' si no hay matches.
        """
        lines = text.split('\n')
        matched_indices = set()
        for i, line in enumerate(lines):
            if keywords_regex.search(line):
                for j in range(max(0, i - context_lines),
                               min(len(lines), i + context_lines + 1)):
                    matched_indices.add(j)

        if not matched_indices:
            logger.warning('No se encontraron chunks para %s', keywords_regex.pattern[:40])
            return ''

        sorted_indices = sorted(matched_indices)
        chunks = [lines[i] for i in sorted_indices]
        result = '\n'.join(chunks)
        logger.info('Chunks extraidos: %d lineas de %d totales (%d chars)',
                     len(chunks), len(lines), len(result))
        return result

    def _call_llm_with_retry(self, system_prompt, user_text, max_tokens=2000):
        """Llama al LLM con retry y feedback en caso de error.

        Sigue el patron de MAX_RETRIES de A08.
        """
        last_error = ''
        for attempt in range(1, MAX_RETRIES + 1):
            user_msg = user_text
            if last_error:
                user_msg = (
                    f'CORRECCION (intento {attempt}): {last_error}\n\n'
                    f'{user_text}'
                )

            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_msg},
            ]

            result = self.ai.generate(messages, max_tokens=max_tokens,
                                      temperature=0.1)
            if not result.success:
                last_error = f'Error LLM: {result.error}'
                logger.warning('Intento %d/%d fallo: %s', attempt, MAX_RETRIES,
                               result.error)
                continue

            parsed = self._parse_llm_response(result.content)
            if not parsed:
                last_error = ('Tu respuesta no era JSON valido. '
                              'Responde UNICAMENTE con JSON puro, sin markdown.')
                logger.warning('Intento %d/%d: JSON invalido', attempt, MAX_RETRIES)
                continue

            return parsed, result.tokens_in + result.tokens_out

        logger.error('Todos los intentos fallaron. Ultimo error: %s', last_error)
        return {}, 0

    def _extract_focused_blocks(self, call_text):
        """Extraccion en 4 bloques focalizados del texto de convocatoria.

        Cada bloque busca SOLO los parrafos relevantes y extrae
        SOLO los campos de ese bloque. Esto evita que el LLM pierda
        informacion en textos largos (>20K tokens).

        Returns:
            (merged_data: dict, total_tokens: int, warnings: list)
        """
        merged = {}
        total_tokens = 0
        warnings = []

        # ── Block 1: Financiero (CONV_007-012, CONV_024) ──
        chunks = self._find_relevant_chunks(call_text, FINANCIAL_KEYWORDS)
        if chunks:
            data, tokens = self._call_llm_with_retry(
                FINANCIAL_PROMPT,
                f'TEXTO RELEVANTE DE LA CONVOCATORIA:\n\n{chunks}',
                max_tokens=500)
            total_tokens += tokens
            if data:
                merged.update(data)
                logger.info('Block financiero: %s', {k: v for k, v in data.items()
                            if k.startswith('CONV_0')})
            else:
                warnings.append('Block financiero: no se pudieron extraer datos')
        else:
            warnings.append('Block financiero: no se encontraron parrafos relevantes')

        # ── Block 2: Tematico (CONV_013, 016-019, 022) ──
        chunks = self._find_relevant_chunks(call_text, THEMATIC_KEYWORDS)
        if chunks:
            data, tokens = self._call_llm_with_retry(
                THEMATIC_PROMPT,
                f'TEXTO RELEVANTE DE LA CONVOCATORIA:\n\n{chunks}',
                max_tokens=2000)
            total_tokens += tokens
            if data:
                merged.update(data)
            else:
                warnings.append('Block tematico: no se pudieron extraer datos')
        else:
            warnings.append('Block tematico: no se encontraron parrafos relevantes')

        # ── Block 3: Evaluacion (CONV_015, 020-021, 023) ──
        chunks = self._find_relevant_chunks(call_text, EVALUATION_KEYWORDS)
        if chunks:
            data, tokens = self._call_llm_with_retry(
                EVALUATION_PROMPT,
                f'TEXTO RELEVANTE DE LA CONVOCATORIA:\n\n{chunks}',
                max_tokens=2000)
            total_tokens += tokens
            if data:
                merged.update(data)
            else:
                warnings.append('Block evaluacion: no se pudieron extraer datos')

        # ── Block 4: General (CONV_001-006, 014) — primeros 15K chars ──
        general_keys = {'CONV_001', 'CONV_002', 'CONV_003', 'CONV_004',
                        'CONV_005', 'CONV_006', 'CONV_014'}
        missing = [k for k in general_keys if k not in merged]
        if missing:
            data, tokens = self._call_llm_with_retry(
                GENERAL_PROMPT,
                f'TEXTO DE LA CONVOCATORIA (inicio):\n\n{call_text[:15000]}',
                max_tokens=1500)
            total_tokens += tokens
            if data:
                for k, v in data.items():
                    if k not in merged:
                        merged[k] = v

        return merged, total_tokens, warnings

    def _parse_llm_response(self, content):
        """Parsea la respuesta JSON del LLM con fallback robusto."""
        content = content.strip()
        # Buscar bloque JSON en markdown
        json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', content, re.DOTALL)
        if json_match:
            content = json_match.group(1).strip()
        # Buscar objeto JSON directo
        if not content.startswith('{'):
            brace_start = content.find('{')
            if brace_start >= 0:
                content = content[brace_start:]
        # Encontrar el cierre del JSON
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

        # Limpiar artefactos comunes del LLM
        content = re.sub(r',\s*}', '}', content)
        content = re.sub(r',\s*]', ']', content)

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error('Error parseando JSON del LLM: %s', e)
            # Fallback: extraer pares clave-valor con regex
            fallback = {}
            for match in re.finditer(
                    r'"(CONV_\d{3}|PROY_\d{3})"\s*:\s*(\d+(?:\.\d+)?)',
                    content):
                key, val = match.group(1), match.group(2)
                fallback[key] = float(val) if '.' in val else int(val)
            if fallback:
                logger.warning('Fallback regex extrajo %d claves: %s',
                               len(fallback), list(fallback.keys()))
                return fallback
            return {}

    def execute(self, project_id, user_inputs, auto_save=False):
        """Ejecuta el agente: recopila datos y extrae de convocatoria.

        Args:
            project_id: ID del proyecto
            user_inputs: Dict con inputs del usuario
            auto_save: Si True, persiste resultados automaticamente en formato
                       v2 enriquecido (hace al agente autonomo sin depender
                       de que run.py llame save_results)
        """
        start_time = time.time()
        errors = []
        warnings = []
        tokens_used = 0
        latency_ms = 0

        # 1. Mapear inputs directos del usuario
        canonical = self._map_manual_inputs(user_inputs)

        # Buscar datos upstream via RAG 2 capas
        semantic_data, semantic_missing = self._resolve_inputs(project_id)
        if semantic_data:
            for key, val in semantic_data.items():
                if key not in canonical or not canonical[key]:
                    canonical[key] = val

        # 2. Si hay texto de convocatoria, extraer con LLM en bloques focalizados
        call_text = user_inputs.get('texto_convocatoria', '').strip()
        if call_text:
            logger.info('Texto de convocatoria: %d chars (~%d tokens)',
                        len(call_text), len(call_text) // 4)

            llm_data, tokens_used, extract_warnings = \
                self._extract_focused_blocks(call_text)
            warnings.extend(extract_warnings)

            if llm_data:
                # Post-procesamiento portable
                try:
                    from shared.sanitizer import sanitize
                    llm_data, sanitize_warns = sanitize(llm_data, K.METADATA)
                    warnings.extend(sanitize_warns)
                except ImportError:
                    pass  # Agente portable: funciona sin shared/
                # Los datos del LLM complementan (no sobreescriben) los manuales
                for key, value in llm_data.items():
                    if key not in canonical or not canonical[key]:
                        if value is not None:
                            canonical[key] = value
                # Guardar la fuente del texto
                if K.CONV_FUENTE_TEXTO not in canonical:
                    canonical[K.CONV_FUENTE_TEXTO] = 'Texto pegado por el usuario'
            else:
                warnings.append('No se pudieron extraer datos de la convocatoria')

        # 2b. Derivar PROY_003 desde CONV_008 si el usuario no lo proporciono
        if not canonical.get(K.PROY_PRESUPUESTO_MAX):
            conv_max = canonical.get(K.CONV_SUBVENCION_MAX)
            if conv_max is not None:
                try:
                    canonical[K.PROY_PRESUPUESTO_MAX] = float(conv_max)
                    warnings.append(
                        f'PROY_003 derivado de CONV_008 ({conv_max}). '
                        f'Revise si el presupuesto difiere de la subvencion maxima.'
                    )
                except (ValueError, TypeError):
                    pass

        # 3. Validar
        validation_errors = self.validate(canonical)
        if validation_errors:
            errors.extend(validation_errors)

        total_ms = int((time.time() - start_time) * 1000)

        result = {
            'success': len(errors) == 0,
            'canonical_data': canonical,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': tokens_used,
            'latency_ms': latency_ms or total_ms,
            'keys_produced': list(canonical.keys()),
            'keys_count': len(canonical),
        }

        # Auto-persistencia: guarda en formato v2 enriquecido sin depender de run.py
        if auto_save and result['success']:
            saved = self.save_results(project_id, result)
            logger.info('Auto-save: %d claves guardadas para proyecto %s', saved, project_id)

        return result

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG de 2 niveles con bloques granulares.

        Produce 6 bloques semanticos con descriptores ricos para que agentes
        downstream encuentren exactamente lo que necesitan via RAG:
        - DATOS_PROYECTO: nombre, financiador, presupuesto, duracion, pais
        - CONVOCATORIA_FINANCIERO: montos, cofinanciamiento, duracion permitida
        - CONVOCATORIA_TEMATICA: sectores prioritarios, acciones, prioridades
        - CONVOCATORIA_COSTES: costes elegibles y no elegibles
        - CONVOCATORIA_EVALUACION: criterios, elegibilidad, requisitos
        - CONVOCATORIA_IDENTIDAD: referencia, titulo, fechas, zona
        """
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # ── 6 bloques semanticos ──
        data_section = {}

        data_section['DATOS_PROYECTO'] = {
            'tag': 'proyecto_datos_basicos',
            'descripcion': ('Datos basicos del proyecto: nombre, financiador, '
                            'presupuesto, duracion, pais, sector, ODS'),
            'narrative_hint': ('Usar en la seccion de datos generales, resumen '
                               'ejecutivo, y caratula del documento. Contiene nombre '
                               'oficial, financiador, techo presupuestario y duracion.'),
            'valor': {
                'nombre': canonical.get(K.PROY_NOMBRE),
                'financiador': canonical.get(K.PROY_FINANCIADOR),
                'presupuesto_max_eur': canonical.get(K.PROY_PRESUPUESTO_MAX),
                'duracion_meses': canonical.get(K.PROY_DURACION),
                'pais': canonical.get(K.PROY_PAIS),
                'region': canonical.get(K.PROY_REGION),
                'sector': canonical.get(K.PROY_SECTOR),
                'ods': canonical.get(K.PROY_ODS),
                'moneda_local': canonical.get(K.PROY_MONEDA_LOCAL),
                'tipo_cambio': canonical.get(K.PROY_TIPO_CAMBIO),
            },
        }

        data_section['CONVOCATORIA_FINANCIERO'] = {
            'tag': 'convocatoria_montos_cofinanciamiento',
            'descripcion': ('Parametros financieros de la convocatoria: subvencion '
                            'minima y maxima en EUR, porcentajes de cofinanciamiento '
                            'EU y local, duracion permitida'),
            'narrative_hint': ('Dato critico para presupuestacion (A11) y redaccion '
                               '(A20). Contiene el techo y piso financiero del '
                               'proyecto, y los porcentajes de cofinanciamiento que '
                               'determinan la estructura de ingresos.'),
            'valor': {
                'subvencion_min_eur': canonical.get(K.CONV_SUBVENCION_MIN),
                'subvencion_max_eur': canonical.get(K.CONV_SUBVENCION_MAX),
                'cofinanciamiento_eu_pct': canonical.get(K.CONV_COFIN_EU_PCT),
                'cofinanciamiento_local_pct': canonical.get(K.CONV_COFIN_LOCAL_PCT),
                'duracion_min_meses': canonical.get(K.CONV_DURACION_MIN),
                'duracion_max_meses': canonical.get(K.CONV_DURACION_MAX),
                'marco_logico_requerido': canonical.get(K.CONV_ML_REQUERIDO),
            },
        }

        data_section['CONVOCATORIA_TEMATICA'] = {
            'tag': 'convocatoria_sectores_prioridades',
            'descripcion': ('Orientacion tematica de la convocatoria: sectores '
                            'prioritarios, prioridades transversales (genero, '
                            'ambiente, inclusion), acciones elegibles y no elegibles'),
            'narrative_hint': ('Fundamental para A05 (arbol de problemas), A06 '
                               '(objetivos), A07 (estrategia), A08 (resultados) y '
                               'A17 (justificaciones). Los sectores prioritarios '
                               '(CONV_013) son campo gravitacional que orienta toda '
                               'la formulacion. Las prioridades transversales deben '
                               'reflejarse en la narrativa.'),
            'valor': {
                'sectores_prioritarios': canonical.get(K.CONV_SECTORES_PRIORITARIOS),
                'acciones_elegibles': canonical.get(K.CONV_ACCIONES_ELEGIBLES),
                'acciones_no_elegibles': canonical.get(K.CONV_ACCIONES_NO_ELEGIBLES),
                'prioridades_transversales': canonical.get(K.CONV_PRIORIDADES_TRANSV),
            },
        }

        data_section['CONVOCATORIA_COSTES'] = {
            'tag': 'convocatoria_costes_elegibles',
            'descripcion': ('Costes elegibles y no elegibles segun la convocatoria: '
                            'que gastos se pueden financiar y cuales estan excluidos'),
            'narrative_hint': ('Dato critico para A11 (presupuesto). El agente de '
                               'presupuestacion debe clasificar cada linea como '
                               'elegible o no elegible. Los costes no elegibles no '
                               'pueden incluirse en la solicitud de subvencion.'),
            'valor': {
                'costes_elegibles': canonical.get(K.CONV_COSTES_ELEGIBLES),
                'costes_no_elegibles': canonical.get(K.CONV_COSTES_NO_ELEGIBLES),
            },
        }

        data_section['CONVOCATORIA_EVALUACION'] = {
            'tag': 'convocatoria_evaluacion_requisitos',
            'descripcion': ('Criterios de evaluacion con pesos porcentuales, '
                            'elegibilidad del solicitante, condiciones de ejecucion, '
                            'y requisitos formales de la propuesta'),
            'narrative_hint': ('Usar para orientar la redaccion: maximizar puntuacion '
                               'en criterios de mayor peso. Las condiciones de '
                               'ejecucion deben reflejarse en el plan operativo. Los '
                               'requisitos formales determinan formato y estructura.'),
            'valor': {
                'criterios_evaluacion': canonical.get(K.CONV_CRITERIOS_EVAL),
                'elegibilidad_solicitante': canonical.get(K.CONV_ELEGIBILIDAD),
                'condiciones_ejecucion': canonical.get(K.CONV_CONDICIONES_EJECUCION),
                'requisitos_propuesta': canonical.get(K.CONV_REQUISITOS_PROPUESTA),
            },
        }

        data_section['CONVOCATORIA_IDENTIDAD'] = {
            'tag': 'convocatoria_referencia',
            'descripcion': ('Identificacion de la convocatoria: referencia, titulo, '
                            'financiador, programa, lote, fechas clave, zona '
                            'geografica, fuente del texto'),
            'narrative_hint': ('Datos de identificacion para la caratula y referencias '
                               'del documento. El titulo y referencia se citan '
                               'textualmente en la propuesta.'),
            'valor': {
                'referencia': canonical.get(K.CONV_REFERENCIA),
                'titulo': canonical.get(K.CONV_TITULO),
                'financiador_nombre': canonical.get(K.CONV_FINANCIADOR_FULL),
                'programa': canonical.get(K.CONV_PROGRAMA),
                'lote': canonical.get(K.CONV_LOTE),
                'fechas': canonical.get(K.CONV_FECHAS),
                'zona_geografica': canonical.get(K.CONV_ZONA_GEOGRAFICA),
                'fuente_texto': canonical.get(K.CONV_FUENTE_TEXTO),
            },
        }

        # ── Resumen narrativo enriquecido ──
        nombre = canonical.get(K.PROY_NOMBRE, '')
        financiador = canonical.get(K.PROY_FINANCIADOR, '')
        presupuesto = canonical.get(K.PROY_PRESUPUESTO_MAX, '')
        duracion = canonical.get(K.PROY_DURACION, '')
        pais = canonical.get(K.PROY_PAIS, '')
        region = canonical.get(K.PROY_REGION, '')
        sector = canonical.get(K.PROY_SECTOR, '')
        ods = canonical.get(K.PROY_ODS, '')
        sub_min = canonical.get(K.CONV_SUBVENCION_MIN, '')
        sub_max = canonical.get(K.CONV_SUBVENCION_MAX, '')
        cofin_eu = canonical.get(K.CONV_COFIN_EU_PCT, '')
        cofin_local = canonical.get(K.CONV_COFIN_LOCAL_PCT, '')
        sectores = canonical.get(K.CONV_SECTORES_PRIORITARIOS, [])
        transversales = canonical.get(K.CONV_PRIORIDADES_TRANSV, [])

        sectores_str = ', '.join(sectores) if isinstance(sectores, list) else str(sectores)
        transv_str = ', '.join(transversales) if isinstance(transversales, list) else str(transversales)

        narrative_content = (
            f"Proyecto: {nombre}. Financiador: {financiador}. "
            f"Presupuesto: {presupuesto} EUR "
            f"(rango convocatoria: {sub_min}-{sub_max} EUR). "
            f"Duracion: {duracion} meses. Pais: {pais}, {region}. "
            f"Sector: {sector}. ODS: {ods}. "
            f"Cofinanciamiento: EU {cofin_eu}%, local {cofin_local}%. "
            f"Sectores prioritarios: {sectores_str}. "
            f"Prioridades transversales: {transv_str}."
        )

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
                'fuentes': [{
                    'descripcion': (f"Datos procesados por {self.AGENT_NAME} con "
                                    f"extraccion focalizada en 4 bloques tematicos")
                }],
            },
        }
