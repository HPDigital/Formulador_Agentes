"""Agente A07 — Operacionalizacion de Variables.

Operacionaliza las variables de investigacion:
- VD (variable dependiente) desde el OG.
- VIs (variables independientes) desde cada OE.
- Dimensiones e indicadores para cada VI.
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

BASE_SYSTEM_PROMPT = """Eres un experto en operacionalizacion de variables, monitoreo y gestion por resultados.
Tu tarea es operacionalizar las variables del proyecto a partir de los objetivos e hipotesis.

REGLAS DE OPERACIONALIZACION:

1. VARIABLE DEPENDIENTE (VD):
   - Es lo que CAMBIA como resultado de la intervencion.
   - Se extrae del Objetivo General (OG).
   - Ejemplo: Si OG = "Contribuir a la mejora de condiciones de vida...",
     entonces VD = "Condiciones de vida de las comunidades rurales".
   - Debe ser observable y medible.

2. VARIABLES INDEPENDIENTES (VI_01 a VI_05):
   - Son lo que CAUSA el cambio en la VD.
   - Se extraen de cada Objetivo Especifico (OE).
   - Una VI por cada OE.
   - Ejemplo: Si OE_01 = "Mejorar el acceso a agua potable...",
     entonces VI_01 = "Acceso a agua potable".

3. DIMENSIONES E INDICADORES:
   - Cada VI tiene 2-4 dimensiones.
   - Cada dimension tiene 2-3 indicadores medibles.
   - Las dimensiones descomponen la variable en aspectos observables.
   - Los indicadores son metricas concretas y cuantificables.
   - Formato JSON para dimensiones:
     [
       {
         "dimension": "Nombre de la dimension",
         "indicadores": [
           "Indicador 1: descripcion medible",
           "Indicador 2: descripcion medible"
         ]
       }
     ]

COHERENCIA:
- VD debe alinearse con la hipotesis general (HG).
- Cada VI debe alinearse con su hipotesis especifica (HE).
- Los indicadores deben ser verificables con fuentes de datos accesibles.
- El problema central contextualiza toda la operacionalizacion.

FORMATO DE RESPUESTA (JSON estricto):
{
  "VAR_VD": "Nombre de la variable dependiente",
  "VAR_VI_01": "Nombre de variable independiente 1",
  "VAR_VI_02": "Nombre de variable independiente 2",
  ...
  "VAR_DIM_VI_01": [
    {"dimension": "Dim 1", "indicadores": ["Ind 1.1", "Ind 1.2"]},
    {"dimension": "Dim 2", "indicadores": ["Ind 2.1", "Ind 2.2"]}
  ],
  "VAR_DIM_VI_02": [
    {"dimension": "Dim 1", "indicadores": ["Ind 1.1", "Ind 1.2"]},
    {"dimension": "Dim 2", "indicadores": ["Ind 2.1", "Ind 2.2"]}
  ],
  ...
}

IMPORTANTE:
- Responde SOLO con el JSON. Sin texto adicional.
- Genera tantas VI y DIM_VI como OEs existan.
- Las dimensiones deben ser JSON valido (lista de objetos).
- Los indicadores deben ser especificos, medibles y verificables.
- Usa terminologia tecnica de investigacion social."""

SKILL_FILES = [
    'agente_fase6_7_operacional.md',
    'skill_f6_1_matriz_operacionalizacion.md',
    'skill_f6_1_revision_protocolo_medicion.md',
    'skill_f7_1_ensamblaje_marco_logico_oficial.md',
    'skill_f7_1_validacion_exportacion.md',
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



class AgentOperacionalizacion:
    """Agente que operacionaliza variables del proyecto."""

    AGENT_ID = 'A18'
    AGENT_NAME = 'Operacionalizacion de Variables'
    PRODUCES = K.ALL_KEYS
    AGENT_DESCRIPTION = "Agente que operacionaliza las variables del proyecto, definiendo indicadores medibles para cada objetivo especifico. Establece dimensiones, variables, indicadores, unidades de medida, fuentes de datos y frecuencia de medicion. Buscar cuando se necesiten indicadores operativos, variables de medicion, o el plan de monitoreo y evaluacion."
    AGENT_ROLE_TAGS = ["operacionalizacion", "variables", "indicadores", "medicion", "monitoreo", "evaluacion", "unidades de medida"]
    NARRATIVE_PLACEHOLDER = "{{VARIABLE_OPERATIONALIZATION}}"
    MEMORY_FILENAME = "operacionalizacion_variables"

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
        """Construye el prompt con datos de objetivos e hipotesis."""
        data = self.store.get_all_canonical(project_id)

        og = data.get('OBJ_OG', '')
        prob_central = data.get('PROB_001', '')
        hg = data.get('MC_HG', '')

        oes = []
        hes = []
        for i in range(1, 6):
            oe = data.get(f'OBJ_OE_{i:02d}', '')
            he = data.get(f'MC_HE_{i:02d}', '')
            if oe:
                oes.append(f"OE_{i:02d}: {oe}")
            if he:
                hes.append(f"HE_{i:02d}: {he}")

        prompt = f"""DATOS PARA OPERACIONALIZACION DE VARIABLES:

PROBLEMA CENTRAL:
{prob_central}

OBJETIVO GENERAL (OG):
{og}

HIPOTESIS GENERAL (HG):
{hg}

OBJETIVOS ESPECIFICOS:
{chr(10).join(oes) if oes else 'Ninguno definido'}

HIPOTESIS ESPECIFICAS:
{chr(10).join(hes) if hes else 'Ninguna definida'}

Operacionaliza las variables segun las reglas indicadas.
Genera VD desde OG, una VI por cada OE, y dimensiones con indicadores para cada VI.
Responde SOLO con JSON valido."""

        return prompt

    def validate(self, canonical: dict[str, Any]) -> list[str]:
        """Valida los datos producidos por este agente."""
        errors = []

        # Validar VD
        vd = canonical.get(K.VAR_VD, '')
        if not vd:
            errors.append('Variable dependiente (VAR_VD) esta vacia o ausente.')

        # Validar al menos una VI
        has_vi = any(canonical.get(f'VAR_VI_{i:02d}') for i in range(1, 6))
        if not has_vi:
            errors.append('No se genero ninguna variable independiente (VAR_VI_XX).')

        # Validar dimensiones
        for i in range(1, 6):
            vi = canonical.get(f'VAR_VI_{i:02d}', '')
            dim_key = f'VAR_DIM_VI_{i:02d}'
            dims = canonical.get(dim_key)

            if vi and not dims:
                errors.append(f'{dim_key} falta para VI_{i:02d}.')
            elif dims:
                # Verificar que sea una lista valida
                if isinstance(dims, str):
                    try:
                        dims_parsed = json.loads(dims)
                    except json.JSONDecodeError:
                        errors.append(f'{dim_key} no es JSON valido.')
                        continue
                else:
                    dims_parsed = dims

                if not isinstance(dims_parsed, list):
                    errors.append(f'{dim_key} debe ser una lista de dimensiones.')
                    continue

                if len(dims_parsed) < 2:
                    errors.append(f'{dim_key} debe tener al menos 2 dimensiones.')

                for j, dim in enumerate(dims_parsed):
                    if not isinstance(dim, dict):
                        errors.append(f'{dim_key}[{j}] no es un objeto valido.')
                        continue
                    if 'dimension' not in dim:
                        errors.append(f'{dim_key}[{j}] falta campo "dimension".')
                    if 'indicadores' not in dim:
                        errors.append(f'{dim_key}[{j}] falta campo "indicadores".')
                    elif not isinstance(dim['indicadores'], list) or len(dim['indicadores']) < 2:
                        errors.append(
                            f'{dim_key}[{j}] debe tener al menos 2 indicadores.'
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
        """Ejecuta el agente: operacionaliza variables."""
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

        llm_result = self.ai.generate(messages, max_tokens=4000, temperature=0.3)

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
                val = parsed[key]
                # Asegurar que las dimensiones sean JSON serializable
                if key.startswith('VAR_DIM_') and isinstance(val, list):
                    canonical_data[key] = val
                elif key.startswith('VAR_DIM_') and isinstance(val, str):
                    # Intentar parsear si viene como string
                    try:
                        canonical_data[key] = json.loads(val)
                    except json.JSONDecodeError:
                        canonical_data[key] = val
                else:
                    canonical_data[key] = val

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

        # --- Block VARIABLE_DEPENDIENTE ---
        block_vd = {
            'tag': 'operacionalizacion_variable_dependiente',
            'descripcion': (
                'Variable dependiente del proyecto derivada del Objetivo General, '
                'con dimensiones, indicadores de medicion y escala'
            ),
            'narrative_hint': (
                'Para seccion de operacionalizacion del documento y diseno '
                'del sistema de monitoreo y evaluacion (M&E).'
            ),
            'valor': canonical.get(K.VAR_VD),
        }

        # --- Block VARIABLES_INDEPENDIENTES ---
        vi_keys = [K.VAR_VI_01, K.VAR_VI_02, K.VAR_VI_03, K.VAR_VI_04, K.VAR_VI_05]
        dim_keys = [K.VAR_DIM_VI_01, K.VAR_DIM_VI_02, K.VAR_DIM_VI_03, K.VAR_DIM_VI_04, K.VAR_DIM_VI_05]
        vi_entries = []
        for vi_k, dim_k in zip(vi_keys, dim_keys):
            vi_val = canonical.get(vi_k)
            dim_val = canonical.get(dim_k)
            if vi_val is not None:
                vi_entries.append({
                    'variable': vi_val,
                    'variable_key': vi_k,
                    'dimensiones': dim_val,
                    'dimensiones_key': dim_k,
                })

        n_dims = 0
        for entry in vi_entries:
            dims = entry.get('dimensiones')
            if isinstance(dims, list):
                n_dims += len(dims)

        block_vi = {
            'tag': 'operacionalizacion_variables_independientes',
            'descripcion': (
                'Variables independientes derivadas de los Objetivos Especificos, '
                'cada una con dimensiones, indicadores, unidades de medida, escalas '
                'y fuentes de datos para su medicion'
            ),
            'narrative_hint': (
                'Para la matriz de operacionalizacion y plan de monitoreo. '
                'Define que medir, como medir y donde encontrar los datos. '
                'A20 lo presenta como tabla.'
            ),
            'valor': vi_entries,
        }

        data_section = {
            'variable_dependiente': block_vd,
            'variables_independientes': block_vi,
        }

        # --- Narrative ---
        vd_val = canonical.get(K.VAR_VD, '') or ''
        vd_preview = vd_val[:80] if isinstance(vd_val, str) else str(vd_val)[:80]
        narrative_content = (
            f"Variable dependiente: {vd_preview}. "
            f"{len(vi_entries)} variables independientes definidas con {n_dims} dimensiones."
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
