"""Agente A05 — Arbol de Objetivos.

Arquitectura de 3 pasos LLM secuenciales:
  Paso 1: Inversion del arbol de problemas (medios, fines, objetivo central)
  Paso 2: Analisis de alternativas y seleccion de estrategia
  Paso 3: Formulacion OG/OEs + supuestos + temas transversales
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
from validate import validate_paso1, validate_paso2, validate_paso3, validate_full

logger = logging.getLogger(__name__)

MAX_RETRIES = 2

# ── Skill loading ──────────────────────────────────────────

SKILL_FILES = [
    'skill_a05_arbol_objetivos.md',
]


def _load_skill() -> str:
    """Carga el skill unificado."""
    skills_dir = Path(__file__).resolve().parent / 'skills'
    fragments = []
    for filename in SKILL_FILES:
        path = skills_dir / filename
        if path.exists():
            fragments.append(path.read_text(encoding='utf-8').strip())
    return '\n\n'.join(fragments)


SKILL_CONTENT = _load_skill()

# ── System prompts por paso ────────────────────────────────

SYSTEM_PROMPT_PASO1 = f"""\
Eres un consultor experto en PCM (Project Cycle Management) con mas de 20 anios \
de experiencia. Tu tarea es INVERTIR un arbol de problemas en un arbol de objetivos.

REGLAS DE INVERSION:
1. El problema central → Objetivo Central (estado positivo deseado)
2. Cada Causa Directa (CD) → Medio Directo (MD) — inversion positiva
3. Cada Causa Estructural (CE) → Medio Indirecto (MI) — inversion positiva
4. Cada Consecuencia Directa (CSD) → Fin Directo (FD) — inversion positiva
5. Cada Consecuencia Sistemica (CSI) → Fin Indirecto (FI) — inversion positiva

REGLAS DE FORMULACION:
- Cada elemento invertido DEBE ser un ESTADO ALCANZADO, nunca una accion/proceso.
- CORRECTO: "Los rendimientos agricolas se han incrementado un 35%"
- INCORRECTO: "Incrementar los rendimientos agricolas" (esto es actividad)
- Evitar absolutismos. Usar metas realistas y graduales.
- La inversion debe ser 1:1 con el arbol de problemas (MD_01 invierte CD_01, etc.)

VALIDACION MEDIOS-FINES:
- Verificar cada par vertical con tests de causalidad, necesidad y suficiencia.
- Documentar la evaluacion en OBJ_VALIDACION_MF y OBJ_SUFICIENCIA_EVAL.

Responde UNICAMENTE con JSON valido. Sin texto antes ni despues. Sin markdown code blocks.
Las claves DEBEN ser exactamente:
{{
  "OBJ_001": "Objetivo central",
  "OBJ_MD_01": "Medio directo 1 (inversion de CD_01)",
  "OBJ_MD_02": "...", "OBJ_MD_03": "...", "OBJ_MD_04": "...", "OBJ_MD_05": "...",
  "OBJ_MI_01": "Medio indirecto 1 (inversion de CE_01)",
  "OBJ_MI_02": "...", "OBJ_MI_03": "...", "OBJ_MI_04": "...", "OBJ_MI_05": "...",
  "OBJ_FD_01": "Fin directo 1 (inversion de CSD_01)",
  "OBJ_FD_02": "...", "OBJ_FD_03": "...", "OBJ_FD_04": "...", "OBJ_FD_05": "...",
  "OBJ_FI_01": "Fin indirecto 1 (inversion de CSI_01)",
  "OBJ_FI_02": "...", "OBJ_FI_03": "...", "OBJ_FI_04": "...", "OBJ_FI_05": "...",
  "OBJ_VALIDACION_MF": "Evaluacion de coherencia medios-fines...",
  "OBJ_SUFICIENCIA_EVAL": "Evaluacion de suficiencia del conjunto..."
}}

MARCO OPERATIVO:
{SKILL_CONTENT}
"""

SYSTEM_PROMPT_PASO2 = f"""\
Eres un consultor experto en PCM. Tu tarea es analizar alternativas de intervencion \
y seleccionar la estrategia optima a partir de los medios directos del arbol de objetivos.

PROCEDIMIENTO:
1. Agrupar los medios directos en 2-3 familias logicas (clusters de intervencion).
2. Formular 2-3 estrategias alternativas (cada una combina distintos medios directos).
3. Evaluar cada estrategia con 5 criterios (escala 1-5):
   - PERTINENCIA: alineacion con convocatoria
   - VIABILIDAD: realismo para 3-5 anios
   - IMPACTO: contribucion al objetivo central
   - SOSTENIBILIDAD: permanencia post-proyecto
   - CAPACIDAD: experiencia de la ONG
4. Seleccionar la optima y justificar.

Responde UNICAMENTE con JSON valido. Sin texto antes ni despues.
Las claves DEBEN ser exactamente:
{{
  "OBJ_ESTRATEGIA_01": "Nombre: [nombre]. Medios incluidos: [...]. Enfoque: [...]. Evaluacion: pertinencia=[1-5], viabilidad=[1-5], impacto=[1-5], sostenibilidad=[1-5], capacidad=[1-5]. Total=[suma].",
  "OBJ_ESTRATEGIA_02": "[mismo formato]",
  "OBJ_ESTRATEGIA_03": "[mismo formato, o vacio si solo 2]",
  "OBJ_ESTRATEGIA_SEL": "Estrategia seleccionada: [01/02/03]. Medios incluidos: [...]. Medios excluidos: [...].",
  "OBJ_ESTRATEGIA_JUST": "Justificacion en 3-5 oraciones..."
}}

MARCO OPERATIVO:
{SKILL_CONTENT}
"""

SYSTEM_PROMPT_PASO3 = f"""\
Eres un consultor experto en PCM. Tu tarea es formular el Objetivo General (OG), \
los Objetivos Especificos (OEs), los supuestos, exclusiones y temas transversales.

REGLAS OG:
- Formula: "Contribuir a [mejora] de [grupo meta] en [zona]"
- Si la convocatoria exige otra formula, usar la del financiador.
- Maximo 25 palabras. Se deriva del objetivo central del arbol.
- NO es copia del objetivo central; es su elevacion al nivel de impacto.

REGLAS OEs:
- Se derivan de los medios directos INCLUIDOS en la estrategia seleccionada.
- Verbos PERMITIDOS: reducir, incrementar, aumentar, disminuir, ampliar, mejorar, fortalecer, promover.
- Verbos PROHIBIDOS: implementar, construir, ejecutar, realizar, capacitar, instalar, desarrollar.
- Maximo 25 palabras cada OE. Minimo 2 OEs, maximo 5.
- Cada OE debe ser medible (SMART).
- Documentar trazabilidad OE → MD.

SUPUESTOS: 3-5 condiciones externas positivas, criticas, probables.
EXCLUIDOS: medios no incluidos en la estrategia, con justificacion.
TRANSVERSALES: evaluacion breve (2-3 oraciones) de genero, ambiente, inclusion.

Responde UNICAMENTE con JSON valido. Sin texto antes ni despues.
Las claves DEBEN ser exactamente:
{{
  "OBJ_OG": "Contribuir a ...",
  "OBJ_OE_01": "OE 1 (max 25 palabras)", "OBJ_OE_02": "...",
  "OBJ_OE_03": "...", "OBJ_OE_04": "", "OBJ_OE_05": "",
  "OBJ_TRAZA_OE_01": "Derivado de MD_XX: ...", "OBJ_TRAZA_OE_02": "...",
  "OBJ_TRAZA_OE_03": "...", "OBJ_TRAZA_OE_04": "", "OBJ_TRAZA_OE_05": "",
  "OBJ_SUPUESTO_01": "...", "OBJ_SUPUESTO_02": "...", "OBJ_SUPUESTO_03": "...",
  "OBJ_SUPUESTO_04": "", "OBJ_SUPUESTO_05": "",
  "OBJ_EXCLUIDO_01": "...", "OBJ_EXCLUIDO_02": "", "OBJ_EXCLUIDO_03": "",
  "OBJ_TRANSV_GENERO": "Evaluacion genero...",
  "OBJ_TRANSV_AMBIENTE": "Evaluacion ambiental...",
  "OBJ_TRANSV_INCLUSION": "Evaluacion inclusion..."
}}

MARCO OPERATIVO:
{SKILL_CONTENT}
"""


# ── Agent class ────────────────────────────────────────────

class AgentArbolObjetivos:
    """Agente A05: construye el arbol de objetivos en 3 pasos LLM."""

    AGENT_ID = 'A06'
    AGENT_NAME = 'Arbol de Objetivos'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que transforma el arbol de problemas en arbol de objetivos. Genera el objetivo general, objetivos especificos, medios y fines del proyecto. Los medios corresponden a las causas invertidas y los fines a las consecuencias convertidas en estados positivos. Buscar cuando se necesiten los objetivos del proyecto, la logica de intervencion, o la estructura de medios-fines."
    AGENT_ROLE_TAGS = ["arbol de objetivos", "objetivo general", "objetivos especificos", "medios", "fines", "logica de intervencion"]
    NARRATIVE_PLACEHOLDER = "{{OBJECTIVES_TREE}}"
    MEMORY_FILENAME = "arbol_objetivos"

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
        """Legacy interface: returns flat list of all errors + warnings."""
        report = validate_full(canonical)
        return report['blocking_errors'] + report['warnings']

    def validate_detailed(self, canonical: dict[str, Any]) -> dict:
        """Returns structured validation with blocking_errors/warnings/passed."""
        return validate_full(canonical)

    # ── JSON parsing ──

    def _parse_response(self, content: str) -> dict | None:
        """Parsea la respuesta JSON del LLM."""
        content = content.strip()
        # Remove markdown code blocks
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

    # ── LLM call with retry ──

    def _call_llm_with_retry(self, system_prompt: str, user_msg: str,
                             valid_keys: list[str], validate_fn,
                             max_tokens: int = 4000) -> dict:
        """Ejecuta una llamada LLM con retry y validacion."""
        total_tokens = 0
        total_latency = 0
        last_error = None

        for attempt in range(1, MAX_RETRIES + 1):
            # Build message with optional retry feedback
            full_user_msg = user_msg
            if last_error:
                full_user_msg += f'\n\n## CORRECCION REQUERIDA\n{last_error}\n'

            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': full_user_msg},
            ]

            llm_result = self.ai.generate(messages, max_tokens=max_tokens, temperature=0.3)
            total_tokens += llm_result.tokens_in + llm_result.tokens_out
            total_latency += llm_result.latency_ms

            if not llm_result.success:
                last_error = (
                    f'INTENTO {attempt} FALLO — Error LLM: {llm_result.error}. '
                    f'Responde SOLO con JSON valido.'
                )
                if attempt < MAX_RETRIES:
                    logger.warning('A05 intento %d fallo (LLM error), reintentando...', attempt)
                    continue
                return {
                    'success': False, 'canonical_data': {},
                    'errors': [last_error], 'warnings': [],
                    'tokens_used': total_tokens, 'latency_ms': total_latency,
                }

            parsed = self._parse_response(llm_result.content)
            if not parsed:
                last_error = (
                    f'INTENTO {attempt} FALLO — JSON malformado. '
                    f'Responde SOLO con JSON valido, sin texto adicional.'
                )
                if attempt < MAX_RETRIES:
                    logger.warning('A05 intento %d fallo (JSON parse), reintentando...', attempt)
                    continue
                return {
                    'success': False, 'canonical_data': {},
                    'errors': [last_error], 'warnings': [],
                    'tokens_used': total_tokens, 'latency_ms': total_latency,
                }

            # Filter to valid keys only
            canonical = {}
            for key in valid_keys:
                val = parsed.get(key, '')
                if val is not None:
                    canonical[key] = val if val else ''

            # Validate
            report = validate_fn(canonical)

            if not report['blocking_errors']:
                if attempt > 1:
                    logger.info('A05 exito en intento %d', attempt)
                return {
                    'success': True, 'canonical_data': canonical,
                    'errors': [], 'warnings': report['warnings'],
                    'tokens_used': total_tokens, 'latency_ms': total_latency,
                    'passed': report['passed'], 'attempt': attempt,
                }

            last_error = (
                f'INTENTO {attempt} FALLO — Errores: '
                + '; '.join(report['blocking_errors'])
                + '. Corrige SOLO estos problemas y regenera el JSON completo.'
            )
            if attempt < MAX_RETRIES:
                logger.warning('A05 intento %d fallo (validacion), reintentando...', attempt)

        return {
            'success': False, 'canonical_data': canonical if 'canonical' in dir() else {},
            'errors': [last_error], 'warnings': report.get('warnings', []) if 'report' in dir() else [],
            'tokens_used': total_tokens, 'latency_ms': total_latency,
        }

    # ── Upstream data loading ──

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

    # ── Paso 1: Inversion del arbol ──

    def _execute_paso1(self, project_id: str) -> dict:
        """Paso 1: Invierte arbol de problemas a arbol de objetivos."""
        upstream = self._load_upstream(project_id)

        # Build user message with full problem tree
        lines = ['ARBOL DE PROBLEMAS A INVERTIR:\n']
        lines.append(f'PROBLEMA CENTRAL:\n{upstream.get("PROB_PC", "")}')
        lines.append(f'\nPROBLEMA AMPLIADO:\n{upstream.get("PROB_PC_AMPLIADO", "")}')

        lines.append('\nCAUSAS DIRECTAS:')
        for i in range(1, 6):
            val = upstream.get(f'PROB_CD_0{i}', '')
            if val:
                lines.append(f'  CD_0{i}: {val}')

        lines.append('\nCAUSAS ESTRUCTURALES:')
        for i in range(1, 6):
            val = upstream.get(f'PROB_CE_0{i}', '')
            if val:
                lines.append(f'  CE_0{i}: {val}')

        lines.append('\nCONSECUENCIAS DIRECTAS:')
        for i in range(1, 6):
            val = upstream.get(f'PROB_CSD_0{i}', '')
            if val:
                lines.append(f'  CSD_0{i}: {val}')

        lines.append('\nCONSECUENCIAS SISTEMICAS:')
        for i in range(1, 6):
            val = upstream.get(f'PROB_CSI_0{i}', '')
            if val:
                lines.append(f'  CSI_0{i}: {val}')

        # Optional context
        ctx_parts = []
        for key, label in [('PROY_005', 'Pais'), ('DEL_005', 'Zona'),
                           ('DEL_007', 'Poblacion'), ('DEL_008', 'Beneficiarios'),
                           ('CONV_013', 'Sectores prioritarios')]:
            val = upstream.get(key, '')
            if isinstance(val, list):
                val = ', '.join(val)
            if val:
                ctx_parts.append(f'- {label}: {val}')
        if ctx_parts:
            lines.append('\nCONTEXTO:\n' + '\n'.join(ctx_parts))

        lines.append('\nInvierte este arbol completo. Responde SOLO con JSON valido.')

        return self._call_llm_with_retry(
            SYSTEM_PROMPT_PASO1, '\n'.join(lines),
            K.PASO1_KEYS, validate_paso1, max_tokens=4000,
        )

    # ── Paso 2: Analisis de alternativas ──

    def _execute_paso2(self, project_id: str, paso1_data: dict) -> dict:
        """Paso 2: Analiza alternativas y selecciona estrategia."""
        upstream = self._load_upstream(project_id)

        lines = ['MEDIOS DIRECTOS DEL ARBOL DE OBJETIVOS:\n']
        for i in range(1, 6):
            md = paso1_data.get(f'OBJ_MD_0{i}', '')
            if md:
                lines.append(f'  MD_0{i}: {md}')

        lines.append(f'\nOBJETIVO CENTRAL:\n{paso1_data.get("OBJ_001", "")}')

        # Context from call
        sectores = upstream.get('CONV_013', '')
        if isinstance(sectores, list):
            sectores = ', '.join(sectores)
        acciones = upstream.get('CONV_016', '')
        if isinstance(acciones, list):
            acciones = ', '.join(acciones)

        lines.append(f'\nCONTEXTO DE CONVOCATORIA:')
        if sectores:
            lines.append(f'- Sectores prioritarios: {sectores}')
        if acciones:
            lines.append(f'- Acciones elegibles: {acciones}')

        lines.append('\nFormula 2-3 estrategias, evalualas y selecciona la optima.')
        lines.append('Responde SOLO con JSON valido.')

        return self._call_llm_with_retry(
            SYSTEM_PROMPT_PASO2, '\n'.join(lines),
            K.PASO2_KEYS, validate_paso2, max_tokens=3000,
        )

    # ── Paso 3: Formulacion OG/OEs ──

    def _execute_paso3(self, project_id: str, paso1_data: dict,
                       paso2_data: dict) -> dict:
        """Paso 3: Formula OG, OEs, supuestos y transversales."""
        upstream = self._load_upstream(project_id)

        lines = ['DATOS PARA FORMULACION DE OBJETIVOS:\n']
        lines.append(f'OBJETIVO CENTRAL:\n{paso1_data.get("OBJ_001", "")}')

        lines.append('\nMEDIOS DIRECTOS:')
        for i in range(1, 6):
            md = paso1_data.get(f'OBJ_MD_0{i}', '')
            if md:
                lines.append(f'  MD_0{i}: {md}')

        lines.append('\nFINES DIRECTOS:')
        for i in range(1, 6):
            fd = paso1_data.get(f'OBJ_FD_0{i}', '')
            if fd:
                lines.append(f'  FD_0{i}: {fd}')

        lines.append(f'\nESTRATEGIA SELECCIONADA:\n{paso2_data.get("OBJ_ESTRATEGIA_SEL", "")}')
        lines.append(f'\nJUSTIFICACION:\n{paso2_data.get("OBJ_ESTRATEGIA_JUST", "")}')

        # Sufficiency evaluation from paso 1
        suf = paso1_data.get('OBJ_SUFICIENCIA_EVAL', '')
        if suf:
            lines.append(f'\nEVALUACION DE SUFICIENCIA:\n{suf}')

        # Context
        ctx_parts = []
        for key, label in [('PROY_005', 'Pais'), ('DEL_005', 'Zona'),
                           ('DEL_007', 'Poblacion'), ('DEL_008', 'Beneficiarios')]:
            val = upstream.get(key, '')
            if val:
                ctx_parts.append(f'- {label}: {val}')
        if ctx_parts:
            lines.append('\nCONTEXTO:\n' + '\n'.join(ctx_parts))

        lines.append('\nFormula OG (max 25 palabras, "Contribuir a..."), OEs (min 2, max 5),')
        lines.append('supuestos (3-5), exclusiones, y evaluacion de temas transversales.')
        lines.append('Responde SOLO con JSON valido.')

        result = self._call_llm_with_retry(
            SYSTEM_PROMPT_PASO3, '\n'.join(lines),
            K.PASO3_KEYS, validate_paso3, max_tokens=4000,
        )

        # Auto-correct OG if needed
        if result['success']:
            og = result['canonical_data'].get(K.OBJ_OG, '')
            if og and not og.lower().startswith('contribuir a'):
                result['canonical_data'][K.OBJ_OG] = f'Contribuir a {og[0].lower()}{og[1:]}'
                result['warnings'].append('OG auto-corregido: se agrego "Contribuir a"')

        return result

    # ── Public execute ──

    def execute(self, project_id: str, user_inputs: dict = None,
                paso: int = None) -> dict[str, Any]:
        """Ejecuta el agente en 3 pasos LLM secuenciales.

        Args:
            project_id: ID del proyecto
            user_inputs: No usado (A05 no requiere input)
            paso: Si se especifica, ejecuta solo ese paso (1, 2, o 3)
        """
        start_time = time.time()

        # Verify upstream
        if not self.is_ready(project_id):
            missing = self.get_missing_requirements(project_id)
            return {
                'success': False, 'canonical_data': {},
                'errors': [f'Faltan datos upstream: {missing}'],
                'warnings': [], 'tokens_used': 0,
                'latency_ms': int((time.time() - start_time) * 1000),
            }

        # ── PASO 1 ──
        if paso is None or paso == 1:
            paso1_result = self._execute_paso1(project_id)
            if not paso1_result['success']:
                paso1_result['latency_ms'] = int((time.time() - start_time) * 1000)
                return paso1_result
            if paso == 1:
                paso1_result['latency_ms'] = int((time.time() - start_time) * 1000)
                paso1_result['pasos_completados'] = 1
                return paso1_result
        else:
            # Load paso1 data from store for pasos 2/3
            all_data = self.store.get_all_canonical(project_id)
            paso1_result = {'canonical_data': {k: all_data.get(k, '') for k in K.PASO1_KEYS},
                            'warnings': [], 'tokens_used': 0}

        # ── PASO 2 ──
        if paso is None or paso == 2:
            paso2_result = self._execute_paso2(project_id, paso1_result['canonical_data'])
            if not paso2_result['success']:
                paso2_result['latency_ms'] = int((time.time() - start_time) * 1000)
                return paso2_result
            if paso == 2:
                paso2_result['latency_ms'] = int((time.time() - start_time) * 1000)
                paso2_result['pasos_completados'] = 2
                return paso2_result
        else:
            all_data = self.store.get_all_canonical(project_id)
            paso2_result = {'canonical_data': {k: all_data.get(k, '') for k in K.PASO2_KEYS},
                            'warnings': [], 'tokens_used': 0}

        # ── PASO 3 ──
        if paso is None or paso == 3:
            paso3_result = self._execute_paso3(
                project_id, paso1_result['canonical_data'],
                paso2_result['canonical_data'],
            )
            if not paso3_result['success']:
                paso3_result['latency_ms'] = int((time.time() - start_time) * 1000)
                return paso3_result
            if paso == 3:
                paso3_result['latency_ms'] = int((time.time() - start_time) * 1000)
                paso3_result['pasos_completados'] = 3
                return paso3_result

        # ── Merge all 3 results ──
        merged = {}
        merged.update(paso1_result['canonical_data'])
        merged.update(paso2_result['canonical_data'])
        merged.update(paso3_result['canonical_data'])

        total_tokens = (paso1_result.get('tokens_used', 0) +
                        paso2_result.get('tokens_used', 0) +
                        paso3_result.get('tokens_used', 0))

        all_warnings = (paso1_result.get('warnings', []) +
                        paso2_result.get('warnings', []) +
                        paso3_result.get('warnings', []))

        all_errors = []

        try:
            from shared.sanitizer import sanitize
            from shared.semantic_validator import validate_coherence

            canonical_clean, s_warns = sanitize(merged)
            merged.update(canonical_clean)
            all_warnings.extend(s_warns)

            upstream = self._load_upstream(project_id)
            prob_pc = upstream.get('PROB_PC', '')
            if prob_pc:
                score, sem_errs, sem_warns = validate_coherence(
                    merged, prob_pc,
                    target_keys=[k for k in merged if k.startswith('OBJ_')],
                )
                all_warnings.extend(sem_warns)
                if score < 0.3:
                    all_errors.extend(sem_errs)
        except ImportError:
            pass

        return {
            'success': len(all_errors) == 0,
            'canonical_data': merged,
            'errors': all_errors,
            'warnings': all_warnings,
            'tokens_used': total_tokens,
            'latency_ms': int((time.time() - start_time) * 1000),
            'pasos_completados': 3,
            'keys_produced': list(merged.keys()),
            'keys_count': len(merged),
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG con 6 bloques semanticos.

        Produce 6 bloques granulares para busqueda RAG precisa:
        - OBJETIVO_CENTRAL: objetivo central + validacion medios-fines
        - MEDIOS: medios directos e indirectos (inversion de causas)
        - FINES: fines directos e indirectos (inversion de consecuencias)
        - OG_OES: objetivo general, objetivos especificos, trazabilidad
        - SUPUESTOS_EXCLUIDOS: supuestos criticos y medios excluidos
        - TRANSVERSALES: genero, ambiente, inclusion
        """
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # ── 6 bloques semanticos ──
        data_section = {}

        data_section['OBJETIVO_CENTRAL'] = {
            'tag': 'objetivo_central_inversion',
            'descripcion': ('Objetivo central del proyecto: inversion positiva del '
                            'problema, con validacion de la logica medios-fines y '
                            'evaluacion de suficiencia'),
            'narrative_hint': ('Base para formular el OG en A08. Ancla del arbol de '
                               'objetivos. A07 parte de aqui para analizar '
                               'estrategias.'),
            'valor': {
                'objetivo_central': canonical.get(K.OBJ_CENTRAL),
                'validacion_medios_fines': canonical.get(K.OBJ_VALIDACION_MEDIOS_FINES),
                'suficiencia_eval': canonical.get(K.OBJ_SUFICIENCIA_EVAL),
            },
        }

        # Medios directos e indirectos
        medios_directos = []
        for i in range(1, 6):
            val = canonical.get(f'OBJ_MD_{i:02d}')
            if val:
                medios_directos.append({'id': f'OBJ_MD_{i:02d}', 'texto': val})
        medios_indirectos = []
        for i in range(1, 6):
            val = canonical.get(f'OBJ_MI_{i:02d}')
            if val:
                medios_indirectos.append({'id': f'OBJ_MI_{i:02d}', 'texto': val})
        data_section['MEDIOS'] = {
            'tag': 'objetivo_medios_directos_indirectos',
            'descripcion': ('Medios directos (inversion de causas directas) e '
                            'indirectos (inversion de causas estructurales): '
                            'soluciones propuestas para alcanzar el objetivo'),
            'narrative_hint': ('A07 los agrupa en clusters para analisis de '
                               'alternativas. A08 los transforma en resultados '
                               'esperados y actividades concretas.'),
            'valor': {
                'medios_directos': medios_directos,
                'medios_indirectos': medios_indirectos,
            },
        }

        # Fines directos e indirectos
        fines_directos = []
        for i in range(1, 6):
            val = canonical.get(f'OBJ_FD_{i:02d}')
            if val:
                fines_directos.append({'id': f'OBJ_FD_{i:02d}', 'texto': val})
        fines_indirectos = []
        for i in range(1, 6):
            val = canonical.get(f'OBJ_FI_{i:02d}')
            if val:
                fines_indirectos.append({'id': f'OBJ_FI_{i:02d}', 'texto': val})
        data_section['FINES'] = {
            'tag': 'objetivo_fines_directos_indirectos',
            'descripcion': ('Fines directos (inversion de consecuencias directas) e '
                            'indirectos (inversion de consecuencias sistemicas): '
                            'cambios positivos esperados'),
            'narrative_hint': ('Fundamentan el Objetivo General. Los fines indirectos '
                               'vinculan con ODS y politicas nacionales.'),
            'valor': {
                'fines_directos': fines_directos,
                'fines_indirectos': fines_indirectos,
            },
        }

        # OG y OEs con trazabilidad
        oes = {}
        oes['objetivo_general'] = canonical.get(K.OBJ_OG)
        for i in range(1, 6):
            oe_val = canonical.get(f'OBJ_OE_{i:02d}')
            traza_val = canonical.get(f'OBJ_TRAZA_OE_{i:02d}')
            if oe_val:
                oes[f'oe_{i:02d}'] = oe_val
                if traza_val:
                    oes[f'traza_oe_{i:02d}'] = traza_val
        data_section['OG_OES'] = {
            'tag': 'objetivo_general_especificos',
            'descripcion': ('Objetivo General y hasta 5 Objetivos Especificos con '
                            'trazabilidad a medios directos del arbol'),
            'narrative_hint': ('A08 los refina con IOV y FdV. A11 usa OEs como ejes '
                               'de la estructura presupuestaria. A20 los incluye en '
                               'seccion de objetivos.'),
            'valor': oes,
        }

        # Supuestos y excluidos
        supuestos = []
        for i in range(1, 6):
            val = canonical.get(f'OBJ_SUPUESTO_{i:02d}')
            if val:
                supuestos.append({'id': f'OBJ_SUPUESTO_{i:02d}', 'texto': val})
        excluidos = []
        for i in range(1, 4):
            val = canonical.get(f'OBJ_EXCLUIDO_{i:02d}')
            if val:
                excluidos.append({'id': f'OBJ_EXCLUIDO_{i:02d}', 'texto': val})
        data_section['SUPUESTOS_EXCLUIDOS'] = {
            'tag': 'objetivo_supuestos_exclusiones',
            'descripcion': ('Supuestos criticos como condiciones externas positivas, '
                            'y medios excluidos del alcance del proyecto con '
                            'justificacion'),
            'narrative_hint': ('A09 valida supuestos con analisis de actores. Marco '
                               'logico los incluye por nivel. Exclusiones definen '
                               'limites del proyecto.'),
            'valor': {
                'supuestos': supuestos,
                'excluidos': excluidos,
            },
        }

        # Temas transversales
        data_section['TRANSVERSALES'] = {
            'tag': 'objetivo_temas_transversales',
            'descripcion': ('Temas transversales integrados en los objetivos: '
                            'perspectiva de genero, sostenibilidad ambiental e '
                            'inclusion social'),
            'narrative_hint': ('A17 usa para justificaciones de genero y ambiental. '
                               'A20 incluye en secciones transversales del documento. '
                               'Financiadores EU priorizan.'),
            'valor': {
                'genero': canonical.get(K.OBJ_TRANSVERSAL_GENERO),
                'ambiente': canonical.get(K.OBJ_TRANSVERSAL_AMBIENTE),
                'inclusion': canonical.get(K.OBJ_TRANSVERSAL_INCLUSION),
            },
        }

        # ── Narrative summary ──
        obj_central = canonical.get(K.OBJ_CENTRAL, '')
        og = canonical.get(K.OBJ_OG, '')
        first_oe = canonical.get(K.OBJ_OE_01, '')
        n_medios = len(medios_directos) + len(medios_indirectos)
        n_fines = len(fines_directos) + len(fines_indirectos)

        summary_parts = []
        if obj_central:
            summary_parts.append(f"Objetivo central: {obj_central}")
        if og:
            summary_parts.append(f"OG: {og}")
        if first_oe:
            summary_parts.append(f"OE1: {first_oe}")
        if n_medios:
            summary_parts.append(f"{n_medios} medios identificados")
        if n_fines:
            summary_parts.append(f"{n_fines} fines esperados")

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
