"""Agente A05b — Estrategia Seleccionada.

Analisis y seleccion de estrategias de intervencion siguiendo la metodologia
PCM/EML. Toma el arbol de objetivos (A05) y produce:
- Clusters de objetivos
- Estrategias alternativas con evaluacion multicriterio
- Estrategia seleccionada con justificacion
- Scope de la intervencion
- Borrador de logica de intervencion para el Marco Logico
"""
import json
import logging
import re
import time
from pathlib import Path
from typing import Any

from ai_service import AIService, get_ai_service
from canonical_keys import K
from data_store import DataStore
from validate import validate

logger = logging.getLogger(__name__)

MAX_RETRIES = 2

SKILL_FILES = [
    'skill_estrategia_seleccionada.md',
]


def _load_skill() -> str:
    skills_dir = Path(__file__).resolve().parent / 'skills'
    fragments = []
    for filename in SKILL_FILES:
        path = skills_dir / filename
        if path.exists():
            fragments.append(path.read_text(encoding='utf-8').strip())
    return '\n\n'.join(fragments)


SKILL_CONTENT = _load_skill()

BASE_SYSTEM_PROMPT = f"""\
Eres un consultor senior en PCM/EML (Enfoque del Marco Logico) con mas de 20 anios \
de experiencia en cooperacion internacional. Tu tarea es ejecutar el paso de \
Analisis y Seleccion de Estrategias.

PROCEDIMIENTO (5 pasos):

1. CLUSTERING: Agrupar los medios directos e indirectos del arbol de objetivos \
en clusters coherentes (2-5 clusters) segun tematica, tipo de actividad, \
grupo beneficiario o expertise requerida.

2. FORMULACION DE ALTERNATIVAS: Crear 2-3 estrategias alternativas, cada una \
como combinacion de clusters. Describir nombre, clusters incluidos, enfoque \
y recursos estimados.

3. EVALUACION MULTICRITERIO: Evaluar cada estrategia contra al menos 4 criterios \
fundamentales (pertinencia, factibilidad, eficacia, sostenibilidad) con escala \
1-5 y ponderacion. Calcular totales. Analizar sensibilidad.

4. SELECCION Y JUSTIFICACION: Seleccionar la estrategia optima. Justificar con \
al menos 3-5 oraciones sustanciales. Documentar riesgos, supuestos y \
estrategias excluidas con razones.

5. LOGICA DE INTERVENCION: Traducir la estrategia en Objetivo General, \
Objetivo Especifico, Resultados (2-5) y supuestos iniciales que alimentaran \
la Matriz del Marco Logico.

FORMATO DE RESPUESTA — JSON valido con estas claves exactas:
{{
  "EST_CLUSTER_01": "Cluster 1: nombre, objetivos incluidos (OBJ_MD_XX, OBJ_MI_XX), tipo actividades, grupo beneficiario",
  "EST_CLUSTER_02": "Cluster 2: ...",
  "EST_CLUSTER_03": "Cluster 3: ... (o vacio)",
  "EST_CLUSTER_04": "",
  "EST_CLUSTER_05": "",
  "EST_ALTERNATIVA_01": "Nombre: [nombre]. Clusters: [CL-01, CL-02]. Enfoque: [2-3 oraciones]. Recursos: [bajo/medio/alto].",
  "EST_ALTERNATIVA_02": "[mismo formato]",
  "EST_ALTERNATIVA_03": "[mismo formato o vacio]",
  "EST_MATRIZ_CRITERIOS": "Criterios y pesos: pertinencia=[peso%], factibilidad=[peso%], eficacia=[peso%], sostenibilidad=[peso%], [otros]=... Total=100%",
  "EST_MATRIZ_EVALUACION": "EST-A: pertinencia=[1-5], factibilidad=[1-5], eficacia=[1-5], sostenibilidad=[1-5], total_ponderado=[X.XX]. EST-B: ... [con justificacion por puntuacion]",
  "EST_MATRIZ_RANKING": "1ro: EST-[X] ([punt]). 2do: EST-[Y] ([punt]). ...",
  "EST_SENSIBILIDAD": "Variando pesos +-10%: la seleccion es robusta/fragil porque [razon].",
  "EST_SELECCIONADA_ID": "EST-[A/B/C]",
  "EST_SELECCIONADA_NOMBRE": "Nombre descriptivo de la estrategia",
  "EST_SELECCIONADA_RESUMEN": "Resumen en 2-3 oraciones",
  "EST_SELECCIONADA_JUST": "Justificacion detallada (minimo 5 oraciones): por que se selecciono, como aborda las causas, alineamiento, factibilidad, sostenibilidad, trade-offs aceptados.",
  "EST_RIESGOS": "Riesgo 1: [desc], probabilidad=[baja/media/alta], impacto=[bajo/medio/alto], mitigacion=[desc]. Riesgo 2: ...",
  "EST_SUPUESTOS": "Supuesto 1: [condicion positiva externa]. Supuesto 2: ... Supuesto 3: ...",
  "EST_SCOPE_DENTRO": "Objetivos DENTRO del proyecto: OBJ_MD_01, OBJ_MD_02, ... [con referencia al arbol]",
  "EST_SCOPE_FUERA": "Objetivos FUERA: OBJ_MD_XX [con razon]",
  "EST_SCOPE_SUPUESTOS": "Objetivos convertidos en supuestos: OBJ_MD_XX → supuesto [razon]",
  "EST_EXCLUIDA_01": "EST-[X] no seleccionada: [razon de exclusion]. Posible uso futuro: [nota].",
  "EST_EXCLUIDA_02": "[o vacio]",
  "EST_LOGICA_OG": "Objetivo General: Contribuir a [impacto de largo plazo]",
  "EST_LOGICA_OE": "Objetivo Especifico: [resultado directo del proyecto]",
  "EST_LOGICA_R1": "Resultado 1: [enunciado]. Actividades indicativas: [lista]. Medios: [recursos].",
  "EST_LOGICA_R2": "Resultado 2: ...",
  "EST_LOGICA_R3": "Resultado 3: ... (o vacio)",
  "EST_LOGICA_R4": "",
  "EST_LOGICA_R5": "",
  "EST_LOGICA_SUPUESTOS": "Supuestos iniciales para el logframe: 1) [sup]. 2) [sup]. 3) [sup]."
}}

Responde UNICAMENTE con JSON valido. Sin texto antes ni despues. Sin markdown code blocks.
Si un campo no aplica, dejarlo como string vacio "".

MARCO OPERATIVO:
{SKILL_CONTENT}
"""


class AgentEstrategiaSeleccionada:
    """Agente A05b: analisis y seleccion de estrategias de intervencion."""

    AGENT_ID = 'A07'
    AGENT_NAME = 'Estrategia Seleccionada'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que selecciona la estrategia optima de intervencion a partir del arbol de objetivos. Analiza alternativas, evalua viabilidad y selecciona la combinacion de medios mas eficiente para alcanzar los objetivos. Buscar cuando se necesite la estrategia elegida, justificacion de la seleccion, o alternativas descartadas."
    AGENT_ROLE_TAGS = ["estrategia", "alternativas", "seleccion", "viabilidad", "intervencion", "analisis de alternativas"]
    NARRATIVE_PLACEHOLDER = "{{SELECTED_STRATEGY}}"
    MEMORY_FILENAME = "estrategia_seleccionada"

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
        """Verifica disponibilidad de inputs via busqueda semantica."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id: str) -> list[str]:
        _, missing = self._resolve_inputs(project_id)
        return missing

    def validate(self, canonical: dict[str, Any]) -> list[str]:
        """Legacy interface: flat list of errors + warnings."""
        report = validate(canonical)
        return report['blocking_errors'] + report['warnings']

    def validate_detailed(self, canonical: dict[str, Any]) -> dict:
        return validate(canonical)

    def _parse_response(self, content: str) -> dict | None:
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
            return None

    def _load_upstream(self, project_id: str) -> dict:
        """Carga datos obligatorios + opcionales + semanticos del upstream."""
        upstream = self.store.get_keys(project_id, K.REQUIRES)
        all_data = self.store.get_all_canonical(project_id)
        # Cargar claves de REQUIRES_SEMANTIC (codigo_preferido)
        for req in K.REQUIRES_SEMANTIC:
            pref = req.get('codigo_preferido', '')
            keys = pref if isinstance(pref, list) else [pref] if pref else []
            for pref_key in keys:
                if pref_key and pref_key in all_data and pref_key not in upstream:
                    upstream[pref_key] = all_data[pref_key]
        for key in K.OPTIONAL:
            if key in all_data:
                upstream[key] = all_data[key]
        return upstream

    def _build_user_message(self, upstream: dict, retry_feedback: str = None,
                            project_id: str = 'default') -> str:
        """Construye el prompt con el arbol de objetivos completo."""
        lines = ['ARBOL DE OBJETIVOS PARA ANALISIS DE ESTRATEGIAS:\n']

        lines.append(f'OBJETIVO CENTRAL:\n{upstream.get("OBJ_001", "")}')

        lines.append('\nMEDIOS DIRECTOS:')
        for i in range(1, 6):
            val = upstream.get(f'OBJ_MD_0{i}', '')
            if val:
                lines.append(f'  MD_0{i}: {val}')

        lines.append('\nMEDIOS INDIRECTOS:')
        for i in range(1, 6):
            val = upstream.get(f'OBJ_MI_0{i}', '')
            if val:
                lines.append(f'  MI_0{i}: {val}')

        lines.append('\nFINES DIRECTOS:')
        for i in range(1, 6):
            val = upstream.get(f'OBJ_FD_0{i}', '')
            if val:
                lines.append(f'  FD_0{i}: {val}')

        lines.append('\nFINES INDIRECTOS:')
        for i in range(1, 6):
            val = upstream.get(f'OBJ_FI_0{i}', '')
            if val:
                lines.append(f'  FI_0{i}: {val}')

        # Contexto opcional via RAG semantico (no hardcodeado)
        ctx_parts = []
        rag_searches = [
            ('problema central del proyecto', 'Problema central'),
            ('pais de ejecucion del proyecto', 'Pais'),
            ('zona geografica delimitacion area del proyecto', 'Zona'),
            ('poblacion total del area del proyecto', 'Poblacion'),
            ('beneficiarios directos del proyecto', 'Beneficiarios'),
            ('sectores prioritarios de la convocatoria', 'Sectores prioritarios'),
            ('acciones elegibles convocatoria financiador', 'Acciones elegibles'),
            ('nombre razon social organizacion ONG ejecutora', 'ONG ejecutora'),
        ]
        for query, label in rag_searches:
            results = self.store.search_by_text(project_id, query)
            if results:
                val = results[0]['valor']
                if isinstance(val, list):
                    val = ', '.join(str(v) for v in val)
                if val:
                    ctx_parts.append(f'- {label}: {str(val)[:300]}')

        if ctx_parts:
            lines.append('\nCONTEXTO:\n' + '\n'.join(ctx_parts))

        lines.append('\nEjecuta los 5 pasos del analisis de estrategias.')
        lines.append('Responde SOLO con JSON valido.')

        if retry_feedback:
            lines.append(f'\n## CORRECCION REQUERIDA\n{retry_feedback}')

        return '\n'.join(lines)

    def execute(self, project_id: str, user_inputs: dict = None) -> dict[str, Any]:
        """Ejecuta el agente con mecanismo de reintento."""
        start_time = time.time()
        total_tokens = 0
        total_latency = 0
        all_warnings = []
        last_error = None

        # Verificar upstream
        if not self.is_ready(project_id):
            missing = self.get_missing_requirements(project_id)
            return {
                'success': False, 'canonical_data': {},
                'errors': [f'Faltan datos upstream: {missing}'],
                'warnings': [], 'tokens_used': 0,
                'latency_ms': int((time.time() - start_time) * 1000),
            }

        upstream = self._load_upstream(project_id)

        for attempt in range(1, MAX_RETRIES + 1):
            user_msg = self._build_user_message(upstream, retry_feedback=last_error,
                                                  project_id=project_id)
            messages = [
                {'role': 'system', 'content': BASE_SYSTEM_PROMPT},
                {'role': 'user', 'content': user_msg},
            ]

            llm_result = self.ai.generate(messages, max_tokens=6000, temperature=0.3)
            total_tokens += llm_result.tokens_in + llm_result.tokens_out
            total_latency += llm_result.latency_ms

            if not llm_result.success:
                last_error = (
                    f'INTENTO {attempt} FALLO — Error LLM: {llm_result.error}. '
                    f'Responde SOLO con JSON valido.'
                )
                if attempt < MAX_RETRIES:
                    logger.warning('A05b intento %d fallo (LLM), reintentando...', attempt)
                    continue
                return {
                    'success': False, 'canonical_data': {},
                    'errors': [last_error], 'warnings': [],
                    'tokens_used': total_tokens,
                    'latency_ms': int((time.time() - start_time) * 1000),
                }

            parsed = self._parse_response(llm_result.content)
            if not parsed:
                last_error = (
                    f'INTENTO {attempt} FALLO — JSON malformado. '
                    f'Responde SOLO con JSON valido, sin texto adicional.'
                )
                if attempt < MAX_RETRIES:
                    logger.warning('A05b intento %d fallo (JSON), reintentando...', attempt)
                    continue
                return {
                    'success': False, 'canonical_data': {},
                    'errors': [last_error], 'warnings': [],
                    'tokens_used': total_tokens,
                    'latency_ms': int((time.time() - start_time) * 1000),
                }

            # Filtrar a claves validas
            canonical = {}
            for key in K.ALL_KEYS:
                val = parsed.get(key, '')
                if val is not None:
                    canonical[key] = val if val else ''

            # Validar
            report = validate(canonical)

            if not report['blocking_errors']:
                all_warnings.extend(report['warnings'])
                if attempt > 1:
                    logger.info('A05b exito en intento %d', attempt)

                try:
                    from shared.sanitizer import sanitize
                    from shared.semantic_validator import validate_coherence

                    canonical_clean, s_warns = sanitize(canonical)
                    canonical.update(canonical_clean)
                    all_warnings.extend(s_warns)

                    obj_001 = upstream.get('OBJ_001', '')
                    if obj_001:
                        score, sem_errs, sem_warns = validate_coherence(
                            canonical, obj_001,
                            target_keys=[k for k in canonical if k.startswith('EST_')],
                        )
                        all_warnings.extend(sem_warns)
                except ImportError:
                    pass

                return {
                    'success': True,
                    'canonical_data': canonical,
                    'errors': [],
                    'warnings': all_warnings,
                    'tokens_used': total_tokens,
                    'latency_ms': int((time.time() - start_time) * 1000),
                    'keys_produced': list(canonical.keys()),
                    'keys_count': len(canonical),
                    'passed': report['passed'],
                    'attempt': attempt,
                }

            last_error = (
                f'INTENTO {attempt} FALLO — Errores: '
                + '; '.join(report['blocking_errors'])
                + '. Corrige SOLO estos problemas y regenera el JSON completo.'
            )
            all_warnings.extend(report['warnings'])
            if attempt < MAX_RETRIES:
                logger.warning('A05b intento %d fallo (validacion), reintentando...', attempt)

        return {
            'success': False,
            'canonical_data': canonical if 'canonical' in dir() else {},
            'errors': [last_error],
            'warnings': all_warnings,
            'tokens_used': total_tokens,
            'latency_ms': int((time.time() - start_time) * 1000),
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG de 2 niveles con bloques semanticos."""
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # --- Bloque CLUSTERS ---
        clusters_valor = {}
        for k in K.CLUSTER_KEYS:
            if canonical.get(k):
                clusters_valor[k] = canonical[k]
        for k in K.ALTERNATIVAS_KEYS:
            if canonical.get(k):
                clusters_valor[k] = canonical[k]

        # --- Bloque EVALUACION ---
        evaluacion_valor = {}
        for k in [K.EST_MATRIZ_CRITERIOS, K.EST_MATRIZ_EVALUACION, K.EST_MATRIZ_RANKING, K.EST_SENSIBILIDAD]:
            if canonical.get(k):
                evaluacion_valor[k] = canonical[k]

        # --- Bloque SELECCION ---
        seleccion_valor = {}
        for k in [K.EST_SELECCIONADA_ID, K.EST_SELECCIONADA_NOMBRE, K.EST_SELECCIONADA_RESUMEN,
                   K.EST_SELECCIONADA_JUSTIFICACION, K.EST_RIESGOS, K.EST_SUPUESTOS]:
            if canonical.get(k):
                seleccion_valor[k] = canonical[k]

        # --- Bloque SCOPE ---
        scope_valor = {}
        for k in [K.EST_SCOPE_DENTRO, K.EST_SCOPE_FUERA, K.EST_SCOPE_SUPUESTOS,
                   K.EST_EXCLUIDA_01, K.EST_EXCLUIDA_02]:
            if canonical.get(k):
                scope_valor[k] = canonical[k]

        # --- Bloque LOGICA_BORRADOR ---
        logica_valor = {}
        for k in [K.EST_LOGICA_OG, K.EST_LOGICA_OE,
                   K.EST_LOGICA_R1, K.EST_LOGICA_R2, K.EST_LOGICA_R3,
                   K.EST_LOGICA_R4, K.EST_LOGICA_R5, K.EST_LOGICA_SUPUESTOS]:
            if canonical.get(k):
                logica_valor[k] = canonical[k]

        data_section = {
            'CLUSTERS': {
                'tag': 'estrategia_clusters_alternativas',
                'descripcion': 'Clusters tematicos de objetivos agrupados y 3 alternativas de intervencion formuladas a partir del arbol de objetivos',
                'narrative_hint': 'Para seccion de analisis de alternativas del documento. Muestra el proceso de identificacion de opciones de intervencion.',
                'valor': clusters_valor,
            },
            'EVALUACION': {
                'tag': 'estrategia_evaluacion_multicriterio',
                'descripcion': 'Evaluacion multicriterio de alternativas: criterios con pesos, puntuaciones por alternativa, ranking final y analisis de sensibilidad',
                'narrative_hint': 'Justifica la seleccion de estrategia ante el financiador. Muestra rigor analitico en la decision.',
                'valor': evaluacion_valor,
            },
            'SELECCION': {
                'tag': 'estrategia_seleccionada_justificacion',
                'descripcion': 'Estrategia seleccionada: identificador, nombre, resumen ejecutivo, justificacion tecnica, riesgos principales y supuestos criticos',
                'narrative_hint': 'Dato central del proyecto. Todos los agentes downstream (A08-A20) parten de esta seleccion. A20 la copia en seccion de estrategia.',
                'valor': seleccion_valor,
            },
            'SCOPE': {
                'tag': 'estrategia_alcance_exclusiones',
                'descripcion': 'Alcance del proyecto: objetivos dentro y fuera del scope, supuestos de alcance, y alternativas descartadas con justificacion',
                'narrative_hint': 'Define los limites de la intervencion. A08 solo trabaja dentro del scope. Las exclusiones documentan decisiones de diseno.',
                'valor': scope_valor,
            },
            'LOGICA_BORRADOR': {
                'tag': 'estrategia_logica_intervencion_borrador',
                'descripcion': 'Borrador de logica de intervencion: Objetivo General, Objetivo Especifico, hasta 5 resultados esperados con actividades indicativas y supuestos',
                'narrative_hint': 'A08 lo refina y completa con IOV, FdV, linea base, metas, actividades detalladas y presupuesto.',
                'valor': logica_valor,
            },
        }

        # --- Narrative ---
        nombre = canonical.get(K.EST_SELECCIONADA_NOMBRE, '')
        resumen = canonical.get(K.EST_SELECCIONADA_RESUMEN, '')
        n_criterios = len([k for k in [K.EST_MATRIZ_CRITERIOS] if canonical.get(k)])
        # Count actual criteria from the criteria string
        criterios_str = canonical.get(K.EST_MATRIZ_CRITERIOS, '')
        if criterios_str:
            n_criterios = criterios_str.count('=')
        scope_dentro = canonical.get(K.EST_SCOPE_DENTRO, '')
        narrative_content = (
            f"Estrategia seleccionada: {nombre}. {resumen}. "
            f"Evaluada con {n_criterios} criterios. Alcance: {scope_dentro}."
        ) if nombre else 'Sin datos disponibles.'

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
