"""Agente A12: Analisis de Riesgos.

Genera un analisis de riesgos integral siguiendo 7 pasos basados en
ISO 31000, PMBOK 7a Ed., PM2 de la CE y PCM/Marco Logico.
Produce: registro de riesgos, matriz P*I, plan de respuesta, EMV,
plan de monitoreo, resumen ejecutivo.
"""
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

from canonical_keys import K
from ai_service import get_ai_service

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# SKILL FILES
# ─────────────────────────────────────────────

SKILL_FILES = ['SKILL.md', 'agente_prompt.md']
REFERENCE_FILES = ['checklist_riesgos.md', 'formatos_salida.md']


def _load_file(directory: str, filename: str) -> str:
    path = Path(__file__).resolve().parent / directory / filename
    if path.exists():
        return path.read_text(encoding='utf-8').strip()
    return ''


def _build_system_prompt() -> str:
    """Construye el system prompt inyectando skills y referencias."""
    # Load agente_prompt.md for the core system prompt
    prompt_md = _load_file('skills', 'agente_prompt.md')
    # Extract the prompt from between ``` blocks
    lines = prompt_md.split('\n')
    in_block = False
    prompt_lines = []
    for line in lines:
        if line.strip().startswith('```') and not in_block:
            in_block = True
            continue
        if line.strip().startswith('```') and in_block:
            in_block = False
            continue
        if in_block:
            prompt_lines.append(line)

    base_prompt = '\n'.join(prompt_lines) if prompt_lines else prompt_md

    # Load skill methodology
    skill_content = _load_file('skills', 'SKILL.md')

    # Load references
    checklist = _load_file('references', 'checklist_riesgos.md')
    formatos = _load_file('references', 'formatos_salida.md')

    parts = [base_prompt]
    if skill_content:
        parts.append(f"\n\n## METODOLOGIA COMPLETA DEL SKILL\n\n{skill_content}")
    if checklist:
        parts.append(f"\n\n## CHECKLIST DE IDENTIFICACION DE RIESGOS\n\n{checklist}")
    if formatos:
        parts.append(f"\n\n## FORMATOS DE SALIDA\n\n{formatos}")

    return '\n'.join(parts)


SYSTEM_PROMPT = _build_system_prompt()


# ─────────────────────────────────────────────
# AGENT CLASS
# ─────────────────────────────────────────────

class AgentRiesgos:
    """Agente A12: Analisis integral de riesgos del proyecto."""

    AGENT_ID = 'A12'
    AGENT_NAME = 'Riesgos'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que genera el analisis integral de riesgos del proyecto siguiendo ISO 31000, PMBOK y PCM. Identifica riesgos en 8 categorias (politico, economico, social, tecnico, ambiental, operativo, legal, reputacional), evalua probabilidad e impacto en matriz 5x5, calcula EMV e IER, y define plan de mitigacion y monitoreo. Buscar cuando se necesite evaluacion de riesgos, plan de contingencia, o analisis de viabilidad."
    AGENT_ROLE_TAGS = ["riesgos", "mitigacion", "matriz probabilidad-impacto", "contingencia", "EMV", "IER", "plan de monitoreo", "ISO 31000"]
    NARRATIVE_PLACEHOLDER = "{{RISK_ANALYSIS}}"
    MEMORY_FILENAME = "analisis_riesgos"

    RISK_CATEGORIES = [
        'Politico-institucional',
        'Economico-financiero',
        'Social-cultural',
        'Tecnico-cientifico',
        'Ambiental-climatico',
        'Operativo-gestion',
        'Legal-regulatorio',
        'Reputacional-comunicacion',
    ]

    def __init__(self, store):
        self.store = store
        self.ai = get_ai_service()

    # ── Input resolution ──

    def _resolve_inputs(self, project_id: str) -> tuple[dict, list]:
        """Resuelve inputs usando busqueda semantica."""
        if not K.REQUIRES_SEMANTIC:
            return {}, []
        return self.store.resolve_semantic(project_id, K.REQUIRES_SEMANTIC)

    def is_ready(self, project_id: str) -> bool:
        """Verifica si los inputs obligatorios estan disponibles."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id: str) -> list[str]:
        _, missing = self._resolve_inputs(project_id)
        return missing

    def get_questions(self) -> list[dict]:
        """Preguntas interactivas para el usuario."""
        return [
            {'field_key': 'project_context', 'label': 'Contexto del proyecto',
             'field_type': 'textarea', 'required': True,
             'help_text': 'Descripcion general: sector, pais, region, problema que aborda'},
            {'field_key': 'project_objectives', 'label': 'Objetivos del proyecto',
             'field_type': 'textarea', 'required': True,
             'help_text': 'Objetivo general y objetivos especificos'},
            {'field_key': 'target_population', 'label': 'Poblacion beneficiaria',
             'field_type': 'textarea', 'required': True,
             'help_text': 'A quien va dirigido, cuantos beneficiarios'},
            {'field_key': 'project_duration', 'label': 'Duracion (meses)',
             'field_type': 'number', 'required': True,
             'help_text': 'Duracion planificada en meses'},
            {'field_key': 'activities', 'label': 'Actividades principales',
             'field_type': 'textarea', 'required': True,
             'help_text': 'Listado de las actividades principales del proyecto'},
            {'field_key': 'project_budget', 'label': 'Presupuesto total (EUR)',
             'field_type': 'number', 'required': False,
             'help_text': 'Presupuesto total del proyecto en EUR (para calculo EMV)'},
            {'field_key': 'financing_source', 'label': 'Financiador',
             'field_type': 'text', 'required': False,
             'help_text': 'Nombre del financiador (UE, BID, USAID, etc.)'},
            {'field_key': 'assumptions', 'label': 'Supuestos del marco logico',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Supuestos de la columna 4 del marco logico (si disponibles)'},
            {'field_key': 'political_context', 'label': 'Contexto politico',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Situacion politica del pais/region de ejecucion'},
            {'field_key': 'environmental_context', 'label': 'Contexto ambiental',
             'field_type': 'textarea', 'required': False,
             'help_text': 'Riesgos ambientales y climaticos de la zona'},
        ]

    def validate(self, canonical: dict) -> list[str]:
        """Valida los datos canonicos producidos por el agente."""
        errors = []

        register = canonical.get(K.RISK_REGISTER)
        if not register:
            errors.append('RISK_001: Registro de riesgos vacio')
        elif isinstance(register, list):
            if len(register) < 8:
                errors.append(f'RISK_001: Minimo 8 riesgos, tiene {len(register)}')
            if len(register) > 25:
                errors.append(f'RISK_001: Maximo 25 riesgos, tiene {len(register)}')

            # Verificar cobertura de categorias
            cats = set()
            for r in register:
                if isinstance(r, dict):
                    cats.add(r.get('categoria', ''))
            missing_cats = set(self.RISK_CATEGORIES) - cats
            if missing_cats:
                errors.append(f'RISK_001: Faltan categorias: {", ".join(missing_cats)}')

            # Verificar que hay riesgos alto/critico
            high_risk_count = 0
            for r in register:
                if isinstance(r, dict):
                    sev = r.get('severidad', 0)
                    if sev >= 10:
                        high_risk_count += 1
            if high_risk_count < 2:
                errors.append('RISK_001: Minimo 2 riesgos en zona Alta o Critica')

        ier = canonical.get(K.RISK_EXPOSURE_INDEX)
        if ier and isinstance(ier, dict):
            val = ier.get('ier', 0)
            if not (0 <= val <= 100):
                errors.append(f'RISK_007: IER fuera de rango: {val}')

        return errors

    # ── Execution ──

    def execute(self, project_id: str, user_inputs: dict = None) -> dict:
        """Ejecuta el analisis de riesgos en 7 pasos."""
        result = {
            'success': False,
            'canonical_data': {},
            'tokens_used': 0,
            'latency_ms': 0,
            'errors': [],
            'warnings': [],
        }

        # Fase 0: Recoleccion de inputs
        resolved, missing = self._resolve_inputs(project_id)

        # Merge con inputs del usuario
        all_inputs = dict(resolved)
        if user_inputs:
            all_inputs.update(user_inputs)

        # Verificar obligatorios
        required_fields = ['project_context', 'project_objectives',
                           'target_population', 'project_duration', 'activities']
        still_missing = []
        for field in required_fields:
            if field not in all_inputs or not all_inputs[field]:
                # Try resolved semantic keys
                found = False
                for req in K.REQUIRES_SEMANTIC:
                    if req['necesita'].lower().replace(' ', '_') in field or \
                       field in str(req.get('codigo_preferido', '')):
                        codes = req.get('codigo_preferido', [])
                        if isinstance(codes, str):
                            codes = [codes]
                        for code in codes:
                            if code in resolved:
                                all_inputs[field] = resolved[code]
                                found = True
                                break
                    if found:
                        break
                if not found:
                    still_missing.append(field)

        if still_missing:
            result['errors'].append(
                f'Faltan inputs obligatorios: {", ".join(still_missing)}. '
                'Use --interactive o --import-from para proporcionarlos.'
            )
            return result

        # Log available optional inputs
        optional_available = []
        optional_missing = []
        for key in ['project_budget', 'financing_source', 'assumptions',
                     'political_context', 'environmental_context']:
            if key in all_inputs and all_inputs[key]:
                optional_available.append(key)
            else:
                optional_missing.append(key)

        if optional_missing:
            result['warnings'].append(
                f'Inputs opcionales no disponibles (el analisis sera menos detallado): '
                f'{", ".join(optional_missing)}'
            )

        # Build context for LLM
        context = self._build_context(all_inputs)
        budget = self._extract_budget(all_inputs)
        financiador = all_inputs.get('financing_source', '')

        # Execute 7 steps via LLM
        try:
            llm_result = self._run_analysis(context, budget, financiador)

            if not llm_result.success:
                result['errors'].append(f'Error LLM: {llm_result.error}')
                return result

            result['tokens_used'] = llm_result.tokens_in + llm_result.tokens_out
            result['latency_ms'] = llm_result.latency_ms

            # Parse LLM output
            canonical = self._parse_output(llm_result.content, budget)

            if not canonical:
                result['errors'].append('No se pudo parsear la salida del LLM')
                return result

            # Validate
            validation_errors = self.validate(canonical)
            if validation_errors:
                result['warnings'].extend(validation_errors)

            result['canonical_data'] = canonical
            result['success'] = True

        except Exception as e:
            logger.exception('Error ejecutando analisis de riesgos')
            result['errors'].append(str(e))

        return result

    def _build_context(self, inputs: dict) -> str:
        """Construye el contexto del proyecto para el LLM."""
        parts = []
        mapping = {
            'project_context': 'CONTEXTO DEL PROYECTO',
            'project_objectives': 'OBJETIVOS',
            'target_population': 'POBLACION BENEFICIARIA',
            'project_duration': 'DURACION (meses)',
            'activities': 'ACTIVIDADES PRINCIPALES',
            'project_budget': 'PRESUPUESTO',
            'financing_source': 'FINANCIADOR',
            'assumptions': 'SUPUESTOS DEL MARCO LOGICO',
            'political_context': 'CONTEXTO POLITICO',
            'environmental_context': 'CONTEXTO AMBIENTAL',
            'stakeholder_analysis': 'ANALISIS DE ACTORES',
            'logical_framework': 'MARCO LOGICO',
        }

        for key, label in mapping.items():
            val = inputs.get(key)
            if val:
                if isinstance(val, (list, dict)):
                    val = json.dumps(val, ensure_ascii=False, indent=2)
                parts.append(f"### {label}\n{val}")

        return '\n\n'.join(parts)

    def _extract_budget(self, inputs: dict) -> float | None:
        """Extrae el presupuesto como float."""
        budget = inputs.get('project_budget')
        if budget:
            try:
                return float(str(budget).replace(',', '').replace(' ', ''))
            except (ValueError, TypeError):
                return None
        return None

    def _run_analysis(self, context: str, budget: float | None,
                      financiador: str):
        """Ejecuta el analisis de 7 pasos via LLM."""
        user_message = f"""Ejecuta el analisis completo de riesgos (7 pasos) para el siguiente proyecto.

{context}

## INSTRUCCIONES ADICIONALES

{"- Presupuesto disponible: " + f"EUR {budget:,.2f}. Calcular EMV para riesgos con severidad >= 10." if budget else "- Sin datos de presupuesto. Calcular solo IER (no EMV)."}
{"- Financiador: " + financiador + ". Adaptar formato segun sus requisitos." if financiador else "- Sin financiador definido. Usar formato ISO 31000 estandar."}

## FORMATO DE RESPUESTA OBLIGATORIO

Responde con un JSON valido con esta estructura exacta:
{{
  "risk_register": [
    {{
      "id": "R-001",
      "categoria": "Politico-institucional",
      "riesgo": "Descripcion especifica del riesgo",
      "causa_raiz": "Causa raiz",
      "consecuencia": "Impacto concreto",
      "nivel_ml": "Actividad|Resultado|Obj. Especifico|Obj. General",
      "fase": "Inicio|Ejecucion|Cierre|Transversal",
      "probabilidad": 3,
      "impacto": 4,
      "severidad": 12,
      "zona": "Alta",
      "estrategia": "Mitigar",
      "acciones_mitigacion": ["Accion 1", "Accion 2"],
      "responsable": "Cargo responsable",
      "indicador_alerta": "Senal temprana",
      "p_residual": 2,
      "i_residual": 3,
      "sev_residual": 6,
      "impacto_costo_eur": 25000
    }}
  ],
  "risk_matrix": {{
    "posiciones": {{"5,5": ["R-xxx"], "4,3": ["R-yyy"]}},
    "resumen_zonas": {{"Critica": 0, "Alta": 0, "Media": 0, "Baja": 0}}
  }},
  "response_plan_notes": "Notas adicionales del plan de respuesta",
  "monitoring_plan": "Texto completo del plan de monitoreo (formato markdown)",
  "executive_summary": "Resumen ejecutivo narrativo (1-2 paginas, formato markdown)",
  "assumptions_risk_map": [
    {{"supuesto": "Texto del supuesto", "riesgo_asociado": "R-001", "severidad": 12}}
  ]
}}

REGLAS:
- Minimo 8, maximo 25 riesgos
- Al menos 1 riesgo por cada una de las 8 categorias
- Al menos 2-3 riesgos en zona Alta o Critica
- Cada riesgo ESPECIFICO de este proyecto
- impacto_costo_eur solo para riesgos con severidad >= 10
- Si no hay supuestos disponibles, assumptions_risk_map = []
"""

        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_message},
        ]

        return self.ai.generate(messages, max_tokens=16000, temperature=0.3)

    def _parse_output(self, content: str, budget: float | None) -> dict | None:
        """Parsea la salida del LLM en datos canonicos."""
        # Find JSON in output
        content = content.strip()
        if not content.startswith('{'):
            import re
            match = re.search(r'\{[\s\S]*\}', content)
            if match:
                content = match.group(0)
            else:
                logger.error('No se encontro JSON en la salida del LLM')
                return None

        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            logger.error('Error parseando JSON: %s', e)
            return None

        register = data.get('risk_register', [])
        matrix_data = data.get('risk_matrix', {})
        monitoring = data.get('monitoring_plan', '')
        summary = data.get('executive_summary', '')
        assumptions_map = data.get('assumptions_risk_map', [])

        # Build risk matrix from register if not provided well
        if not matrix_data.get('posiciones'):
            posiciones = {}
            zonas = {'Critica': 0, 'Alta': 0, 'Media': 0, 'Baja': 0}
            for r in register:
                p = r.get('probabilidad', 1)
                i = r.get('impacto', 1)
                key = f"{p},{i}"
                posiciones.setdefault(key, []).append(r['id'])
                sev = p * i
                if sev >= 15:
                    zonas['Critica'] += 1
                elif sev >= 10:
                    zonas['Alta'] += 1
                elif sev >= 5:
                    zonas['Media'] += 1
                else:
                    zonas['Baja'] += 1
            matrix_data = {'posiciones': posiciones, 'resumen_zonas': zonas}

        # Calculate EMV and IER
        emv_analysis = self._calculate_emv(register, budget)

        # Build response plan from register
        response_plan = []
        for r in register:
            sev = r.get('severidad', 0)
            if sev >= 5:  # Media y superior
                response_plan.append({
                    'id': r['id'],
                    'riesgo': r.get('riesgo', ''),
                    'estrategia': r.get('estrategia', 'Aceptar'),
                    'acciones_mitigacion': r.get('acciones_mitigacion', []),
                    'responsable': r.get('responsable', ''),
                    'indicador_alerta': r.get('indicador_alerta', ''),
                    'sev_residual': r.get('sev_residual', sev),
                })

        return {
            K.RISK_REGISTER: register,
            K.RISK_MATRIX: matrix_data,
            K.RISK_RESPONSE_PLAN: response_plan,
            K.RISK_EMV_ANALYSIS: emv_analysis,
            K.RISK_MONITORING_PLAN: monitoring,
            K.RISK_EXECUTIVE_SUMMARY: summary,
            K.RISK_EXPOSURE_INDEX: emv_analysis.get('ier_data', {}),
            K.RISK_ASSUMPTIONS_MAP: assumptions_map,
        }

    def _calculate_emv(self, register: list, budget: float | None) -> dict:
        """Calcula EMV e IER usando la misma logica que scripts/calcular_emv.py."""
        prob_map = {1: 0.05, 2: 0.20, 3: 0.40, 4: 0.60, 5: 0.85}

        # IER
        n = len(register)
        if n == 0:
            ier = 0.0
        else:
            suma_sev = sum(
                r.get('probabilidad', 1) * r.get('impacto', 1)
                for r in register
            )
            ier = (suma_sev / (n * 25)) * 100

        if ier < 20:
            ier_interp = "BAJO - Nivel de riesgo manejable."
        elif ier < 40:
            ier_interp = "MODERADO - Requiere gestion activa de riesgos principales."
        elif ier < 60:
            ier_interp = "ALTO - Reforzar medidas de mitigacion antes de iniciar."
        else:
            ier_interp = "MUY ALTO - Revisar viabilidad o redisenar componentes criticos."

        # EMV
        emv_detalle = []
        total_emv = 0
        for r in register:
            costo = r.get('impacto_costo_eur')
            if costo and costo > 0:
                prob_pct = prob_map.get(r.get('probabilidad', 3), 0.40)
                emv = prob_pct * costo
                total_emv += emv
                emv_detalle.append({
                    'id': r['id'],
                    'severidad': r.get('severidad', 0),
                    'impacto_costo': costo,
                    'emv': round(emv, 2),
                })

        # Zonas
        zonas = {'Critica': 0, 'Alta': 0, 'Media': 0, 'Baja': 0}
        for r in register:
            sev = r.get('probabilidad', 1) * r.get('impacto', 1)
            if sev >= 15:
                zonas['Critica'] += 1
            elif sev >= 10:
                zonas['Alta'] += 1
            elif sev >= 5:
                zonas['Media'] += 1
            else:
                zonas['Baja'] += 1

        result = {
            'n_riesgos': n,
            'ier_data': {
                'ier': round(ier, 1),
                'interpretacion': ier_interp,
            },
            'distribucion_zonas': zonas,
            'emv_detalle': emv_detalle,
            'contingencia_total': round(total_emv, 2) if emv_detalle else None,
        }

        if budget and total_emv > 0:
            result['presupuesto'] = budget
            result['pct_contingencia'] = round((total_emv / budget) * 100, 1)

        return result

    # ── Save results (v2 enriched) ──

    def save_results(self, project_id: str, result: dict) -> int:
        """Guarda canonical_data en formato enriquecido."""
        if not result.get('success') or not result.get('canonical_data'):
            return 0
        return self.store.save_enriched_batch(
            project_id,
            result['canonical_data'],
            K.METADATA,
            self.AGENT_ID,
            allowed_keys=K.ALL_KEYS,
        )

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG con bloques semanticos."""
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # --- Block RIESGOS_REGISTRO ---
        block_registro = {
            'tag': 'riesgos_registro_evaluacion',
            'descripcion': (
                'Registro de riesgos del proyecto con categoria, probabilidad, '
                'impacto y severidad, matriz 5x5 de probabilidad-impacto, e '
                'indice de exposicion al riesgo (IER)'
            ),
            'narrative_hint': (
                'Para seccion de analisis de riesgos del documento. '
                'Financiadores requieren evaluacion cuantitativa de riesgos. '
                'A20 lo incluye en el capitulo de riesgos.'
            ),
            'valor': {
                K.RISK_REGISTER: canonical.get(K.RISK_REGISTER),
                K.RISK_MATRIX: canonical.get(K.RISK_MATRIX),
                K.RISK_EXPOSURE_INDEX: canonical.get(K.RISK_EXPOSURE_INDEX),
            },
        }

        # --- Block RIESGOS_RESPUESTA ---
        block_respuesta = {
            'tag': 'riesgos_plan_mitigacion_monitoreo',
            'descripcion': (
                'Plan de respuesta a riesgos con estrategias de mitigacion, '
                'analisis de valor monetario esperado (EMV), reserva de '
                'contingencia sugerida y plan de monitoreo con frecuencia e '
                'indicadores de alerta'
            ),
            'narrative_hint': (
                'Para plan operativo y presupuesto de contingencia. '
                'A11 usa EMV para calcular reserva. '
                'A20 para seccion de gestion de riesgos.'
            ),
            'valor': {
                K.RISK_RESPONSE_PLAN: canonical.get(K.RISK_RESPONSE_PLAN),
                K.RISK_EMV_ANALYSIS: canonical.get(K.RISK_EMV_ANALYSIS),
                K.RISK_MONITORING_PLAN: canonical.get(K.RISK_MONITORING_PLAN),
            },
        }

        # --- Block RIESGOS_RESUMEN ---
        block_resumen = {
            'tag': 'riesgos_resumen_supuestos',
            'descripcion': (
                'Resumen ejecutivo narrativo del analisis de riesgos y mapeo '
                'de supuestos del marco logico a riesgos identificados'
            ),
            'narrative_hint': (
                'A20 usa el resumen en la seccion de riesgos del documento '
                '(regla C18: copiar textualmente). Los supuestos mapeados '
                'alimentan la columna de supuestos del marco logico.'
            ),
            'valor': {
                K.RISK_EXECUTIVE_SUMMARY: canonical.get(K.RISK_EXECUTIVE_SUMMARY),
                K.RISK_ASSUMPTIONS_MAP: canonical.get(K.RISK_ASSUMPTIONS_MAP),
            },
        }

        data_section = {
            'riesgos_registro': block_registro,
            'riesgos_respuesta': block_respuesta,
            'riesgos_resumen': block_resumen,
        }

        # --- Narrative ---
        register = canonical.get(K.RISK_REGISTER)
        n_riesgos = len(register) if isinstance(register, list) else 0
        ier_data = canonical.get(K.RISK_EXPOSURE_INDEX)
        ier = ier_data.get('ier', '?') if isinstance(ier_data, dict) else '?'
        emv_data = canonical.get(K.RISK_EMV_ANALYSIS)
        emv = emv_data.get('reserva_contingencia', '?') if isinstance(emv_data, dict) else '?'
        narrative_content = (
            f"Analisis de riesgos: {n_riesgos} riesgos identificados. "
            f"IER: {ier}. Contingencia sugerida: {emv}."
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
