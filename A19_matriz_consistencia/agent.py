"""Agente A06 — Matriz de Consistencia.

Genera preguntas de investigacion e hipotesis a partir de los objetivos.
PP_GRAL desde OG, PP_OE desde cada OE.
HG desde OG, HE desde cada OE.
"""
import json
import logging
import time
from pathlib import Path
from typing import Any

from ai_service import AIService, get_ai_service
from canonical_keys import K
from data_store import DataStore

logger = logging.getLogger(__name__)

BASE_SYSTEM_PROMPT = """Eres un experto en formulacion de proyectos, seguimiento, evaluacion y metodologia aplicada.
Tu tarea es formular una matriz de consistencia util para investigacion aplicada, monitoreo o evaluacion del proyecto.

REGLAS PARA PREGUNTAS DE INVESTIGACION:

1. PREGUNTA PRINCIPAL (PP_GRAL):
   - Se formula a partir del Objetivo General (OG).
   - Debe ser una pregunta investigable y medible.
   - Formato: "En que medida [intervencion] contribuye a [resultado esperado del OG] en [contexto]?"
   - Debe poder responderse con datos empiricos.

2. PREGUNTAS ESPECIFICAS (PP_OE_01 a PP_OE_05):
   - Una pregunta por cada Objetivo Especifico (OE).
   - Formato: "Como [variable independiente del OE] influye en [variable dependiente]?"
   - Deben ser coherentes con la pregunta principal.
   - Cada una debe abordar un aspecto diferente del problema.

REGLAS PARA HIPOTESIS:

1. HIPOTESIS GENERAL (HG):
   - Se formula a partir del OG y la pregunta principal.
   - Formato afirmativo: "La implementacion de [intervencion] contribuye significativamente a [resultado del OG]."
   - Debe ser falsifiable.

2. HIPOTESIS ESPECIFICAS (HE_01 a HE_05):
   - Una por cada OE/pregunta especifica.
   - Formato: "El [medio/accion del OE] produce una mejora significativa en [resultado esperado]."
   - Deben ser coherentes con la hipotesis general.
   - Cada una debe ser verificable con indicadores.

COHERENCIA VERTICAL:
- OG → PP_GRAL → HG (deben estar alineados)
- OE_01 → PP_OE_01 → HE_01 (cada trio debe ser coherente)
- Las hipotesis deben responder las preguntas.
- Las preguntas deben derivarse de los objetivos.

FORMATO DE RESPUESTA (JSON estricto):
{
  "MC_PP_GRAL": "Pregunta principal de investigacion",
  "MC_PP_OE_01": "Pregunta especifica 1",
  "MC_PP_OE_02": "Pregunta especifica 2",
  ...
  "MC_HG": "Hipotesis general",
  "MC_HE_01": "Hipotesis especifica 1",
  "MC_HE_02": "Hipotesis especifica 2",
  ...
}

IMPORTANTE:
- Responde SOLO con el JSON. Sin texto adicional.
- Genera tantas PP_OE y HE como OEs existan (maximo 5).
- Cada pregunta debe terminar con signo de interrogacion.
- Las hipotesis deben ser afirmaciones verificables.
- El problema central debe contextualizar la formulacion."""

SKILL_FILES = [
    'agente_fase3_consistencia.md',
    'skill_f3_1_generacion_matriz.md',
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



class AgentMatrizConsistencia:
    """Agente que genera preguntas de investigacion e hipotesis."""

    AGENT_ID = 'A19b'
    AGENT_NAME = 'Matriz de Consistencia'
    PRODUCES = K.ALL_KEYS
    AGENT_DESCRIPTION = "Agente que construye la matriz de consistencia del proyecto, verificando la coherencia logica entre problemas, objetivos, indicadores, fuentes de verificacion y supuestos. Genera preguntas principales de investigacion y vinculaciones entre componentes. Buscar cuando se necesite verificar la coherencia interna del proyecto o las preguntas de investigacion."
    AGENT_ROLE_TAGS = ["matriz de consistencia", "coherencia logica", "preguntas de investigacion", "vinculacion", "verificacion interna"]
    NARRATIVE_PLACEHOLDER = "{{CONSISTENCY_MATRIX}}"
    MEMORY_FILENAME = "matriz_consistencia"

    def __init__(self, store: DataStore, ai_service: AIService = None):
        self.store = store
        self.ai = ai_service or get_ai_service()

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

    def get_questions(self) -> list[dict]:
        """Este agente no requiere input del usuario."""
        return []

    def is_ready(self, project_id: str) -> bool:
        """Verifica si los datos upstream estan disponibles."""
        return self.store.has_keys(project_id, K.REQUIRES)

    def get_missing_requirements(self, project_id: str) -> list[str]:
        """Retorna las claves upstream que faltan."""
        return self.store.get_missing_keys(project_id, K.REQUIRES)

    def _build_prompt(self, project_id: str) -> str:
        """Construye el prompt con datos de objetivos y problema."""
        data = self.store.get_all_canonical(project_id)

        og = data.get('OBJ_OG', '')
        prob_central = data.get('PROB_001', '')

        oes = []
        for i in range(1, 6):
            oe = data.get(f'OBJ_OE_{i:02d}', '')
            if oe:
                oes.append(f"OE_{i:02d}: {oe}")

        prompt = f"""DATOS PARA LA MATRIZ DE CONSISTENCIA:

PROBLEMA CENTRAL:
{prob_central}

OBJETIVO GENERAL (OG):
{og}

OBJETIVOS ESPECIFICOS:
{chr(10).join(oes) if oes else 'Ninguno definido'}

Formula las preguntas de investigacion y las hipotesis segun las reglas indicadas.
Genera una PP_OE y una HE por cada OE existente.
Responde SOLO con JSON valido."""

        return prompt

    def validate(self, canonical: dict[str, Any]) -> list[str]:
        """Valida los datos producidos por este agente."""
        errors = []

        # Validar pregunta principal
        pp_gral = canonical.get(K.MC_PP_GRAL, '')
        if not pp_gral:
            errors.append('Pregunta principal (MC_PP_GRAL) esta vacia o ausente.')
        elif not pp_gral.strip().endswith('?'):
            errors.append('Pregunta principal debe terminar con "?".')

        # Validar hipotesis general
        hg = canonical.get(K.MC_HG, '')
        if not hg:
            errors.append('Hipotesis general (MC_HG) esta vacia o ausente.')

        # Validar que exista al menos una PP_OE y HE
        has_pp_oe = any(canonical.get(f'MC_PP_OE_{i:02d}') for i in range(1, 6))
        has_he = any(canonical.get(f'MC_HE_{i:02d}') for i in range(1, 6))

        if not has_pp_oe:
            errors.append('No se genero ninguna pregunta especifica (MC_PP_OE_XX).')
        if not has_he:
            errors.append('No se genero ninguna hipotesis especifica (MC_HE_XX).')

        # Validar que las preguntas especificas terminen con ?
        for i in range(1, 6):
            pp = canonical.get(f'MC_PP_OE_{i:02d}', '')
            if pp and not pp.strip().endswith('?'):
                errors.append(f'MC_PP_OE_{i:02d} debe terminar con "?".')

        # Validar coherencia: mismo numero de PP_OE y HE
        pp_count = sum(1 for i in range(1, 6) if canonical.get(f'MC_PP_OE_{i:02d}'))
        he_count = sum(1 for i in range(1, 6) if canonical.get(f'MC_HE_{i:02d}'))
        if pp_count != he_count:
            errors.append(
                f'Numero de preguntas ({pp_count}) no coincide con hipotesis ({he_count}).'
            )

        return errors

    def _parse_response(self, content: str) -> dict[str, Any]:
        """Parsea la respuesta JSON del LLM."""
        content = content.strip()
        if content.startswith('```'):
            lines = content.split('\n')
            content = '\n'.join(lines[1:])
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
        return json.loads(content)

    def execute(self, project_id: str, user_inputs: dict = None) -> dict[str, Any]:
        """Ejecuta el agente: genera preguntas e hipotesis."""
        start_time = time.time()
        errors = []
        warnings = []

        if not self.is_ready(project_id):
            missing = self.get_missing_requirements(project_id)
            return {
                'success': False,
                'canonical_data': {},
                'errors': [f'Faltan datos upstream: {missing}'],
                'warnings': [],
                'tokens_used': 0,
                'latency_ms': 0,
            }

        user_prompt = self._build_prompt(project_id)

        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_prompt},
        ]

        llm_result = self.ai.generate(messages, max_tokens=3000, temperature=0.3)

        if not llm_result.success:
            return {
                'success': False,
                'canonical_data': {},
                'errors': [f'Error LLM: {llm_result.error}'],
                'warnings': [],
                'tokens_used': 0,
                'latency_ms': llm_result.latency_ms,
            }

        try:
            parsed = self._parse_response(llm_result.content)
        except json.JSONDecodeError as e:
            return {
                'success': False,
                'canonical_data': {},
                'errors': [f'Error parseando JSON del LLM: {e}'],
                'warnings': [],
                'tokens_used': llm_result.tokens_in + llm_result.tokens_out,
                'latency_ms': llm_result.latency_ms,
            }

        # Filtrar solo claves validas
        canonical_data = {}
        for key in K.ALL_KEYS:
            if key in parsed and parsed[key]:
                canonical_data[key] = parsed[key]

        # Validar
        validation_errors = self.validate(canonical_data)
        if validation_errors:
            for ve in validation_errors:
                errors.append(f'Validacion: {ve}')

        latency_ms = int((time.time() - start_time) * 1000)
        tokens_used = llm_result.tokens_in + llm_result.tokens_out

        return {
            'success': len(errors) == 0,
            'canonical_data': canonical_data,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': tokens_used,
            'latency_ms': latency_ms,
            'llm_provider': llm_result.provider,
            'llm_model': llm_result.model,
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG con bloques semanticos."""
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # --- Block PREGUNTAS_INVESTIGACION ---
        pp_oe_keys = [K.MC_PP_OE_01, K.MC_PP_OE_02, K.MC_PP_OE_03, K.MC_PP_OE_04, K.MC_PP_OE_05]
        pp_especificas = [canonical.get(k) for k in pp_oe_keys if canonical.get(k) is not None]

        block_preguntas = {
            'tag': 'consistencia_preguntas_investigacion',
            'descripcion': (
                'Pregunta general de investigacion derivada del Objetivo General '
                'y preguntas especificas derivadas de cada Objetivo Especifico'
            ),
            'narrative_hint': (
                'Para seccion de preguntas de investigacion del documento. '
                'Orientan el diseno metodologico y la evaluacion del proyecto.'
            ),
            'valor': {
                'general': canonical.get(K.MC_PP_GRAL),
                'especificas': pp_especificas,
            },
        }

        # --- Block HIPOTESIS ---
        he_keys = [K.MC_HE_01, K.MC_HE_02, K.MC_HE_03, K.MC_HE_04, K.MC_HE_05]
        he_especificas = [canonical.get(k) for k in he_keys if canonical.get(k) is not None]

        block_hipotesis = {
            'tag': 'consistencia_hipotesis',
            'descripcion': (
                'Hipotesis general del proyecto y hipotesis especificas derivadas '
                'de cada Objetivo Especifico, formuladas como proposiciones verificables'
            ),
            'narrative_hint': (
                'Para seccion de hipotesis del documento y marco de evaluacion. '
                'Definen que se espera demostrar con la intervencion.'
            ),
            'valor': {
                'general': canonical.get(K.MC_HG),
                'especificas': he_especificas,
            },
        }

        data_section = {
            'preguntas_investigacion': block_preguntas,
            'hipotesis': block_hipotesis,
        }

        # --- Narrative ---
        pp_gral = canonical.get(K.MC_PP_GRAL, '?') or '?'
        hg = canonical.get(K.MC_HG, '?') or '?'
        narrative_content = (
            f"Pregunta general: {pp_gral}. Hipotesis: {hg}. "
            f"{len(pp_especificas)} preguntas especificas, "
            f"{len(he_especificas)} hipotesis especificas."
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
