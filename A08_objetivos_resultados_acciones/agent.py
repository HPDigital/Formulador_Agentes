"""Agente A05c — Objetivos, Resultados y Actividades.

Transforma la estrategia seleccionada en la logica de intervencion completa:
OG/OE con IOV y FdV, Resultados con indicadores/metas/hitos, y Actividades
detalladas con RRHH, recursos, cronograma y presupuesto.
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
    'skill_objetivos_resultados_actividades.md',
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
Eres un consultor senior en PCM/EML con mas de 20 anios de experiencia en cooperacion \
internacional. Tu tarea es formular la LOGICA DE INTERVENCION completa del proyecto: \
Objetivo General, Objetivos Especificos, Resultados Esperados por OE, y Actividades por RE.

PROCEDIMIENTO:

1. OBJETIVO GENERAL (OG): "Contribuir a [impacto de largo plazo] de [grupo meta] en [zona]". \
   Max 25 palabras. Con IOV y FdV.

2. OBJETIVOS ESPECIFICOS (OE): MINIMO 3, MAXIMO 5 OEs por proyecto. \
   Cada OE con verbo de logro, IOV, FdV, linea base y meta. Max 25 palabras cada uno. \
   Cada OE debe corresponder a una dimension distinta del problema. \
   Usar los OEs del arbol de objetivos upstream (OBJ_OE_01..05) como base.

3. RESULTADOS ESPERADOS (RE): Cada OE debe tener al menos 1 RE (maximo 3 por OE). \
   Total maximo: 10 REs entre todos los OEs. \
   Cada RE con IOV (cantidad+calidad+tiempo+grupo+ubicacion), FdV, linea base, meta e hitos. \
   Codificacion: ORA_R1 a ORA_R5 (hasta 5 REs numerados secuencialmente). \
   En el campo del RE, indicar a que OE pertenece: "RE vinculado a OE_01: [descripcion]".

4. ACTIVIDADES (A[R].[N]): Acciones concretas para producir cada RE. \
   Verbo en infinitivo. Minimo 2 por RE. Incluir: responsable, RRHH, \
   recursos materiales, duracion, presupuesto estimado. \
   Codificacion: ORA_ACT_R_N donde R es el numero de RE y N el de actividad.

5. RRHH: Estructura del equipo (director, coordinador, tecnicos, M&E) + consultores.

6. CRONOGRAMA: Resumen Gantt indicativo (actividad, inicio, fin, duracion).

7. PRESUPUESTO: Estimacion por OE, por RE y total.

8. SUPUESTOS: Por nivel (OEs y resultados). Condiciones positivas externas.

9. TEST IF-THEN-AND: Verificar coherencia vertical de toda la logica: \
   Actividades -> RE -> OE -> OG.

FORMATO JSON — Responde UNICAMENTE con JSON valido, claves exactas:
{{
  "ORA_OG": "Contribuir a ...",
  "ORA_OG_IOV": "Indicador del OG...",
  "ORA_OG_FDV": "Fuente de verificacion del OG...",
  "ORA_OE_01": "OE1: [verbo logro] [descripcion, max 25 palabras]",
  "ORA_OE_01_IOV": "Indicador SMART del OE1...",
  "ORA_OE_01_FDV": "Fuente de verificacion del OE1...",
  "ORA_OE_01_LINEA_BASE": "Valor actual del indicador del OE1...",
  "ORA_OE_01_META": "Valor esperado al final del proyecto...",
  "ORA_OE_02": "OE2: ...",
  "ORA_OE_02_IOV": "...", "ORA_OE_02_FDV": "...",
  "ORA_OE_02_LINEA_BASE": "...", "ORA_OE_02_META": "...",
  "ORA_OE_03": "OE3: ...",
  "ORA_OE_03_IOV": "...", "ORA_OE_03_FDV": "...",
  "ORA_OE_03_LINEA_BASE": "...", "ORA_OE_03_META": "...",
  "ORA_OE_04": "", "ORA_OE_04_IOV": "", "ORA_OE_04_FDV": "",
  "ORA_OE_04_LINEA_BASE": "", "ORA_OE_04_META": "",
  "ORA_OE_05": "", "ORA_OE_05_IOV": "", "ORA_OE_05_FDV": "",
  "ORA_OE_05_LINEA_BASE": "", "ORA_OE_05_META": "",
  "ORA_R1": "RE vinculado a OE_01: [producto tangible]",
  "ORA_R1_IOV": "IOV: cantidad+calidad+tiempo+grupo+ubicacion",
  "ORA_R1_FDV": "Fuente de verificacion...",
  "ORA_R1_LINEA_BASE": "Valor actual...",
  "ORA_R1_META": "Meta...",
  "ORA_R1_HITOS": "Hito 1 (mes X): ... Hito 2 (mes Y): ...",
  "ORA_R2": "RE vinculado a OE_01: ...", "ORA_R2_IOV": "...", "ORA_R2_FDV": "...",
  "ORA_R2_LINEA_BASE": "...", "ORA_R2_META": "...", "ORA_R2_HITOS": "...",
  "ORA_R3": "RE vinculado a OE_02: ...", "ORA_R3_IOV": "...", "ORA_R3_FDV": "...",
  "ORA_R3_LINEA_BASE": "...", "ORA_R3_META": "...", "ORA_R3_HITOS": "...",
  "ORA_R4": "RE vinculado a OE_03: ...", "ORA_R4_IOV": "...", "ORA_R4_FDV": "...",
  "ORA_R4_LINEA_BASE": "...", "ORA_R4_META": "...", "ORA_R4_HITOS": "...",
  "ORA_R5": "", "ORA_R5_IOV": "", "ORA_R5_FDV": "",
  "ORA_R5_LINEA_BASE": "", "ORA_R5_META": "", "ORA_R5_HITOS": "",
  "ORA_ACT_1_1": "A1.1: [verbo infinitivo] [descripcion concreta, RRHH, recursos, duracion, costo]",
  "ORA_ACT_1_2": "A1.2: ...", "ORA_ACT_1_3": "...", "ORA_ACT_1_4": "",
  "ORA_ACT_2_1": "A2.1: ...", "ORA_ACT_2_2": "...", "ORA_ACT_2_3": "...", "ORA_ACT_2_4": "",
  "ORA_ACT_3_1": "A3.1: ...", "ORA_ACT_3_2": "...", "ORA_ACT_3_3": "...", "ORA_ACT_3_4": "",
  "ORA_ACT_4_1": "A4.1: ...", "ORA_ACT_4_2": "...", "ORA_ACT_4_3": "", "ORA_ACT_4_4": "",
  "ORA_ACT_5_1": "", "ORA_ACT_5_2": "",
  "ORA_RRHH_ESTRUCTURA": "Director: [perfil]. Coordinador: [perfil]. Tecnicos: [perfiles]. M&E: [perfil]. Apoyo: [perfil].",
  "ORA_RRHH_CONSULTORES": "Consultor linea base: [dias, perfil]. Evaluador externo: [dias, perfil]. ...",
  "ORA_CRONOGRAMA": "A1.1: mes1-mes3. A1.2: mes2-mes6. ... [resumen Gantt]",
  "ORA_PRESUPUESTO_R": "OE1: [monto]. R1: [monto]. R2: [monto]. OE2: [monto]. R3: [monto]. ...",
  "ORA_PRESUPUESTO_TOTAL": "Total proyecto: [monto EUR]. Desglose: RRHH=[X], materiales=[Y], consultores=[Z], otros=[W].",
  "ORA_SUPUESTOS_OE": "OE1 Supuesto: [condicion positiva]. OE2 Supuesto: ... OE3 Supuesto: ...",
  "ORA_SUPUESTOS_R": "Nivel resultados: R1 Supuesto: ... R2 Supuesto: ... R3 Supuesto: ...",
  "ORA_CONDICIONES_PREVIAS": "Condicion 1: [que debe existir antes de empezar]. ...",
  "ORA_TEST_IF_THEN": "SI actividades A1.1-A1.3 Y [supuesto], ENTONCES R1. SI R1+R2 Y [supuesto], ENTONCES OE1. SI OE1+OE2+OE3 Y [supuesto], ENTONCES contribucion a OG."
}}

Si un campo no aplica, dejarlo como string vacio "".

MARCO OPERATIVO:
{SKILL_CONTENT}
"""


class AgentObjetivosResultadosAcciones:
    """Agente A05c: logica de intervencion completa."""

    AGENT_ID = 'A08'
    AGENT_NAME = 'Objetivos, Resultados y Actividades'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que define la estructura completa de objetivos, resultados esperados y actividades del proyecto. Establece la cadena de resultados y las actividades concretas para cada objetivo especifico. Buscar cuando se necesiten los resultados esperados, las actividades del proyecto, o la cadena logica objetivo-resultado-actividad."
    AGENT_ROLE_TAGS = ["objetivos", "resultados", "actividades", "cadena de resultados", "plan de accion", "componentes"]
    NARRATIVE_PLACEHOLDER = "{{OBJECTIVES_RESULTS_ACTIVITIES}}"
    MEMORY_FILENAME = "objetivos_resultados_actividades"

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
        return []

    def is_ready(self, project_id: str) -> bool:
        """Verifica disponibilidad de inputs via busqueda semantica."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id: str) -> list[str]:
        _, missing = self._resolve_inputs(project_id)
        return missing

    def validate(self, canonical: dict[str, Any]) -> list[str]:
        report = validate(canonical)
        return report['blocking_errors'] + report['warnings']

    def validate_detailed(self, canonical: dict[str, Any]) -> dict:
        return validate(canonical)

    def _parse_response(self, content: str) -> dict | None:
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
        if hasattr(K, 'REQUIRES_SEMANTIC'):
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
        lines = ['DATOS PARA FORMULAR LA LOGICA DE INTERVENCION:\n']

        # Estrategia seleccionada
        lines.append(f'ESTRATEGIA SELECCIONADA: {upstream.get("EST_SELECCIONADA_NOMBRE", "")}')
        lines.append(f'JUSTIFICACION: {upstream.get("EST_SELECCIONADA_JUST", "")}')
        lines.append(f'SCOPE (dentro): {upstream.get("EST_SCOPE_DENTRO", "")}')

        # Borrador de logica de A05b
        lines.append(f'\nBORRADOR OG: {upstream.get("EST_LOGICA_OG", "")}')
        lines.append(f'BORRADOR OE: {upstream.get("EST_LOGICA_OE", "")}')
        for i in range(1, 6):
            r = upstream.get(f'EST_LOGICA_R{i}', '')
            if r:
                lines.append(f'BORRADOR R{i}: {r}')

        # Arbol de objetivos
        lines.append(f'\nOBJETIVO CENTRAL: {upstream.get("OBJ_001", "")}')
        lines.append('\nMEDIOS DIRECTOS:')
        for i in range(1, 6):
            md = upstream.get(f'OBJ_MD_0{i}', '')
            if md:
                lines.append(f'  MD_0{i}: {md}')

        lines.append('\nFINES DIRECTOS:')
        for i in range(1, 6):
            fd = upstream.get(f'OBJ_FD_0{i}', '')
            if fd:
                lines.append(f'  FD_0{i}: {fd}')

        # Contexto via RAG semantico (no hardcodeado)
        ctx = []
        rag_searches = [
            ('problema central del proyecto', 'Problema central'),
            ('pais de ejecucion del proyecto', 'Pais'),
            ('zona geografica delimitacion area del proyecto', 'Zona'),
            ('poblacion total del area del proyecto', 'Poblacion'),
            ('beneficiarios directos del proyecto', 'Beneficiarios'),
            ('presupuesto maximo del proyecto moneda financiador', 'Presupuesto max EUR'),
            ('duracion del proyecto en meses', 'Duracion meses'),
            ('sectores prioritarios de la convocatoria', 'Sectores'),
            ('supuestos de la estrategia seleccionada', 'Supuestos estrategia'),
        ]
        for query, label in rag_searches:
            results = self.store.search_by_text(project_id, query)
            if results:
                val = results[0]['valor']
                if isinstance(val, list):
                    val = ', '.join(str(v) for v in val)
                if val:
                    ctx.append(f'- {label}: {str(val)[:300]}')

        if ctx:
            lines.append('\nCONTEXTO:\n' + '\n'.join(ctx))

        lines.append('\nFormula la logica de intervencion completa: OG, OE, Resultados con IOV/FdV/metas,')
        lines.append('Actividades detalladas con RRHH y recursos, cronograma, presupuesto y test IF-THEN.')
        lines.append('Responde SOLO con JSON valido.')

        if retry_feedback:
            lines.append(f'\n## CORRECCION REQUERIDA\n{retry_feedback}')

        return '\n'.join(lines)

    def execute(self, project_id: str, user_inputs: dict = None) -> dict[str, Any]:
        start_time = time.time()
        total_tokens = 0
        total_latency = 0
        all_warnings = []
        last_error = None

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

            llm_result = self.ai.generate(messages, max_tokens=8000, temperature=0.3)
            total_tokens += llm_result.tokens_in + llm_result.tokens_out
            total_latency += llm_result.latency_ms

            if not llm_result.success:
                last_error = (
                    f'INTENTO {attempt} FALLO — Error LLM: {llm_result.error}. '
                    f'Responde SOLO con JSON valido.'
                )
                if attempt < MAX_RETRIES:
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
                    continue
                return {
                    'success': False, 'canonical_data': {},
                    'errors': [last_error], 'warnings': [],
                    'tokens_used': total_tokens,
                    'latency_ms': int((time.time() - start_time) * 1000),
                }

            canonical = {}
            for key in K.ALL_KEYS:
                val = parsed.get(key, '')
                if val is not None:
                    canonical[key] = val if val else ''

            report = validate(canonical)

            if not report['blocking_errors']:
                all_warnings.extend(report['warnings'])

                try:
                    from shared.sanitizer import sanitize
                    from shared.semantic_validator import validate_coherence

                    canonical_clean, s_warns = sanitize(canonical)
                    canonical.update(canonical_clean)
                    all_warnings.extend(s_warns)

                    obj_og = upstream.get('OBJ_OG', '') or upstream.get('EST_LOGICA_OG', '')
                    if obj_og:
                        score, sem_errs, sem_warns = validate_coherence(
                            canonical, obj_og,
                            target_keys=[k for k in canonical if k.startswith('ORA_')],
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

        return {
            'success': False,
            'canonical_data': canonical if 'canonical' in dir() else {},
            'errors': [last_error],
            'warnings': all_warnings,
            'tokens_used': total_tokens,
            'latency_ms': int((time.time() - start_time) * 1000),
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG de 2 niveles con estructura OE→RE→Actividades.

        Produce bloques semanticos navegables:
        - OG: Objetivo General con IOV y FdV
        - OE_01..05: Cada OE como bloque independiente con sus REs y actividades
        - OPERATIVO: RRHH, cronograma, presupuesto
        - COHERENCIA: Supuestos y test IF-THEN

        Cada bloque OE contiene la cadena completa:
        OE (con IOV/FdV/LB/Meta) → REs vinculados → Actividades de cada RE
        """
        from datetime import datetime
        canonical = result.get('canonical_data', {})
        import re as _re

        data_section = {}

        # ── Bloque OG ──
        data_section['OG'] = {
            'tag': 'marco_logico_objetivo_general',
            'descripcion': ('Objetivo General del proyecto: contribucion al impacto '
                            'de largo plazo con indicador verificable y fuente'),
            'narrative_hint': ('Dato mas alto del marco logico. A20 lo incluye en '
                               'caratula y seccion de objetivos. Define el impacto '
                               'al que contribuye el proyecto.'),
            'valor': {
                'objetivo_general': canonical.get(K.ORA_OG),
                'indicador': canonical.get(K.ORA_OG_IOV),
                'fuente_verificacion': canonical.get(K.ORA_OG_FDV),
            },
        }

        # ── Bloques OE_01..05: cada OE con sus REs y actividades ──
        # Primero, mapear que REs pertenecen a que OE
        re_to_oe = {}  # {R_num: OE_num}
        for r_num in range(1, 6):
            r_text = str(canonical.get(f'ORA_R{r_num}', ''))
            # Buscar "vinculado a OE_0X" en el texto del RE
            match = _re.search(r'OE_0?(\d)', r_text)
            if match:
                re_to_oe[r_num] = int(match.group(1))
            else:
                # Fallback: asignar secuencialmente (R1→OE1, R2→OE1, R3→OE2...)
                re_to_oe[r_num] = min(r_num, 5)

        for oe_num in range(1, 6):
            oe_key = f'ORA_OE_{oe_num:02d}'
            oe_val = canonical.get(oe_key, '')
            if not oe_val:
                continue

            # Recolectar REs de este OE
            oe_resultados = []
            for r_num in range(1, 6):
                if re_to_oe.get(r_num) != oe_num:
                    continue
                r_val = canonical.get(f'ORA_R{r_num}', '')
                if not r_val:
                    continue

                # Recolectar actividades de este RE
                re_actividades = []
                for a_num in range(1, 5):
                    act_key = f'ORA_ACT_{r_num}_{a_num}'
                    act_val = canonical.get(act_key, '')
                    if act_val:
                        re_actividades.append({
                            'id': act_key,
                            'descripcion': act_val,
                        })

                oe_resultados.append({
                    'id': f'R{r_num}',
                    'resultado': r_val,
                    'indicador': canonical.get(f'ORA_R{r_num}_IOV', ''),
                    'fuente_verificacion': canonical.get(f'ORA_R{r_num}_FDV', ''),
                    'linea_base': canonical.get(f'ORA_R{r_num}_LINEA_BASE', ''),
                    'meta': canonical.get(f'ORA_R{r_num}_META', ''),
                    'hitos': canonical.get(f'ORA_R{r_num}_HITOS', ''),
                    'actividades': re_actividades,
                    'n_actividades': len(re_actividades),
                })

            block_name = f'OE_{oe_num:02d}'
            data_section[block_name] = {
                'tag': f'marco_logico_oe_{oe_num:02d}_resultados_actividades',
                'descripcion': (f'Objetivo Especifico {oe_num} con sus Resultados '
                                f'Esperados y Actividades: cadena completa '
                                f'OE→RE→Acciones con indicadores y metas'),
                'narrative_hint': (f'Cadena de intervencion del OE{oe_num}. Cada RE '
                                   f'tiene sus actividades asociadas. A11 costea por '
                                   f'RE/actividad. A20 incluye en marco logico y plan '
                                   f'de accion del documento.'),
                'valor': {
                    'objetivo_especifico': oe_val,
                    'indicador': canonical.get(f'{oe_key}_IOV', ''),
                    'fuente_verificacion': canonical.get(f'{oe_key}_FDV', ''),
                    'linea_base': canonical.get(f'{oe_key}_LINEA_BASE', ''),
                    'meta': canonical.get(f'{oe_key}_META', ''),
                    'resultados_esperados': oe_resultados,
                    'n_resultados': len(oe_resultados),
                    'n_actividades_total': sum(
                        r['n_actividades'] for r in oe_resultados),
                },
            }

        # ── Bloque OPERATIVO ──
        data_section['OPERATIVO'] = {
            'tag': 'marco_logico_rrhh_cronograma_presupuesto',
            'descripcion': ('Plan operativo: estructura de RRHH del equipo, '
                            'consultores externos, cronograma Gantt indicativo y '
                            'presupuesto estimado por resultado y total'),
            'narrative_hint': ('A11 usa para dimensionar equipo y validar '
                               'presupuesto. A20 para secciones de RRHH y '
                               'cronograma del documento.'),
            'valor': {
                'rrhh_estructura': canonical.get(K.ORA_RRHH_ESTRUCTURA),
                'rrhh_consultores': canonical.get(K.ORA_RRHH_CONSULTORES),
                'cronograma': canonical.get(K.ORA_CRONOGRAMA),
                'presupuesto_por_resultado': canonical.get(
                    K.ORA_PRESUPUESTO_POR_RESULTADO),
                'presupuesto_total': canonical.get(K.ORA_PRESUPUESTO_TOTAL),
            },
        }

        # ── Bloque COHERENCIA ──
        data_section['COHERENCIA'] = {
            'tag': 'marco_logico_supuestos_coherencia',
            'descripcion': ('Supuestos por nivel (OEs y resultados), condiciones '
                            'previas necesarias y test IF-THEN-AND de coherencia '
                            'vertical de toda la cadena de resultados'),
            'narrative_hint': ('A12 usa supuestos para analisis de riesgos. A20 '
                               'los incluye en la seccion de supuestos del marco '
                               'logico.'),
            'valor': {
                'supuestos_oe': canonical.get(K.ORA_SUPUESTOS_OE),
                'supuestos_resultados': canonical.get(K.ORA_SUPUESTOS_R),
                'condiciones_previas': canonical.get(K.ORA_CONDICIONES_PREVIAS),
                'test_if_then': canonical.get(K.ORA_TEST_IF_THEN),
            },
        }

        # ── Narrative ──
        og = canonical.get(K.ORA_OG, '')
        oes = []
        for n in range(1, 6):
            oe_val = canonical.get(f'ORA_OE_{n:02d}', '')
            if oe_val:
                oes.append(oe_val)
        if not oes:
            oe_legacy = canonical.get(K.ORA_OE, '')
            if oe_legacy:
                oes.append(oe_legacy)
        n_oes = len(oes)

        # Contar REs y actividades totales
        n_res = sum(1 for n in range(1, 6) if canonical.get(f'ORA_R{n}', ''))
        n_acts = sum(1 for k in K.ACT_KEYS if canonical.get(k, ''))
        total = canonical.get(K.ORA_PRESUPUESTO_TOTAL, '')

        narrative_parts = [f"OG: {og}."]
        for i, oe in enumerate(oes, 1):
            narrative_parts.append(f"OE{i}: {oe[:80]}.")
        narrative_parts.append(
            f"{n_res} resultados esperados, {n_acts} actividades."
        )
        if total:
            narrative_parts.append(f"Presupuesto estimado: {total}.")

        narrative_content = ' '.join(narrative_parts) if og else 'Sin datos.'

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
