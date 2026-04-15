"""Agente 1: Extractor de Acciones por OE/RE.

Consulta RAG 2 capas, identifica acciones por OE/RE,
detalla cada accion (nombre, descripcion, entregable, frecuencia,
duracion, dependencia, ubicacion, poblacion).

USA LLM.
"""
import json
import logging
import re
from pathlib import Path

logger = logging.getLogger(__name__)

SKILL_FILES = ['skill-action-extractor.md']

SYSTEM_PROMPT = """\
Eres un consultor senior en cooperacion internacional con 20+ anios de experiencia \
en formulacion de proyectos con Enfoque de Marco Logico (EML/PCM).

Tu tarea es EXTRAER y DETALLAR las acciones del proyecto, organizadas por \
Objetivo Especifico (OE) y Resultado Esperado (RE).

PROCEDIMIENTO:
1. Analiza el contexto del proyecto (OG, OEs, REs, problema central, zona, poblacion)
2. Para cada RE, identifica las acciones necesarias
3. Detalla cada accion con: nombre, descripcion, proposito, entregable, frecuencia, \
   duracion, dependencias, ubicacion, poblacion objetivo
4. Justifica como cada accion contribuye a su RE

REGLAS:
- Minimo 1 accion por RE
- Cada accion debe tener un entregable concreto y medible
- Las duraciones deben sumar coherentemente dentro del cronograma del proyecto
- Las dependencias deben ser logicas (no circulares)
- Si la informacion upstream incluye acciones, refinarias y completar campos faltantes
- Si no hay acciones upstream, proponer acciones basadas en el contexto del proyecto y RAG Capa 2

FORMATO DE RESPUESTA — JSON PURO (sin markdown, sin ```):
{
  "acciones": [
    {
      "oe_id": "OE_01",
      "re_id": "RE_01_01",
      "accion_id": "ACC_01_01_01",
      "nombre_accion": "Capacitacion en tecnicas de riego",
      "descripcion": "Talleres de 3 dias para 120 agricultores en tecnicas de riego eficiente",
      "proposito": "Fortalecer capacidades tecnicas en manejo de agua",
      "entregable": "120 agricultores capacitados con certificado",
      "frecuencia": "2 talleres por trimestre",
      "duracion_meses": 3,
      "mes_inicio": 4,
      "mes_fin": 6,
      "dependencia": null,
      "lugar_ejecucion": "Vila Vila, Cochabamba",
      "poblacion_objetivo": "120 familias agricultoras",
      "justificacion_re": "Esta accion contribuye al RE porque..."
    }
  ]
}
"""


def _load_skills() -> str:
    skills_dir = Path(__file__).resolve().parent.parent / 'skills'
    fragments = []
    for filename in SKILL_FILES:
        path = skills_dir / filename
        if path.exists():
            fragments.append(path.read_text(encoding='utf-8').strip())
    return '\n\n'.join(fragments)


class ActionExtractorAgent:
    """Agente 1: Extrae acciones del proyecto via RAG + LLM."""

    def __init__(self, ai_service, store):
        self.ai = ai_service
        self.store = store
        self.skill_context = _load_skills()

    def execute(self, project_id: str, project_context: dict) -> dict:
        """Ejecuta la extraccion de acciones.

        Args:
            project_id: ID del proyecto
            project_context: Contexto del proyecto desde RAG Capa 1
                             (OG, OEs, REs, acciones existentes, etc.)

        Returns:
            dict con 'success', 'acciones' (list), 'errors', 'warnings'
        """
        warnings = []
        errors = []

        # --- RAG Capa 1: Memoria del proyecto ---
        rag_context = self._query_rag_layer1(project_id, project_context)

        # --- RAG Capa 2: Biblioteca operativa ---
        rag_library = self._query_rag_layer2(project_id, project_context)

        # --- Construir prompt ---
        user_content = self._build_user_prompt(project_context, rag_context, rag_library)

        system = SYSTEM_PROMPT
        if self.skill_context:
            system += f'\n\nMARCO OPERATIVO:\n{self.skill_context}'

        messages = [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': user_content},
        ]

        # --- Llamada LLM ---
        result = self.ai.generate(messages, max_tokens=8000, temperature=0.3)
        if not result.success:
            return {
                'success': False, 'acciones': [],
                'errors': [f'LLM error: {result.error}'],
                'warnings': warnings,
                'tokens_used': result.tokens_in + result.tokens_out,
            }

        # --- Parsear respuesta ---
        acciones = self._parse_response(result.content)
        if not acciones:
            logger.error('Parse failed. Raw (first 500): %s', result.content[:500])
            return {
                'success': False, 'acciones': [],
                'errors': [f'No se pudieron extraer acciones. '
                           f'Tokens: in={result.tokens_in} out={result.tokens_out}. '
                           f'Respuesta (inicio): {result.content[:200]}'],
                'warnings': warnings,
                'tokens_used': result.tokens_in + result.tokens_out,
            }

        # --- Validar minimos ---
        re_ids_with_actions = {a['re_id'] for a in acciones if a.get('re_id')}
        re_ids_expected = set()
        for key, val in project_context.items():
            if 'RE' in str(key) or 'resultado' in str(key).lower():
                re_ids_expected.add(str(key))

        return {
            'success': True,
            'acciones': acciones,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': result.tokens_in + result.tokens_out,
        }

    _RAG_MAX_CHARS = 8000  # limite de chars del RAG para no explotar el prompt

    def _query_rag_layer1(self, project_id: str, context: dict) -> str:
        """RAG Capa 1: Busca en memoria del proyecto (limitado)."""
        parts = []

        if hasattr(self.store, 'search_memory_semantic'):
            result = self.store.search_memory_semantic(
                project_id,
                'objetivo general especifico resultados acciones actividades'
            )
            if result:
                parts.append(f"Agente upstream: {result.get('agent_name', 'desconocido')}")
                summary = result.get('narrative_summary', '')
                if summary:
                    parts.append(f"Resumen: {summary[:500]}")
                for item in result.get('data_items', [])[:8]:
                    desc = item.get('descripcion', '')
                    val = str(item.get('valor', ''))[:200]
                    if val:
                        parts.append(f"- {desc}: {val}")

        text = '\n'.join(parts)
        return text[:self._RAG_MAX_CHARS] if text else ''

    def _query_rag_layer2(self, project_id: str, context: dict) -> str:
        """RAG Capa 2: Busca en biblioteca operativa (limitado)."""
        parts = []
        if hasattr(self.store, 'search_memory_semantic'):
            result = self.store.search_memory_semantic(
                project_id,
                'actividades tipicas sector patrones operativos recursos necesarios'
            )
            if result and result.get('data_items'):
                parts.append("Patrones operativos de referencia:")
                for item in result.get('data_items', [])[:5]:
                    val = str(item.get('valor', ''))[:200]
                    parts.append(f"- {item.get('descripcion', '')}: {val}")

        text = '\n'.join(parts)
        return text[:self._RAG_MAX_CHARS] if text else ''

    # Claves prioritarias para extraccion de acciones (las mas informativas)
    _PRIORITY_KEYS = [
        'PROY_001', 'PROY_003', 'PROY_004', 'PROY_005', 'PROY_007',
        'DEL_001', 'DEL_002', 'DEL_004', 'DEL_008', 'DEL_013', 'DEL_014',
        'ORA_OG', 'ORA_OE',
        'ORA_R1', 'ORA_R2', 'ORA_R3', 'ORA_R4', 'ORA_R5',
        'ORA_CRONOGRAMA', 'ORA_PRESUPUESTO_TOTAL', 'ORA_PRESUPUESTO_R',
        'ORA_RRHH_ESTRUCTURA',
    ]
    # Prefijos de acciones existentes upstream (incluir todas)
    _ACTION_PREFIXES = ('ORA_ACT_',)

    def _build_user_prompt(self, context: dict, rag_l1: str, rag_l2: str) -> str:
        """Construye el prompt de usuario con contexto filtrado y compacto."""
        parts = ['CONTEXTO DEL PROYECTO:\n']

        # 1. Claves prioritarias
        for key in self._PRIORITY_KEYS:
            val = context.get(key)
            if not val:
                continue
            val_str = str(val)[:200]
            parts.append(f"- {key}: {val_str}")

        # 2. Acciones upstream (ORA_ACT_*) — estas son la base
        for key, val in context.items():
            if any(key.startswith(p) for p in self._ACTION_PREFIXES):
                if val and str(val).strip():
                    parts.append(f"- {key}: {str(val)[:250]}")

        if rag_l1:
            parts.append(f'\nDATOS DE MEMORIA DEL PROYECTO (RAG Capa 1):\n{rag_l1}')

        if rag_l2:
            parts.append(f'\nBIBLIOTECA OPERATIVA (RAG Capa 2):\n{rag_l2}')

        parts.append('\nGenera la lista completa de acciones en formato JSON.')
        return '\n'.join(parts)

    def _parse_response(self, content: str) -> list[dict]:
        """Parsea la respuesta del LLM a lista de acciones."""
        # Limpiar markdown
        cleaned = content.strip()
        cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            # Intentar extraer JSON embebido
            match = re.search(r'\{[\s\S]*\}', cleaned)
            if match:
                try:
                    data = json.loads(match.group())
                except json.JSONDecodeError:
                    logger.error('No se pudo parsear JSON del LLM')
                    return []
            else:
                return []

        if isinstance(data, dict) and 'acciones' in data:
            return data['acciones']
        if isinstance(data, list):
            return data
        return []
