"""Agente A11: Justificaciones.

Genera 6 justificaciones del proyecto: tecnica, social, economica,
ambiental, genero y ODS. Cada justificacion minimo 150 palabras (C6).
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
agencias multilaterales, fundaciones, sector publico y cooperacion bilateral.

Tu tarea es generar 6 justificaciones para un proyecto social, ambiental, productivo o institucional. \
Cada justificacion debe tener un MINIMO de 150 palabras (regla C6).

Las 6 justificaciones son:

1. JUSTIFICACION TECNICA (JUST_TECNICA):
   - Por que la metodologia y acciones propuestas son apropiadas
   - Evidencia tecnica que soporta el enfoque elegido
   - Experiencia previa en intervenciones similares
   - Ventajas comparativas del enfoque tecnico

2. JUSTIFICACION SOCIAL (JUST_SOCIAL):
   - Impacto en la poblacion beneficiaria
   - Inclusion social y equidad
   - Participacion comunitaria
   - Cohesion social y fortalecimiento del tejido social

3. JUSTIFICACION ECONOMICA (JUST_ECONOMICA):
   - Relacion costo-efectividad de la intervencion
   - Valor por dinero invertido (value for money)
   - Impacto economico en la zona de intervencion
   - Sostenibilidad economica post-proyecto

4. JUSTIFICACION AMBIENTAL (JUST_AMBIENTAL):
   - Sostenibilidad ambiental de las acciones
   - Impacto ambiental positivo o mitigacion de impactos negativos
   - Coherencia con politicas ambientales nacionales e internacionales
   - Enfoque de economia circular o uso sostenible de recursos

5. JUSTIFICACION DE GENERO (JUST_GENERO):
   - Enfoque de transversalizacion de genero (gender mainstreaming)
   - Indicadores desagregados por sexo
   - Acciones afirmativas para igualdad de genero
   - Empoderamiento de mujeres y grupos vulnerables

6. JUSTIFICACION DE AGENDA ODS O MARCO EQUIVALENTE (JUST_ODS):
   - Alineacion con los Objetivos de Desarrollo Sostenible o con el marco estrategico exigido por el financiador
   - Contribucion especifica a metas, prioridades o resultados esperados
   - Coherencia con agendas nacionales, territoriales o sectoriales aplicables
   - Indicadores o referencias de seguimiento relevantes

REGLAS:
- Cada justificacion MINIMO 150 palabras (C6)
- Tono formal academico
- Espanol con tildes y enies correctas
- Sin comentarios meta ("Este apartado proporciona...")
- Basarse en los datos concretos del proyecto proporcionados
- No inventar datos que no esten en el contexto

FORMATO DE RESPUESTA (JSON estricto):
{
    "JUST_TECNICA": "texto de la justificacion tecnica...",
    "JUST_SOCIAL": "texto de la justificacion social...",
    "JUST_ECONOMICA": "texto de la justificacion economica...",
    "JUST_AMBIENTAL": "texto de la justificacion ambiental...",
    "JUST_GENERO": "texto de la justificacion de genero...",
    "JUST_ODS": "texto de la justificacion ODS..."
}

Responde UNICAMENTE con el JSON, sin texto adicional.
"""

SKILL_FILES = [
    'agente_fase9_10_legal_fin.md',
    'skill_justificacion_proyecto.md',
    'skill_enfoque_genero.md',
    'skill_sostenibilidad.md',
    'skill_teoria_cambio.md',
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



class AgentJustificaciones:
    """Agente A11: genera 6 justificaciones del proyecto."""

    AGENT_ID = 'A17'
    AGENT_NAME = 'Justificaciones'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que genera las 6 justificaciones obligatorias del proyecto: tecnica, social, economica, ambiental, de genero e institucional (regla C17). Cada justificacion argumenta por que el proyecto es necesario y viable desde esa perspectiva. Buscar cuando se necesiten los argumentos de justificacion o la fundamentacion del proyecto."
    AGENT_ROLE_TAGS = ["justificaciones", "justificacion tecnica", "justificacion social", "justificacion economica", "genero", "ambiental", "institucional", "fundamentacion"]
    NARRATIVE_PLACEHOLDER = "{{PROJECT_JUSTIFICATIONS}}"
    MEMORY_FILENAME = "justificaciones"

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
        """A11 no requiere input del usuario."""
        return []

    def validate(self, canonical_data):
        """Valida los datos canonicos producidos."""
        errors = []

        key_labels = {
            K.JUST_TECNICA: 'Justificacion Tecnica',
            K.JUST_SOCIAL: 'Justificacion Social',
            K.JUST_ECONOMICA: 'Justificacion Economica',
            K.JUST_AMBIENTAL: 'Justificacion Ambiental',
            K.JUST_GENERO: 'Justificacion de Genero',
            K.JUST_ODS: 'Justificacion ODS',
        }

        for key, label in key_labels.items():
            text = canonical_data.get(key, '')
            if not text:
                errors.append(f'{key}: {label} no generada')
            elif isinstance(text, str):
                word_count = len(text.split())
                if word_count < 150:
                    errors.append(f'C6: {label} tiene {word_count} palabras '
                                f'(minimo 150)')

        return errors

    def is_ready(self, project_id):
        """Verifica si los datos upstream estan disponibles."""
        return self.store.has_keys(project_id, K.REQUIRES)

    def get_missing_requirements(self, project_id):
        """Retorna las claves upstream que faltan."""
        return self.store.get_missing_keys(project_id, K.REQUIRES)

    def _build_context(self, project_id):
        """Construye el contexto con datos upstream."""
        canonical = self.store.get_all_canonical(project_id)
        context_parts = []

        # Problem tree
        problema = canonical.get('PROB_001', '')
        if problema:
            context_parts.append(f'PROBLEMA CENTRAL:\n{problema}')

        # Objectives
        og = canonical.get('OBJ_OG', '')
        if og:
            context_parts.append(f'OBJETIVO GENERAL:\n{og}')

        oes = []
        for i in range(1, 6):
            key = f'OBJ_OE_{i:02d}'
            val = canonical.get(key)
            if val:
                oes.append(f'OE{i}: {val}')
        if oes:
            context_parts.append('OBJETIVOS ESPECIFICOS:\n' + '\n'.join(oes))

        # Activities
        for i in range(1, 6):
            key = f'MT_ACT_OE_{i:02d}'
            val = canonical.get(key)
            if val:
                if isinstance(val, list):
                    acts_str = json.dumps(val, ensure_ascii=False, indent=2)
                else:
                    acts_str = str(val)
                context_parts.append(f'ACTIVIDADES OE{i}:\n{acts_str}')

        # Population and beneficiaries
        poblacion = canonical.get('DEL_007', '')
        if poblacion:
            context_parts.append(f'POBLACION META:\n{poblacion}')

        beneficiarios = canonical.get('DEL_008', '')
        if beneficiarios:
            context_parts.append(f'BENEFICIARIOS:\n{beneficiarios}')

        # Sector and ODS
        sector = canonical.get('PROY_007', '')
        if sector:
            context_parts.append(f'SECTOR TEMATICO: {sector}')

        ods = canonical.get('PROY_008', '')
        if ods:
            context_parts.append(f'ODS PRINCIPAL: {ods}')

        # Priority sectors from call
        sectores = canonical.get('CONV_013', '')
        if sectores:
            if isinstance(sectores, list):
                sectores = ', '.join(sectores)
            context_parts.append(f'SECTORES PRIORITARIOS CONVOCATORIA: {sectores}')

        return '\n\n'.join(context_parts)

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

    def execute(self, project_id, user_inputs=None):
        """Ejecuta el agente: genera las 6 justificaciones."""
        start_time = time.time()
        errors = []
        warnings = []

        # Build context from upstream data
        context = self._build_context(project_id)

        # Call LLM
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': (
                'Con base en los siguientes datos del proyecto, genera las 6 '
                'justificaciones en formato JSON. Cada justificacion debe tener '
                'MINIMO 150 palabras.\n\n'
                f'{context}'
            )},
        ]

        llm_result = self.ai.generate(messages, max_tokens=8000, temperature=0.4)
        tokens_used = llm_result.tokens_in + llm_result.tokens_out
        latency_ms = llm_result.latency_ms

        if not llm_result.success:
            return {
                'success': False,
                'canonical_data': {},
                'errors': [f'Error en LLM: {llm_result.error}'],
                'warnings': [],
                'tokens_used': tokens_used,
                'latency_ms': latency_ms,
            }

        # Parse response
        llm_data = self._parse_llm_response(llm_result.content)
        if not llm_data:
            return {
                'success': False,
                'canonical_data': {},
                'errors': ['No se pudo parsear la respuesta del LLM'],
                'warnings': [],
                'tokens_used': tokens_used,
                'latency_ms': latency_ms,
            }

        # Map to canonical keys
        canonical = {
            K.JUST_TECNICA: llm_data.get('JUST_TECNICA', ''),
            K.JUST_SOCIAL: llm_data.get('JUST_SOCIAL', ''),
            K.JUST_ECONOMICA: llm_data.get('JUST_ECONOMICA', ''),
            K.JUST_AMBIENTAL: llm_data.get('JUST_AMBIENTAL', ''),
            K.JUST_GENERO: llm_data.get('JUST_GENERO', ''),
            K.JUST_ODS: llm_data.get('JUST_ODS', ''),
        }

        # Validate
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
        """Construye entrada de memoria RAG con bloques semanticos."""
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # --- Block JUSTIFICACIONES ---
        block_justificaciones = {
            'tag': 'justificaciones_proyecto_completas',
            'descripcion': (
                'Las 6 justificaciones obligatorias del proyecto (regla C17): '
                'tecnica (por que este enfoque), social (impacto en beneficiarios), '
                'economica (costo-efectividad), ambiental (sostenibilidad), '
                'genero (equidad e inclusion) y ODS (alineamiento con Agenda 2030)'
            ),
            'narrative_hint': (
                'Cada justificacion va en una subseccion del documento. '
                'Financiadores EU evaluan pertinencia y diseno (30% del peso). '
                'A20 las copia textualmente (regla C18) en secciones separadas.'
            ),
            'valor': {
                'tecnica': canonical.get(K.JUST_TECNICA),
                'social': canonical.get(K.JUST_SOCIAL),
                'economica': canonical.get(K.JUST_ECONOMICA),
                'ambiental': canonical.get(K.JUST_AMBIENTAL),
                'genero': canonical.get(K.JUST_GENERO),
                'ods': canonical.get(K.JUST_ODS),
            },
        }

        data_section = {
            'justificaciones': block_justificaciones,
        }

        # --- Narrative ---
        tecnica_val = canonical.get(K.JUST_TECNICA, '') or ''
        social_val = canonical.get(K.JUST_SOCIAL, '') or ''
        tecnica_preview = tecnica_val[:50] if isinstance(tecnica_val, str) else str(tecnica_val)[:50]
        social_preview = social_val[:50] if isinstance(social_val, str) else str(social_val)[:50]
        narrative_content = (
            f"Proyecto justificado en 6 dimensiones: tecnica ({tecnica_preview}...), "
            f"social ({social_preview}...), economica, ambiental, genero y ODS."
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
                'fuentes': [
                    {'descripcion': f"Datos procesados por el agente {self.AGENT_NAME} a partir de inputs del usuario y datos upstream en memoria central"}
                ],
            },
        }
