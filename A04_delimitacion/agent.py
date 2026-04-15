"""Agente A03: Delimitacion.

Define el alcance geografico, la poblacion meta y refina el
enunciado del problema central siguiendo la regla C1 del PCM.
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
de experiencia formulando proyectos de cooperacion internacional. Tu especialidad \
es la formulacion de problemas centrales siguiendo la metodologia del Marco Logico.

Tu tarea es tomar la descripcion de un problema proporcionada por el usuario y \
refinarla en dos versiones:

1. PROBLEMA CORTO (Regla C1): Exactamente entre 25 y 40 palabras.
   - Debe describir una situacion negativa EXISTENTE, no la ausencia de una solucion.
   - NO debe contener verbos en infinitivo que impliquen solucion (implementar, \
     construir, capacitar, mejorar, fortalecer, etc.).
   - NO debe usar frases como "falta de", "ausencia de", "carencia de", \
     "inexistencia de", "no hay", "no existe" (estas describen ausencia de solucion, \
     no un problema real).
   - Debe mencionar la poblacion afectada y la zona geografica.
   - Debe ser una oracion completa con sujeto, verbo y predicado.
   - El verbo debe estar en presente indicativo describiendo la situacion actual.

2. PROBLEMA AMPLIADO: Entre 50 y 100 palabras.
   - Expande el problema corto con datos contextuales.
   - Incluye la magnitud o gravedad del problema.
   - Menciona la poblacion afectada con cifras si es posible.
   - Mantiene las mismas reglas: situacion negativa existente, sin verbos solucion.

PALABRAS PROHIBIDAS en el problema (regla C2):
implementar, construir, capacitar, dotar, instalar, crear, establecer, desarrollar, \
mejorar, fortalecer, ejecutar, realizar, falta de, ausencia de, carencia de, \
inexistencia de, no hay, no existe.

EJEMPLO CORRECTO:
"La poblacion productora del territorio priorizado enfrenta deterioro sostenido de sus medios de vida debido a limitaciones de productividad, acceso a servicios y vulnerabilidad ambiental en la zona de intervencion."

EJEMPLO INCORRECTO (usa "falta de"):
"Falta de capacitacion tecnica para los agricultores del municipio."

Responde UNICAMENTE con JSON:
{
    "DEL_014": "problema corto (25-40 palabras)",
    "DEL_015": "problema ampliado (50-100 palabras)",
    "word_count_short": 0,
    "word_count_long": 0,
    "prohibited_words_found": []
}
"""

SKILL_FILES = [
    'agente_fase0_delimitacion.md',
    'skill_f0_1_delimitacion_geografica.md',
    'skill_f0_1_alineacion_geografica.md',
    'skill_f0_2_definicion_poblacion.md',
    'skill_f0_2_alineacion_tematica.md',
    'skill_f0_3_refinamiento_problema.md',
    'skill_f0_3_expansion_contextual.md',
    'skill_f0_3_alineacion_problema.md',
    'skill_f0_4_paso_fenomeno_observable.md',
    'skill_f0_4_paso_variable_dependiente.md',
    'skill_f0_4_paso_unidad_medida.md',
    'skill_f0_4_paso_unidad_analisis.md',
    'skill_f0_4_paso_opciones_medicion.md',
    'skill_f0_4_paso_justificacion_variable.md',
    'skill_f0_4_cierre_operacionalizacion.md',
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



class AgentDelimitacion:
    """Agente A03: define alcance geografico, poblacion y problema central."""

    AGENT_ID = 'A04'
    AGENT_NAME = 'Delimitacion'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que delimita el alcance geografico del proyecto, define la poblacion beneficiaria (directos e indirectos) y refina el enunciado del problema central siguiendo las reglas C1 y C2 del PCM. Contiene pais, region, municipio, poblacion total, beneficiarios, porcentaje de mujeres y el problema central en version corta y ampliada. Buscar cuando se necesite la ubicacion del proyecto, datos de poblacion objetivo, o el enunciado del problema."
    AGENT_ROLE_TAGS = ["delimitacion geografica", "poblacion beneficiaria", "problema central", "beneficiarios directos", "zona de intervencion", "municipio", "PCM"]
    NARRATIVE_PLACEHOLDER = "{{GEOGRAPHIC_AND_PROBLEM_DELIMITATION}}"
    MEMORY_FILENAME = "delimitacion_geografica_problema"

    PROHIBITED_WORDS = [
        'implementar', 'construir', 'capacitar', 'dotar', 'instalar',
        'crear', 'establecer', 'desarrollar', 'mejorar', 'fortalecer',
        'ejecutar', 'realizar', 'falta de', 'ausencia de', 'carencia de',
        'inexistencia de', 'no hay', 'no existe',
    ]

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
            {'field_key': 'pais', 'label': 'Pais',
             'field_type': 'text', 'required': True,
             'help_text': 'Pais de ejecucion (puede tomarse de A01)',
             'placeholder': 'Ej: Pais de intervencion'},
            {'field_key': 'departamento', 'label': 'Departamento',
             'field_type': 'text', 'required': True,
             'help_text': 'Departamento o estado',
             'placeholder': 'Ej: Region o territorio focal'},
            {'field_key': 'provincia', 'label': 'Provincia',
             'field_type': 'text', 'required': False,
             'help_text': 'Provincia (si aplica)',
             'placeholder': 'Ej: Quillacollo'},
            {'field_key': 'municipio', 'label': 'Municipio',
             'field_type': 'text', 'required': True,
             'help_text': 'Municipio o distrito de intervencion',
             'placeholder': 'Ej: Tapacar'},
            {'field_key': 'zona', 'label': 'Zona o comunidades',
             'field_type': 'text', 'required': False,
             'help_text': 'Zona, barrio o comunidades especificas',
             'placeholder': 'Ej: Comunidades de la cuenca alta'},
            {'field_key': 'coordenadas', 'label': 'Coordenadas (lat, lon)',
             'field_type': 'text', 'required': False,
             'help_text': 'Coordenadas geograficas del area de intervencion',
             'placeholder': 'Ej: -17.4, -66.2'},
            {'field_key': 'poblacion', 'label': 'Poblacion total del area',
             'field_type': 'number', 'required': True,
             'help_text': 'Poblacion total del area de intervencion',
             'placeholder': 'Ej: 15000'},
            {'field_key': 'benef_directos', 'label': 'Beneficiarios directos',
             'field_type': 'number', 'required': True,
             'help_text': 'Numero de beneficiarios directos del proyecto',
             'placeholder': 'Ej: 3000'},
            {'field_key': 'benef_indirectos', 'label': 'Beneficiarios indirectos',
             'field_type': 'number', 'required': False,
             'help_text': 'Numero de beneficiarios indirectos',
             'placeholder': 'Ej: 10000'},
            {'field_key': 'pct_mujeres', 'label': 'Porcentaje de mujeres (%)',
             'field_type': 'number', 'required': False,
             'help_text': 'Porcentaje de mujeres entre beneficiarios directos',
             'placeholder': 'Ej: 55'},
            {'field_key': 'rango_edad', 'label': 'Rango de edad predominante',
             'field_type': 'text', 'required': False,
             'help_text': 'Rango de edad principal de los beneficiarios',
             'placeholder': 'Ej: 18-65 anios'},
            {'field_key': 'criterios', 'label': 'Criterios de seleccion de beneficiarios',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Criterios para seleccionar a los beneficiarios directos',
             'placeholder': 'Ej: Familias en situacion de pobreza, con parcelas menores a 2 ha'},
            {'field_key': 'problema_usuario', 'label': 'Descripcion del problema',
             'field_type': 'textarea', 'required': True,
             'help_text': 'Describa el problema central que el proyecto busca abordar. '
                          'El agente lo refinara segun las reglas del PCM.',
             'placeholder': 'Ej: Los agricultores de la zona tienen baja produccion...'},
        ]

    FIELD_MAP = {
        'pais': K.DEL_PAIS,
        'departamento': K.DEL_DEPARTAMENTO,
        'provincia': K.DEL_PROVINCIA,
        'municipio': K.DEL_MUNICIPIO,
        'zona': K.DEL_ZONA,
        'coordenadas': K.DEL_COORDENADAS,
        'poblacion': K.DEL_POBLACION,
        'benef_directos': K.DEL_BENEF_DIRECTOS,
        'benef_indirectos': K.DEL_BENEF_INDIRECTOS,
        'pct_mujeres': K.DEL_PCT_MUJERES,
        'rango_edad': K.DEL_RANGO_EDAD,
        'criterios': K.DEL_CRITERIOS,
        'problema_usuario': K.DEL_PROBLEMA_USUARIO,
    }

    def validate(self, canonical_data):
        """Valida los datos canonicos producidos."""
        errors = []

        pais = canonical_data.get(K.DEL_PAIS, '')
        if not pais:
            errors.append('DEL_001: El pais es obligatorio')

        depto = canonical_data.get(K.DEL_DEPARTAMENTO, '')
        if not depto:
            errors.append('DEL_002: El departamento es obligatorio')

        municipio = canonical_data.get(K.DEL_MUNICIPIO, '')
        if not municipio:
            errors.append('DEL_004: El municipio es obligatorio')

        poblacion = canonical_data.get(K.DEL_POBLACION)
        if poblacion is not None:
            try:
                if int(poblacion) <= 0:
                    errors.append('DEL_007: La poblacion debe ser mayor a 0')
            except (ValueError, TypeError):
                errors.append('DEL_007: La poblacion debe ser un numero')

        benef = canonical_data.get(K.DEL_BENEF_DIRECTOS)
        if benef is not None:
            try:
                if int(benef) <= 0:
                    errors.append('DEL_008: Los beneficiarios directos deben ser mayor a 0')
            except (ValueError, TypeError):
                errors.append('DEL_008: Los beneficiarios directos deben ser un numero')

        # Validar beneficiarios directos <= poblacion
        if poblacion is not None and benef is not None:
            try:
                if int(benef) > int(poblacion):
                    errors.append('DEL_008: Los beneficiarios directos no pueden superar la poblacion total')
            except (ValueError, TypeError):
                pass

        pct = canonical_data.get(K.DEL_PCT_MUJERES)
        if pct is not None:
            try:
                p = float(pct)
                if p < 0 or p > 100:
                    errors.append('DEL_010: El porcentaje de mujeres debe estar entre 0 y 100')
            except (ValueError, TypeError):
                errors.append('DEL_010: El porcentaje de mujeres debe ser un numero')

        # Validar problema corto (regla C1)
        prob_corto = canonical_data.get(K.DEL_PROBLEMA_CORTO, '')
        if prob_corto:
            word_count = len(str(prob_corto).split())
            if word_count < 25:
                errors.append(f'DEL_014: El problema corto tiene {word_count} palabras (minimo 25)')
            if word_count > 40:
                errors.append(f'DEL_014: El problema corto tiene {word_count} palabras (maximo 40)')
            # Validar palabras prohibidas
            prob_lower = str(prob_corto).lower()
            for word in self.PROHIBITED_WORDS:
                if word in prob_lower:
                    errors.append(f'DEL_014: Contiene palabra prohibida: "{word}"')

        # Validar problema ampliado
        prob_amp = canonical_data.get(K.DEL_PROBLEMA_AMPLIADO, '')
        if prob_amp:
            word_count = len(str(prob_amp).split())
            if word_count < 50:
                errors.append(f'DEL_015: El problema ampliado tiene {word_count} palabras (minimo 50)')
            if word_count > 100:
                errors.append(f'DEL_015: El problema ampliado tiene {word_count} palabras (maximo 100)')

        problema_usuario = canonical_data.get(K.DEL_PROBLEMA_USUARIO, '')
        if not problema_usuario:
            errors.append('DEL_013: La descripcion del problema es obligatoria')

        return errors

    def is_ready(self, project_id):
        """Verifica disponibilidad de inputs via busqueda semantica."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id):
        _, missing = self._resolve_inputs(project_id)
        return missing

    def _map_manual_inputs(self, user_inputs):
        """Mapea inputs directos del usuario a claves canonicas."""
        canonical = {}
        NUMERIC_CANON_KEYS = {
            K.DEL_POBLACION,
            K.DEL_BENEF_DIRECTOS,
            K.DEL_BENEF_INDIRECTOS,
            K.DEL_PCT_MUJERES,
        }
        for field_key, canon_key in self.FIELD_MAP.items():
            val = user_inputs.get(field_key)
            if val is None or val == '':
                # Preservar campos numericos obligatorios como None
                if canon_key in NUMERIC_CANON_KEYS:
                    canonical[canon_key] = None
                continue
            # Conversion de tipos numericos
            if field_key in ('poblacion', 'benef_directos', 'benef_indirectos'):
                try:
                    val = int(val)
                except (ValueError, TypeError):
                    pass
            elif field_key == 'pct_mujeres':
                try:
                    val = float(val)
                except (ValueError, TypeError):
                    pass
            canonical[canon_key] = val
        return canonical

    def _refine_problem(self, problema_usuario, context):
        """Usa el LLM para refinar el problema siguiendo reglas C1."""
        user_msg = (
            f'CONTEXTO DEL PROYECTO:\n'
            f'- Pais: {context.get("pais", "no especificado")}\n'
            f'- Departamento: {context.get("departamento", "no especificado")}\n'
            f'- Municipio: {context.get("municipio", "no especificado")}\n'
            f'- Zona: {context.get("zona", "no especificado")}\n'
            f'- Poblacion: {context.get("poblacion", "no especificado")}\n'
            f'- Beneficiarios directos: {context.get("benef_directos", "no especificado")}\n\n'
            f'DESCRIPCION DEL PROBLEMA POR EL USUARIO:\n'
            f'{problema_usuario}\n\n'
            f'Genera el problema corto (25-40 palabras, regla C1) y el problema '
            f'ampliado (50-100 palabras). Responde SOLO con JSON.'
        )
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_msg},
        ]
        return self.ai.generate(messages, max_tokens=2000, temperature=0.3)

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
        """Ejecuta el agente: define delimitacion y refina problema."""
        start_time = time.time()
        errors = []
        warnings = []
        tokens_used = 0
        latency_ms = 0

        # 1. Cargar datos upstream via RAG semantico
        resolved, _ = self._resolve_inputs(project_id)
        for code, val in resolved.items():
            if not val:
                continue
            desc = str(self.store.get_entry(project_id, code) or {}).lower()
            if 'pais' not in user_inputs and ('pais' in desc or code == 'PROY_005'):
                user_inputs['pais'] = val
            if 'departamento' not in user_inputs and (
                    'region' in desc or 'departamento' in desc or code == 'PROY_006'):
                user_inputs['departamento'] = val

        # 2. Mapear inputs directos
        canonical = self._map_manual_inputs(user_inputs)

        # 3. Guardar el problema del usuario tal cual
        problema_usuario = user_inputs.get('problema_usuario', '').strip()
        if problema_usuario:
            canonical[K.DEL_PROBLEMA_USUARIO] = problema_usuario

            # 4. Usar LLM para refinar el problema
            context = {
                'pais': canonical.get(K.DEL_PAIS, ''),
                'departamento': canonical.get(K.DEL_DEPARTAMENTO, ''),
                'municipio': canonical.get(K.DEL_MUNICIPIO, ''),
                'zona': canonical.get(K.DEL_ZONA, ''),
                'poblacion': canonical.get(K.DEL_POBLACION, ''),
                'benef_directos': canonical.get(K.DEL_BENEF_DIRECTOS, ''),
            }
            llm_result = self._refine_problem(problema_usuario, context)
            tokens_used = llm_result.tokens_in + llm_result.tokens_out
            latency_ms = llm_result.latency_ms

            if llm_result.success:
                llm_data = self._parse_llm_response(llm_result.content)
                if llm_data:
                    # Solo actualizar campos de problema, NUNCA numericos
                    # DEL_007-012 se preservan del input del usuario
                    prob_corto = llm_data.get('DEL_014', '')
                    prob_ampliado = llm_data.get('DEL_015', '')
                    if prob_corto:
                        canonical[K.DEL_PROBLEMA_CORTO] = prob_corto
                    if prob_ampliado:
                        canonical[K.DEL_PROBLEMA_AMPLIADO] = prob_ampliado
                    # Report any prohibited words found by LLM
                    prohibited = llm_data.get('prohibited_words_found', [])
                    if prohibited:
                        warnings.append(f'LLM detecto palabras prohibidas: {prohibited}')
                else:
                    warnings.append('No se pudo parsear la respuesta del LLM')
            else:
                errors.append(f'Error en LLM: {llm_result.error}')
        else:
            warnings.append('No se proporciono descripcion del problema')

        # 5. Validar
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
        - DELIMITACION_GEOGRAFICA: pais, departamento, municipio, zona, coordenadas
        - POBLACION_META: beneficiarios directos/indirectos, poblacion, genero
        - PROBLEMA_CENTRAL: enunciado usuario, version corta C1, version ampliada
        """
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # ── 3 bloques semanticos ──
        data_section = {}

        data_section['DELIMITACION_GEOGRAFICA'] = {
            'tag': 'delimitacion_zona_intervencion',
            'descripcion': ('Ubicacion del proyecto: pais, departamento, provincia, '
                            'municipio, zona de intervencion y coordenadas '
                            'geograficas'),
            'narrative_hint': ('Contexto geografico para todo el documento. Dato base '
                               'que usan A05 a A09. Financiadores verifican '
                               'elegibilidad geografica.'),
            'valor': {
                'pais': canonical.get(K.DEL_PAIS),
                'departamento': canonical.get(K.DEL_DEPARTAMENTO),
                'provincia': canonical.get(K.DEL_PROVINCIA),
                'municipio': canonical.get(K.DEL_MUNICIPIO),
                'zona': canonical.get(K.DEL_ZONA),
                'coordenadas': canonical.get(K.DEL_COORDENADAS),
            },
        }

        data_section['POBLACION_META'] = {
            'tag': 'delimitacion_poblacion_beneficiarios',
            'descripcion': ('Poblacion objetivo del proyecto: total del area, '
                            'beneficiarios directos e indirectos, porcentaje mujeres, '
                            'rango de edad y criterios de seleccion'),
            'narrative_hint': ('Para seccion de beneficiarios del documento. A08 usa '
                               'para dimensionar actividades. A11 usa para escalar '
                               'costos por beneficiario.'),
            'valor': {
                'poblacion': canonical.get(K.DEL_POBLACION),
                'benef_directos': canonical.get(K.DEL_BENEF_DIRECTOS),
                'benef_indirectos': canonical.get(K.DEL_BENEF_INDIRECTOS),
                'pct_mujeres': canonical.get(K.DEL_PCT_MUJERES),
                'rango_edad': canonical.get(K.DEL_RANGO_EDAD),
                'criterios_seleccion': canonical.get(K.DEL_CRITERIOS),
            },
        }

        data_section['PROBLEMA_CENTRAL'] = {
            'tag': 'delimitacion_problema_enunciado',
            'descripcion': ('Problema central del proyecto: enunciado original del '
                            'usuario, version refinada (25-40 palabras, regla C1) y '
                            'version ampliada con datos cuantitativos'),
            'narrative_hint': ('Ancla de toda la formulacion. DEL_014 es el dato mas '
                               'referenciado del sistema: A05 lo usa como raiz del '
                               'arbol de problemas, A09 vincula actores a causas.'),
            'valor': {
                'problema_usuario': canonical.get(K.DEL_PROBLEMA_USUARIO),
                'problema_corto': canonical.get(K.DEL_PROBLEMA_CORTO),
                'problema_ampliado': canonical.get(K.DEL_PROBLEMA_AMPLIADO),
            },
        }

        # ── Narrative summary ──
        pais = canonical.get(K.DEL_PAIS, '')
        depto = canonical.get(K.DEL_DEPARTAMENTO, '')
        municipio = canonical.get(K.DEL_MUNICIPIO, '')
        zona = canonical.get(K.DEL_ZONA, '')
        poblacion = canonical.get(K.DEL_POBLACION, '')
        benef = canonical.get(K.DEL_BENEF_DIRECTOS, '')
        problema = canonical.get(K.DEL_PROBLEMA_CORTO, '')

        summary_parts = []
        geo_parts = [p for p in [municipio, depto, pais] if p]
        if geo_parts:
            summary_parts.append(f"Zona: {', '.join(geo_parts)}")
        if zona:
            summary_parts.append(f"Comunidades: {zona}")
        if poblacion:
            summary_parts.append(f"Poblacion: {poblacion}")
        if benef:
            summary_parts.append(f"Beneficiarios directos: {benef}")
        if problema:
            summary_parts.append(f"Problema: {problema}")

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
