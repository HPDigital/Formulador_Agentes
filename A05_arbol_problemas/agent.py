"""Agente A04: Arbol de Problemas.

Deriva el arbol de problemas a partir del problema central:
- 5 causas directas (CD)
- 5 causas estructurales (CE)
- 5 consecuencias directas (CSD)
- 5 consecuencias indirectas (CSI)
"""
import json
import logging
import re
import time
from pathlib import Path

from canonical_keys import K
from ai_service import get_ai_service
from validate import validate

# --- shared/ portable import ---
try:
    _sys_path = str(Path(__file__).resolve().parent.parent)
    import sys as _sys
    _sys.path.insert(0, _sys_path)
    from shared.sanitizer import sanitize as _sanitize
    from shared.semantic_validator import validate_coherence as _validate_coherence
    from shared.semantic_validator import build_retry_feedback as _build_retry_feedback
    _HAS_SHARED = True
except ImportError:
    _HAS_SHARED = False
    _sanitize = None
    _validate_coherence = None
    _build_retry_feedback = None

logger = logging.getLogger(__name__)

MAX_RETRIES = 2

BASE_SYSTEM_PROMPT = """\
Eres un consultor experto en PCM (Project Cycle Management) con mas de 20 anios \
de experiencia formulando arboles de problemas para proyectos de cooperacion \
internacional. Tu especialidad es la construccion de arboles de problemas \
rigurosos siguiendo la metodologia del Marco Logico.

Tu tarea es construir un arbol de problemas completo a partir del problema \
central proporcionado.

REGLAS ESTRICTAS:

REGLA C1 (Enunciado): Cada causa y consecuencia debe describir una situacion \
negativa EXISTENTE, no la ausencia de una solucion. Debe estar redactada como \
oracion con verbo en presente indicativo.

REGLA C2 (Palabras Prohibidas): Las siguientes palabras/frases estan PROHIBIDAS \
en CUALQUIER enunciado del arbol:
implementar, construir, capacitar, dotar, instalar, crear, establecer, \
desarrollar, mejorar, fortalecer, ejecutar, realizar.

Tambien esta PROHIBIDO comenzar cualquier enunciado con:
"Falta de", "No existe", "No hay", "Ausencia de", "Carencia de", \
"Inexistencia de", "Se necesita", "Se requiere", "Sin acceso a", \
"No se cuenta con", "No se dispone de".

EXCEPCION: "Insuficiente/bajo/limitado" + dato cuantitativo SI es valido.

REGLA C8 (Estructura): El arbol debe tener EXACTAMENTE:
- 5 causas directas (CD): causas inmediatas del problema central
- 5 causas estructurales (CE): causas profundas/raiz (CE_01 explica CD_01, etc.)
- 5 consecuencias directas (CSD): efectos inmediatos del problema central
- 5 consecuencias indirectas (CSI): efectos de largo plazo (CSI_01 deriva de CSD_01, etc.)

REGLA C8b (Extension): Cada CD/CE/CSD/CSI debe tener MAXIMO 15 palabras.
PROB_PC debe tener entre 25 y 40 palabras.
PROB_PC_AMPLIADO debe tener entre 60 y 100 palabras.

RELACIONES CAUSA-EFECTO:
- Cada CE explica la CD del mismo numero (CE_01 → CD_01)
- Cada CD contribuye directamente al problema central
- Cada CSD es un efecto directo del problema central
- Cada CSI es un impacto de largo plazo de la CSD del mismo numero (CSD_01 → CSI_01)

Responde UNICAMENTE con JSON valido. Sin texto antes ni despues. Sin markdown code blocks.
Las claves DEBEN ser exactamente:
{
    "PROB_PC": "problema central (25-40 palabras)",
    "PROB_PC_AMPLIADO": "problema central ampliado (60-100 palabras)",
    "PROB_CD_01": "causa directa 1 (max 15 palabras)",
    "PROB_CD_02": "causa directa 2",
    "PROB_CD_03": "causa directa 3",
    "PROB_CD_04": "causa directa 4",
    "PROB_CD_05": "causa directa 5",
    "PROB_CE_01": "causa estructural de CD_01 (max 15 palabras)",
    "PROB_CE_02": "causa estructural de CD_02",
    "PROB_CE_03": "causa estructural de CD_03",
    "PROB_CE_04": "causa estructural de CD_04",
    "PROB_CE_05": "causa estructural de CD_05",
    "PROB_CSD_01": "consecuencia directa 1 (max 15 palabras)",
    "PROB_CSD_02": "consecuencia directa 2",
    "PROB_CSD_03": "consecuencia directa 3",
    "PROB_CSD_04": "consecuencia directa 4",
    "PROB_CSD_05": "consecuencia directa 5",
    "PROB_CSI_01": "consecuencia sistemica de CSD_01 (max 15 palabras)",
    "PROB_CSI_02": "consecuencia sistemica de CSD_02",
    "PROB_CSI_03": "consecuencia sistemica de CSD_03",
    "PROB_CSI_04": "consecuencia sistemica de CSD_04",
    "PROB_CSI_05": "consecuencia sistemica de CSD_05"
}
"""

# Solo el skill unificado — los 6 fragmentados legacy dejan de cargarse
SKILL_FILES = [
    'skill_a04_arbol_problemas.md',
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


class AgentArbolProblemas:
    """Agente A04: construye el arbol de problemas."""

    AGENT_ID = 'A05'
    AGENT_NAME = 'Arbol de Problemas'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que construye el arbol de problemas del proyecto. Identifica el problema central, sus causas directas e indirectas (5+5), y sus consecuencias directas e indirectas (5+5) siguiendo la regla C7/C8. Genera la estructura logica de causa-efecto que sustenta el Marco Logico. Buscar cuando se necesite justificacion del problema, cadena causal, o diagnostico situacional."
    AGENT_ROLE_TAGS = ["arbol de problemas", "causa-efecto", "diagnostico", "problema central", "causas directas", "causas indirectas", "efectos", "consecuencias"]
    NARRATIVE_PLACEHOLDER = "{{PROBLEM_TREE_ANALYSIS}}"
    MEMORY_FILENAME = "arbol_problemas"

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
        """A04 no tiene preguntas al usuario; todo se deriva de agentes upstream."""
        return []

    def validate(self, canonical_data):
        """Valida el arbol. Retorna lista de errores (legacy interface)."""
        report = validate(canonical_data)
        return report['blocking_errors'] + report['warnings']

    def validate_detailed(self, canonical_data):
        """Valida el arbol con separacion errores/warnings."""
        return validate(canonical_data)

    def is_ready(self, project_id):
        """Verifica disponibilidad de inputs via busqueda semantica."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id):
        _, missing = self._resolve_inputs(project_id)
        return missing

    def _load_upstream(self, project_id, user_inputs=None):
        """Carga datos obligatorios + opcionales + semanticos del upstream."""
        upstream = self.store.get_keys(project_id, self.REQUIRES)

        # Cargar TODOS los datos disponibles para buscar claves semanticas
        all_data = self.store.get_all_canonical(project_id)

        # Cargar claves de REQUIRES_SEMANTIC (codigo_preferido)
        for req in K.REQUIRES_SEMANTIC:
            pref = req.get('codigo_preferido', '')
            keys = pref if isinstance(pref, list) else [pref] if pref else []
            for pref_key in keys:
                if pref_key and pref_key in all_data and pref_key not in upstream:
                    upstream[pref_key] = all_data[pref_key]

        # Cargar campos opcionales que enriquecen el contexto
        for key in K.OPTIONAL:
            # CONV_013 se excluye del contexto LLM (firewall)
            # Se usa solo en semantic_validator como campo gravitacional
            if key == 'CONV_013':
                continue
            if key in all_data:
                upstream[key] = all_data[key]

        # user_inputs puede llenar gaps
        if user_inputs:
            for key, val in user_inputs.items():
                if key not in upstream or not upstream[key]:
                    upstream[key] = val

        return upstream

    def _build_user_message(self, upstream_data, retry_feedback=None):
        """Construye el mensaje de usuario para el LLM con anclaje semantico."""
        problema_corto = upstream_data.get('DEL_014', '')
        problema_ampliado = upstream_data.get('DEL_015', '')

        user_msg = (
            '================================================================\n'
            'PROBLEMA CENTRAL — NO MODIFICABLE\n'
            '================================================================\n'
            f'{problema_corto}\n\n'
            f'PROBLEMA AMPLIADO:\n{problema_ampliado}\n'
            '================================================================\n\n'
            'INSTRUCCION CRITICA: Construye el arbol de problemas '
            'EXCLUSIVAMENTE a partir de este problema central.\n'
            'Las causas y consecuencias DEBEN ser especificas a este problema.\n'
            'NO reinterpretes. NO amplies el alcance. NO cambies el tema.\n\n'
        )

        # Contexto geográfico y poblacional (NO temático)
        contexto_items = []
        for label, key in [
            ('Pais', 'PROY_005'),
            ('Zona', 'DEL_005'),
            ('Poblacion total', 'DEL_007'),
            ('Beneficiarios directos', 'DEL_008'),
        ]:
            val = upstream_data.get(key, '')
            if val:
                contexto_items.append(f'- {label}: {val}')

        if contexto_items:
            user_msg += 'CONTEXTO GEOGRAFICO Y POBLACIONAL:\n'
            user_msg += '\n'.join(contexto_items)
            user_msg += '\n\n'

        # CONV_013 ya NO se inyecta aqui (firewall)
        # Se usa solo en semantic_validator como campo gravitacional

        if retry_feedback:
            user_msg += f'\nCORRECCION REQUERIDA:\n{retry_feedback}\n'

        return user_msg

    def _call_llm(self, user_msg):
        """Llama al LLM con el system prompt y el mensaje de usuario."""
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_msg},
        ]
        return self.ai.generate(messages, max_tokens=3000, temperature=0.4)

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
            return None

    def execute(self, project_id, user_inputs=None):
        """Ejecuta el agente con mecanismo de reintento."""
        start_time = time.time()
        total_tokens = 0
        total_latency = 0
        all_warnings = []
        last_error = None

        # 1. Cargar datos upstream (obligatorios + opcionales)
        upstream = self._load_upstream(project_id, user_inputs)
        missing = [k for k in self.REQUIRES if k not in upstream or not upstream[k]]
        if missing:
            return {
                'success': False,
                'canonical_data': {},
                'errors': [f'Faltan datos upstream obligatorios: {missing}'],
                'warnings': [],
                'tokens_used': 0,
                'latency_ms': int((time.time() - start_time) * 1000),
                'keys_produced': [],
                'keys_count': 0,
            }

        # 2. Loop de reintento
        for attempt in range(1, MAX_RETRIES + 1):
            user_msg = self._build_user_message(upstream, retry_feedback=last_error)
            llm_result = self._call_llm(user_msg)
            total_tokens += llm_result.tokens_in + llm_result.tokens_out
            total_latency += llm_result.latency_ms

            if not llm_result.success:
                last_error = (
                    f'INTENTO {attempt} FALLO — Error LLM: {llm_result.error}. '
                    f'Responde SOLO con JSON valido, sin texto adicional.'
                )
                if attempt < MAX_RETRIES:
                    logger.warning('A04 intento %d fallo (LLM error), reintentando...', attempt)
                    continue
                return {
                    'success': False,
                    'canonical_data': {},
                    'errors': [last_error],
                    'warnings': [],
                    'tokens_used': total_tokens,
                    'latency_ms': total_latency,
                    'keys_produced': [],
                    'keys_count': 0,
                }

            # Parsear JSON
            llm_data = self._parse_llm_response(llm_result.content)
            if not llm_data:
                last_error = (
                    f'INTENTO {attempt} FALLO — JSON malformado. '
                    f'Responde SOLO con JSON valido, sin texto adicional.'
                )
                if attempt < MAX_RETRIES:
                    logger.warning('A04 intento %d fallo (JSON parse), reintentando...', attempt)
                    continue
                return {
                    'success': False,
                    'canonical_data': {},
                    'errors': [last_error],
                    'warnings': [],
                    'tokens_used': total_tokens,
                    'latency_ms': total_latency,
                    'keys_produced': [],
                    'keys_count': 0,
                }

            # Construir canonical directamente (keys ya alineadas)
            canonical = {}
            # Problema central: preferir upstream, fallback a LLM
            canonical[K.PROB_PC] = upstream.get('DEL_014', llm_data.get(K.PROB_PC, ''))
            canonical[K.PROB_PC_AMPLIADO] = upstream.get('DEL_015', llm_data.get(K.PROB_PC_AMPLIADO, ''))
            # Items del arbol: passthrough directo
            for key in K.ITEM_KEYS:
                val = llm_data.get(key, '')
                if val:
                    canonical[key] = val

            # --- Post-procesamiento shared (portable) ---
            if _HAS_SHARED and _sanitize:
                canonical_clean, sanitize_warns = _sanitize(canonical)
                canonical.update(canonical_clean)
                all_warnings.extend(sanitize_warns)

            if _HAS_SHARED and _validate_coherence:
                anchor = upstream.get('DEL_014', '')
                gravity = {}
                all_data_full = self.store.get_all_canonical(project_id)
                conv_013 = all_data_full.get('CONV_013', '')
                if conv_013:
                    if isinstance(conv_013, dict) and 'value' in conv_013:
                        conv_013 = conv_013['value']
                    gravity['CONV_013'] = str(conv_013)

                target_keys = [k for k in canonical if k.startswith('PROB_')]
                score, sem_errors, sem_warns = _validate_coherence(
                    canonical, anchor,
                    gravity_fields=gravity,
                    target_keys=target_keys,
                    geo_anchor=upstream.get('DEL_005', ''),
                )
                all_warnings.extend(sem_warns)

                if sem_errors and attempt < MAX_RETRIES and _build_retry_feedback:
                    retry_fb = _build_retry_feedback(score, anchor, canonical, target_keys)
                    if retry_fb:
                        logger.warning('Coherencia baja (%.2f), reintentando...', score)
                        last_error = retry_fb
                        continue
                all_warnings.extend(sem_errors)

            # 3. Validar con separacion errores/warnings
            report = validate(canonical)

            if not report['blocking_errors']:
                all_warnings.extend(report['warnings'])
                if attempt > 1:
                    logger.info('A04 exito en intento %d', attempt)
                return {
                    'success': True,
                    'canonical_data': canonical,
                    'errors': [],
                    'warnings': all_warnings,
                    'tokens_used': total_tokens,
                    'latency_ms': total_latency,
                    'keys_produced': list(canonical.keys()),
                    'keys_count': len(canonical),
                    'attempt': attempt,
                    'passed': report['passed'],
                }

            # Hay errores bloqueantes → preparar feedback para reintento
            last_error = (
                f'INTENTO {attempt} FALLO — Errores: '
                + '; '.join(report['blocking_errors'])
                + '. Corrige SOLO estos problemas y vuelve a generar el JSON completo.'
            )
            all_warnings.extend(report['warnings'])

            if attempt < MAX_RETRIES:
                logger.warning('A04 intento %d fallo (validacion), reintentando...', attempt)

        # Agotados los reintentos
        return {
            'success': False,
            'canonical_data': canonical if 'canonical' in dir() else {},
            'errors': [last_error],
            'warnings': all_warnings,
            'tokens_used': total_tokens,
            'latency_ms': total_latency,
            'keys_produced': list(canonical.keys()) if 'canonical' in dir() else [],
            'keys_count': len(canonical) if 'canonical' in dir() else 0,
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG con 5 bloques semanticos.

        Produce 5 bloques granulares para busqueda RAG precisa:
        - PROBLEMA_CENTRAL: problema central + version ampliada
        - CAUSAS_DIRECTAS: 5 causas directas como lista
        - CAUSAS_ESTRUCTURALES: 5 causas estructurales como lista
        - CONSECUENCIAS_DIRECTAS: 5 consecuencias directas como lista
        - CONSECUENCIAS_INDIRECTAS: 5 consecuencias sistemicas como lista
        """
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # ── 5 bloques semanticos ──
        data_section = {}

        data_section['PROBLEMA_CENTRAL'] = {
            'tag': 'problema_central_diagnostico',
            'descripcion': ('Problema central del proyecto formulado como situacion '
                            'negativa existente, con version ampliada que incluye '
                            'datos cuantitativos y contexto'),
            'narrative_hint': ('Ancla de toda la formulacion. A06 lo invierte a '
                               'objetivo central. A09 vincula actores. A17 lo usa '
                               'para justificaciones. Es el dato mas citado del '
                               'sistema.'),
            'valor': {
                'problema_central': canonical.get(K.PROB_PC),
                'problema_ampliado': canonical.get(K.PROB_PC_AMPLIADO),
            },
        }

        # Causas directas
        causas_directas = []
        for i in range(1, 6):
            val = canonical.get(f'PROB_CD_{i:02d}')
            if val:
                causas_directas.append({'id': f'PROB_CD_{i:02d}', 'texto': val})
        data_section['CAUSAS_DIRECTAS'] = {
            'tag': 'problema_causas_directas',
            'descripcion': ('5 causas directas del problema central: primer nivel '
                            'causal que el proyecto puede abordar directamente'),
            'narrative_hint': ('Se invierten a medios directos en A06. Cada actor en '
                               'A09 debe percibir al menos una causa. A08 deriva '
                               'resultados de estas causas.'),
            'valor': causas_directas,
        }

        # Causas estructurales
        causas_estructurales = []
        for i in range(1, 6):
            val = canonical.get(f'PROB_CE_{i:02d}')
            if val:
                causas_estructurales.append({'id': f'PROB_CE_{i:02d}', 'texto': val})
        data_section['CAUSAS_ESTRUCTURALES'] = {
            'tag': 'problema_causas_estructurales',
            'descripcion': ('5 causas estructurales o raiz del problema: segundo '
                            'nivel causal, factores profundos que perpetuan el '
                            'problema'),
            'narrative_hint': ('Se invierten a medios indirectos en A06. Fundamentan '
                               'la justificacion tecnica en A17. Orientan la '
                               'sostenibilidad del proyecto.'),
            'valor': causas_estructurales,
        }

        # Consecuencias directas
        consecuencias_directas = []
        for i in range(1, 6):
            val = canonical.get(f'PROB_CSD_{i:02d}')
            if val:
                consecuencias_directas.append({'id': f'PROB_CSD_{i:02d}', 'texto': val})
        data_section['CONSECUENCIAS_DIRECTAS'] = {
            'tag': 'problema_consecuencias_directas',
            'descripcion': ('5 consecuencias directas del problema: efectos '
                            'inmediatos observables en la poblacion afectada'),
            'narrative_hint': ('Se invierten a fines directos en A06. Justifican el '
                               'impacto esperado del proyecto.'),
            'valor': consecuencias_directas,
        }

        # Consecuencias indirectas / sistemicas
        consecuencias_indirectas = []
        for i in range(1, 6):
            val = canonical.get(f'PROB_CSI_{i:02d}')
            if val:
                consecuencias_indirectas.append({'id': f'PROB_CSI_{i:02d}', 'texto': val})
        data_section['CONSECUENCIAS_INDIRECTAS'] = {
            'tag': 'problema_consecuencias_sistemicas',
            'descripcion': ('5 consecuencias sistemicas de largo plazo: impactos '
                            'indirectos a nivel regional o nacional'),
            'narrative_hint': ('Se invierten a fines indirectos en A06. Vinculan el '
                               'proyecto con ODS y politicas nacionales.'),
            'valor': consecuencias_indirectas,
        }

        # ── Narrative summary ──
        prob_pc = canonical.get(K.PROB_PC, '')
        first_cd = canonical.get(K.PROB_CD_01, '')
        first_ce = canonical.get(K.PROB_CE_01, '')
        first_csd = canonical.get(K.PROB_CSD_01, '')
        first_csi = canonical.get(K.PROB_CSI_01, '')

        summary_parts = []
        if prob_pc:
            summary_parts.append(f"Problema: {prob_pc}")
        if first_cd:
            summary_parts.append(f"Causa directa 1: {first_cd}")
        if first_ce:
            summary_parts.append(f"Causa estructural 1: {first_ce}")
        if first_csd:
            summary_parts.append(f"Consecuencia directa 1: {first_csd}")
        if first_csi:
            summary_parts.append(f"Consecuencia sistemica 1: {first_csi}")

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
