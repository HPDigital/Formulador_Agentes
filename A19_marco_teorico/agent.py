"""Agente A08 — Marco Teorico y Acciones.

Propone acciones basadas en evidencia para cada OE con respaldo academico.
Evalua viabilidad presupuestaria y temporal.
Participa en loop de viabilidad: si costo total > presupuesto, MT_VIABLE="NO".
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

BASE_SYSTEM_PROMPT = """Eres un experto en formulacion de proyectos, revision documental y sustentacion tecnico-metodologica.
Tu tarea es proponer acciones concretas y basadas en evidencia para cada Objetivo Especifico (OE).

REGLAS PARA ACCIONES:

1. Para cada OE, proponer entre 3 y 5 acciones concretas.
2. Cada accion debe tener:
   - id: formato "ACT_OEX_NN" (ej: ACT_OE1_01, ACT_OE1_02)
   - descripcion: descripcion clara y concreta de la accion
   - respaldo_apa: referencia academica en formato APA que respalda la accion
   - costo_eur: costo estimado en EUR (numero entero)
   - duracion_meses: duracion estimada en meses (numero entero)

3. Las acciones deben ser:
   - Elegibles segun la convocatoria (CONV_016 acciones elegibles)
   - NO deben ser acciones inelegibles (CONV_017 acciones no elegibles)
   - Coherentes con los sectores prioritarios (CONV_013)
   - Alineadas con las variables independientes de cada OE
   - Respaldadas por evidencia tecnica, documental o academica real y pertinente

4. Las referencias APA deben:
   - Ser de autores reconocidos en el campo
   - Formato: "Apellido, I. (Ano). Titulo del trabajo. Fuente."
   - Ser pertinentes a la accion propuesta
   - Priorizar evidencia reciente y pertinente; si una fuente clasica sigue vigente, puede usarse

VIABILIDAD:
- Calcular el costo total sumando todas las acciones.
- Comparar con el presupuesto maximo del proyecto (PROY_003).
- Si el costo total EXCEDE el presupuesto: MT_VIABLE = "NO"
- Si el costo total esta DENTRO del presupuesto: MT_VIABLE = "SI"
- Verificar que la duracion total sea factible dentro del plazo (PROY_004).

REFERENCIAS:
- Compilar TODAS las referencias APA usadas en una lista unica.
- Sin duplicados.
- Ordenadas alfabeticamente por apellido.

FORMATO DE RESPUESTA (JSON estricto):
{
  "MT_ACT_OE_01": [
    {
      "id": "ACT_OE1_01",
      "descripcion": "Descripcion de la accion",
      "respaldo_apa": "Autor, I. (2020). Titulo. Revista, vol(num), pp-pp.",
      "costo_eur": 15000,
      "duracion_meses": 6
    },
    ...
  ],
  "MT_ACT_OE_02": [...],
  ...
  "MT_REFERENCIAS": [
    "Autor1, I. (2020). Titulo1. Revista1.",
    "Autor2, J. (2019). Titulo2. Revista2.",
    ...
  ],
  "MT_COSTO_TOTAL": 250000,
  "MT_VIABLE": "SI"
}

IMPORTANTE:
- Responde SOLO con el JSON. Sin texto adicional.
- Genera acciones para cada OE que exista.
- Los costos deben ser realistas para proyectos de cooperacion internacional.
- MT_COSTO_TOTAL debe ser la suma exacta de todos los costo_eur.
- MT_VIABLE debe ser "SI" o "NO" (texto, no booleano).
- Las duraciones deben ser factibles dentro del plazo del proyecto."""

SKILL_FILES = [
    'agente_fase4_marco_teorico.md',
    'skill_f4_1_diseno_consulta_corpus.md',
    'skill_f4_1_curaduria_descriptores.md',
    'skill_f4_2_descarga_corpus.md',
    'skill_f4_2_control_calidad_descarga.md',
    'skill_f4_3_ranking_evidencia.md',
    'skill_f4_3_seleccion_evidencia.md',
    'skill_f4_4_ingenieria_indicadores.md',
    'skill_f4_4_validacion_indicadores.md',
    'skill_f4_5_sintesis_sustento.md',
    'skill_f4_6_costeo_unitario.md',
    'skill_f4_6_validacion_costos_referencia.md',
    'skill_f4_7_presupuesto_acciones.md',
    'skill_f4_7_validacion_presupuesto_acciones.md',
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



class AgentMarcoTeorico:
    """Agente que propone acciones basadas en evidencia para cada OE."""

    AGENT_ID = 'A19'
    AGENT_NAME = 'Marco Teorico y Acciones'
    PRODUCES = K.ALL_KEYS
    AGENT_DESCRIPTION = "Agente que construye el marco teorico del proyecto y define las acciones concretas por objetivo especifico. Incluye antecedentes, referentes teoricos, experiencias previas y estado del arte relevante al problema. Buscar cuando se necesiten antecedentes del proyecto, base teorica, lecciones aprendidas, o acciones previas en el sector."
    AGENT_ROLE_TAGS = ["marco teorico", "antecedentes", "estado del arte", "teoria del cambio", "lecciones aprendidas", "acciones", "referentes"]
    NARRATIVE_PLACEHOLDER = "{{THEORETICAL_FRAMEWORK}}"
    MEMORY_FILENAME = "marco_teorico"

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
        """Una pregunta opcional para contexto adicional."""
        return [
            {
                'field_key': 'contexto_adicional',
                'label': 'Contexto o restricciones adicionales para las acciones',
                'required': False,
                'help_text': (
                    'Puede indicar restricciones especificas, enfoques preferidos, '
                    'o contexto local relevante para la formulacion de acciones.'
                ),
            },
        ]

    def is_ready(self, project_id: str) -> bool:
        """Verifica si los datos upstream estan disponibles."""
        return self.store.has_keys(project_id, K.REQUIRES)

    def get_missing_requirements(self, project_id: str) -> list[str]:
        """Retorna las claves upstream que faltan."""
        return self.store.get_missing_keys(project_id, K.REQUIRES)

    def _build_prompt(self, project_id: str, user_inputs: dict = None) -> str:
        """Construye el prompt con datos de OEs, variables y convocatoria."""
        data = self.store.get_all_canonical(project_id)

        presupuesto = data.get('PROY_003', 'No especificado')
        duracion = data.get('PROY_004', 'No especificada')
        sectores = data.get('CONV_013', 'No especificado')
        acciones_elegibles = data.get('CONV_016', 'No especificado')
        acciones_no_elegibles = data.get('CONV_017', 'No especificado')

        oes_vis = []
        for i in range(1, 6):
            oe = data.get(f'OBJ_OE_{i:02d}', '')
            vi = data.get(f'VAR_VI_{i:02d}', '')
            if oe:
                dim = data.get(f'VAR_DIM_VI_{i:02d}', '')
                dim_text = ''
                if dim:
                    if isinstance(dim, list):
                        dim_text = json.dumps(dim, ensure_ascii=False)
                    else:
                        dim_text = str(dim)
                oes_vis.append(
                    f"OE_{i:02d}: {oe}\n"
                    f"  VI_{i:02d}: {vi}\n"
                    f"  Dimensiones: {dim_text if dim_text else 'No definidas'}"
                )

        contexto = ''
        if user_inputs and user_inputs.get('contexto_adicional'):
            contexto = f"\n\nCONTEXTO ADICIONAL DEL USUARIO:\n{user_inputs['contexto_adicional']}"

        prompt = f"""DATOS PARA MARCO TEORICO Y ACCIONES:

PRESUPUESTO MAXIMO: {presupuesto} EUR
DURACION DEL PROYECTO: {duracion} meses

SECTORES PRIORITARIOS:
{sectores}

ACCIONES ELEGIBLES:
{acciones_elegibles}

ACCIONES NO ELEGIBLES:
{acciones_no_elegibles}

OBJETIVOS ESPECIFICOS CON VARIABLES:
{chr(10).join(oes_vis) if oes_vis else 'Ninguno definido'}
{contexto}

Propone acciones concretas para cada OE con respaldo academico APA.
Calcula el costo total y evalua viabilidad.
Responde SOLO con JSON valido."""

        return prompt

    def validate(self, canonical: dict[str, Any]) -> list[str]:
        """Valida los datos producidos por este agente."""
        errors = []

        # Validar que exista al menos un grupo de acciones
        has_actions = False
        total_calculated = 0

        for i in range(1, 6):
            key = f'MT_ACT_OE_{i:02d}'
            actions = canonical.get(key)
            if not actions:
                continue
            has_actions = True

            if isinstance(actions, str):
                try:
                    actions = json.loads(actions)
                except json.JSONDecodeError:
                    errors.append(f'{key} no es JSON valido.')
                    continue

            if not isinstance(actions, list):
                errors.append(f'{key} debe ser una lista de acciones.')
                continue

            if len(actions) < 3:
                errors.append(f'{key} debe tener al menos 3 acciones (tiene {len(actions)}).')

            for j, act in enumerate(actions):
                if not isinstance(act, dict):
                    errors.append(f'{key}[{j}] no es un objeto valido.')
                    continue

                required_fields = ['id', 'descripcion', 'respaldo_apa', 'costo_eur', 'duracion_meses']
                for field in required_fields:
                    if field not in act:
                        errors.append(f'{key}[{j}] falta campo "{field}".')

                if 'costo_eur' in act:
                    try:
                        cost = int(act['costo_eur'])
                        if cost <= 0:
                            errors.append(f'{key}[{j}] costo_eur debe ser positivo.')
                        total_calculated += cost
                    except (ValueError, TypeError):
                        errors.append(f'{key}[{j}] costo_eur no es un numero valido.')

                if 'duracion_meses' in act:
                    try:
                        dur = int(act['duracion_meses'])
                        if dur <= 0:
                            errors.append(f'{key}[{j}] duracion_meses debe ser positivo.')
                    except (ValueError, TypeError):
                        errors.append(f'{key}[{j}] duracion_meses no es un numero valido.')

        if not has_actions:
            errors.append('No se genero ninguna accion (MT_ACT_OE_XX).')

        # Validar costo total
        costo_total = canonical.get(K.MT_COSTO_TOTAL)
        if costo_total is not None:
            try:
                ct = int(costo_total)
                if ct != total_calculated and total_calculated > 0:
                    errors.append(
                        f'MT_COSTO_TOTAL ({ct}) no coincide con la suma de acciones ({total_calculated}).'
                    )
            except (ValueError, TypeError):
                errors.append('MT_COSTO_TOTAL no es un numero valido.')
        else:
            errors.append('MT_COSTO_TOTAL esta ausente.')

        # Validar viabilidad
        viable = canonical.get(K.MT_VIABLE, '')
        if viable not in ('SI', 'NO'):
            errors.append(f'MT_VIABLE debe ser "SI" o "NO" (actual: "{viable}").')

        # Validar referencias
        refs = canonical.get(K.MT_REFERENCIAS)
        if not refs:
            errors.append('MT_REFERENCIAS esta vacio o ausente.')
        elif isinstance(refs, list) and len(refs) < 3:
            errors.append(f'MT_REFERENCIAS debe tener al menos 3 referencias (tiene {len(refs)}).')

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

    def _check_viability(self, canonical_data: dict, project_id: str) -> dict:
        """Verifica viabilidad presupuestaria y ajusta MT_VIABLE."""
        data = self.store.get_all_canonical(project_id)
        presupuesto_str = data.get('PROY_003', '0')

        try:
            presupuesto = float(str(presupuesto_str).replace(',', '').replace('.', ''))
        except ValueError:
            # Intentar extraer numero
            import re
            nums = re.findall(r'[\d]+', str(presupuesto_str))
            presupuesto = float(''.join(nums)) if nums else 0

        costo_total = canonical_data.get(K.MT_COSTO_TOTAL, 0)
        try:
            costo_total = float(costo_total)
        except (ValueError, TypeError):
            costo_total = 0

        if presupuesto > 0 and costo_total > presupuesto:
            canonical_data[K.MT_VIABLE] = 'NO'
        elif presupuesto > 0:
            canonical_data[K.MT_VIABLE] = 'SI'

        return canonical_data

    def execute(self, project_id: str, user_inputs: dict = None) -> dict[str, Any]:
        """Ejecuta el agente: propone acciones con respaldo academico."""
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

        user_prompt = self._build_prompt(project_id, user_inputs)

        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_prompt},
        ]

        llm_result = self.ai.generate(messages, max_tokens=6000, temperature=0.4)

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
            if key in parsed and parsed[key] is not None:
                canonical_data[key] = parsed[key]

        # Recalcular costo total para consistencia
        total_cost = 0
        for i in range(1, 6):
            actions = canonical_data.get(f'MT_ACT_OE_{i:02d}', [])
            if isinstance(actions, list):
                for act in actions:
                    if isinstance(act, dict) and 'costo_eur' in act:
                        try:
                            total_cost += int(act['costo_eur'])
                        except (ValueError, TypeError):
                            pass
        if total_cost > 0:
            canonical_data[K.MT_COSTO_TOTAL] = total_cost

        # Verificar viabilidad presupuestaria
        canonical_data = self._check_viability(canonical_data, project_id)

        if canonical_data.get(K.MT_VIABLE) == 'NO':
            warnings.append(
                f'VIABILIDAD: Costo total ({canonical_data.get(K.MT_COSTO_TOTAL, 0)} EUR) '
                f'excede presupuesto. Se requiere revision de acciones.'
            )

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

        # --- Block ACCIONES_POR_OE ---
        act_keys = [
            K.MT_ACCIONES_OE_01, K.MT_ACCIONES_OE_02, K.MT_ACCIONES_OE_03,
            K.MT_ACCIONES_OE_04, K.MT_ACCIONES_OE_05,
        ]
        act_entries = []
        for ak in act_keys:
            val = canonical.get(ak)
            if val is not None:
                act_entries.append({'key': ak, 'acciones': val})

        block_acciones = {
            'tag': 'marco_teorico_acciones_evidencia',
            'descripcion': (
                'Acciones basadas en evidencia academica por cada Objetivo '
                'Especifico, con referencias bibliograficas, costos estimados '
                'y justificacion teorica'
            ),
            'narrative_hint': (
                'Dato clave para A11 (presupuesto): cada accion incluye costo '
                'estimado. A20 usa para la seccion de marco teorico del documento. '
                'Las referencias en formato APA.'
            ),
            'valor': act_entries,
        }

        # --- Block REFERENCIAS ---
        block_referencias = {
            'tag': 'marco_teorico_bibliografia',
            'descripcion': (
                'Lista de referencias bibliograficas en formato APA 7ma edicion '
                'que respaldan las acciones propuestas'
            ),
            'narrative_hint': (
                'Para la seccion de bibliografia del documento. '
                'A20 las inserta al final del documento.'
            ),
            'valor': canonical.get(K.MT_REFERENCIAS),
        }

        # --- Block VIABILIDAD ---
        block_viabilidad = {
            'tag': 'marco_teorico_costo_viabilidad',
            'descripcion': (
                'Costo total estimado de todas las acciones propuestas y '
                'evaluacion de viabilidad presupuestaria (SI si cabe en el techo, '
                'NO si excede)'
            ),
            'narrative_hint': (
                'A11 lo usa como referencia cruzada para validar coherencia '
                'de su presupuesto detallado.'
            ),
            'valor': {
                K.MT_COSTO_TOTAL: canonical.get(K.MT_COSTO_TOTAL),
                K.MT_VIABLE: canonical.get(K.MT_VIABLE),
            },
        }

        data_section = {
            'acciones_por_oe': block_acciones,
            'referencias': block_referencias,
            'viabilidad': block_viabilidad,
        }

        # --- Narrative ---
        costo = canonical.get(K.MT_COSTO_TOTAL, '?')
        viable = canonical.get(K.MT_VIABLE, '?')
        refs = canonical.get(K.MT_REFERENCIAS)
        n_refs = len(refs) if isinstance(refs, list) else 0
        narrative_content = (
            f"Marco teorico con {len(act_entries)} acciones por OE. "
            f"Costo total estimado: {costo}. Viabilidad: {viable}. "
            f"{n_refs} referencias APA."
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
