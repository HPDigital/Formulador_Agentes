"""Agente A06: Analisis de Actores (Stakeholder Mapping).

Mapeo sistematico de actores con doble clasificacion (naturaleza institucional + rol),
problemas percibidos vinculados al arbol, Matriz Poder-Interes, relaciones inter-actores,
riesgos de conflicto y supuestos candidatos para el Marco Logico.
Produce doble salida: JSON canonico para pipeline + narrativa markdown para documento.
"""
import json
import logging
import re
import time
from pathlib import Path

from canonical_keys import K
from ai_service import get_ai_service

logger = logging.getLogger(__name__)

# --- Constantes de validacion ---

TIPOS_INSTITUCIONALES = {
    'gobierno_nacional', 'gobierno_local', 'sociedad_civil',
    'sector_privado', 'academia', 'cooperacion_internacional',
    'organizacion_base',
}

ROLES_PROYECTO = {
    'beneficiario_directo', 'beneficiario_indirecto', 'ejecutor',
    'co_ejecutor', 'financiador', 'facilitador', 'regulador',
    'opositor_potencial', 'aliado_estrategico',
}

ESTRATEGIAS_VALIDAS = {
    'gestionar_de_cerca', 'mantener_satisfecho',
    'mantener_informado', 'monitorear',
}

ACTITUDES_VALIDAS = {'favorable', 'neutral', 'resistente'}

PROBABILIDADES = {'alta', 'media', 'baja'}
IMPACTOS = {'alto', 'medio', 'bajo'}
INTENSIDADES = {'alta', 'media', 'baja'}
TIPOS_RELACION = {'alianza', 'tension', 'dependencia', 'competencia', 'subordinacion'}
NIVELES_ML = {'resultado', 'proposito', 'fin', 'actividad'}
CRITICIDADES = {'alta', 'media', 'baja'}

MIN_ACTORES = 10
MIN_RELACIONES = 5
MIN_SUPUESTOS = 3

# --- System prompt base ---

BASE_SYSTEM_PROMPT = """\
Eres un consultor experto en PCM (Project Cycle Management) con mas de 20 anios \
de experiencia en formulacion de proyectos de cooperacion internacional para \
organizaciones ejecutoras, gobiernos, financiadores y redes territoriales \
(EU/EuropeAid, FAO, UNDP, IFAD, NORAD, ASDI).

Tu tarea es realizar un ANALISIS DE ACTORES (stakeholder analysis) completo \
para el proyecto proporcionado. Debes producir DOS bloques de salida:

=== BLOQUE 1: JSON CANONICO ===
Produce un bloque JSON entre marcadores ```json ... ``` con la siguiente estructura:
{
  "actores": [
    {
      "id": "ACT_01",
      "nombre": "nombre completo del actor",
      "tipo_institucional": "gobierno_nacional|gobierno_local|sociedad_civil|sector_privado|academia|cooperacion_internacional|organizacion_base",
      "rol_proyecto": "beneficiario_directo|beneficiario_indirecto|ejecutor|co_ejecutor|financiador|facilitador|regulador|opositor_potencial|aliado_estrategico",
      "problemas_percibidos": ["PROB_CD_01", "PROB_CSD_02"],
      "intereses": "descripcion concreta de intereses",
      "recursos_capacidades": "financieros, tecnicos, humanos, legales, territoriales",
      "poder": 1-5,
      "interes": 1-5,
      "actitud": "favorable|neutral|resistente",
      "oe_vinculados": ["OBJ_OE_01"],
      "estrategia": "gestionar_de_cerca|mantener_satisfecho|mantener_informado|monitorear",
      "descripcion": "relacion con el proyecto"
    }
  ],
  "mapa_poder_interes": {
    "gestionar_de_cerca": ["ACT_01"],
    "mantener_satisfecho": ["ACT_02"],
    "mantener_informado": ["ACT_03"],
    "monitorear": ["ACT_04"]
  },
  "relaciones": [
    {
      "actor_a": "ACT_01",
      "actor_b": "ACT_02",
      "tipo": "alianza|tension|dependencia|competencia|subordinacion",
      "descripcion": "descripcion concreta",
      "intensidad": "alta|media|baja"
    }
  ],
  "vinculacion_oe": {
    "OBJ_OE_01": ["ACT_01", "ACT_02"]
  },
  "riesgos_conflicto": [
    {
      "descripcion": "descripcion concreta del riesgo",
      "actores_involucrados": ["ACT_01", "ACT_06"],
      "probabilidad": "alta|media|baja",
      "impacto": "alto|medio|bajo",
      "mitigacion": "estrategia concreta"
    }
  ],
  "supuestos_candidatos_ml": [
    {
      "texto": "formulacion del supuesto",
      "nivel_ml": "resultado|proposito|fin|actividad",
      "actor_origen": "ACT_01",
      "criticidad": "alta|media|baja"
    }
  ]
}

=== BLOQUE 2: NARRATIVA MARKDOWN ===
Produce un bloque narrativo entre marcadores ```markdown ... ``` con los headings \
obligatorios definidos en el skill (## Analisis de Actores, ### Contexto del analisis, \
### Tabla principal de actores, etc.). Extension minima: 2000 palabras.

REGLAS CRITICAS:
1. Minimo 10 actores. Al menos 1 por cada tipo institucional.
2. Al menos 1 opositor potencial.
3. DOBLE clasificacion: tipo_institucional + rol_proyecto.
4. problemas_percibidos DEBEN referenciar PROB_CD_xx, PROB_CSD_xx o PROB_CE_xx reales del arbol upstream.
5. oe_vinculados DEBEN referenciar OBJ_OE_xx reales del arbol upstream.
6. Escala poder/interes: 1-5. Coherencia estrategia-cuadrante obligatoria:
   - poder>=3 AND interes>=3 -> gestionar_de_cerca
   - poder>=3 AND interes<3 -> mantener_satisfecho
   - poder<3 AND interes>=3 -> mantener_informado
   - poder<3 AND interes<3 -> monitorear
7. TODOS los OEs deben tener al menos 1 actor vinculado.
8. TODAS las causas directas (PROB_CD_xx) deben tener al menos 1 actor que las percibe.
9. Minimo 5 relaciones inter-actores, minimo 3 supuestos candidatos ML.
10. Regla C18: copiar TEXTUALMENTE los datos canonicos (problema, beneficiarios, OG, OEs, ONG).
11. Tono: consultor senior PCM/EuropeAid. PROHIBIDO: meta-comentarios, frases genericas.
"""

SKILL_FILES = [
    'skill_analisis_actores.md',
    'skill_riesgos_supuestos.md',
]


def _build_system_prompt() -> str:
    """Construye el system prompt inyectando los skills disponibles."""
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


class AgentMatrizActores:
    """Agente A06: Analisis de Actores con mapeo poder-interes ampliado."""

    AGENT_ID = 'A09'
    AGENT_NAME = 'Analisis de Actores'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    AGENT_DESCRIPTION = "Agente que realiza el analisis de actores (stakeholder mapping) del proyecto. Identifica partes interesadas, evalua su poder e interes, define estrategias de relacionamiento y clasifica actores en la matriz poder-interes. Buscar cuando se necesite informacion sobre actores clave, aliados, opositores, o estrategias de participacion."
    AGENT_ROLE_TAGS = ["actores", "stakeholders", "partes interesadas", "poder-interes", "aliados", "participacion", "mapeo de actores"]
    NARRATIVE_PLACEHOLDER = "{{STAKEHOLDER_ANALYSIS}}"
    MEMORY_FILENAME = "analisis_actores"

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

    # ── Preguntas interactivas ──

    def get_questions(self):
        """A06 tiene 1 input opcional."""
        return [
            {
                'field_key': 'actores_adicionales',
                'label': 'Actores adicionales a considerar',
                'field_type': 'textarea',
                'required': False,
                'help_text': ('Opcional: liste actores que deban incluirse en el '
                              'analisis (uno por linea, con descripcion breve)'),
                'placeholder': ('Ej:\nAlcaldia de Cochabamba - gobierno local\n'
                                'UNICEF - cooperacion internacional'),
                'maps_to': None,
            },
        ]

    # ── Validacion ampliada ──

    def validate(self, canonical_data):
        """Valida los datos canonicos producidos con todas las reglas de negocio."""
        errors = []

        # --- ACT_LISTA ---
        actores = canonical_data.get(K.ACT_LISTA)
        if not actores:
            errors.append('ACT_LISTA: Lista de actores no generada')
            return errors

        if not isinstance(actores, list):
            errors.append('ACT_LISTA: Debe ser una lista')
            return errors

        if len(actores) < MIN_ACTORES:
            errors.append(
                f'ACT_LISTA: Se requieren al menos {MIN_ACTORES} actores '
                f'(encontrados: {len(actores)})'
            )

        tipos_encontrados = set()
        roles_encontrados = set()
        tiene_opositor = False
        problemas_referenciados = set()
        oes_con_actor = set()

        for idx, actor in enumerate(actores):
            prefix = f'ACT_LISTA[{idx}]'

            # Campos obligatorios
            if not actor.get('nombre'):
                errors.append(f'{prefix}: Actor sin nombre')
            if not actor.get('id'):
                errors.append(f'{prefix}: Actor sin id')

            # Tipo institucional
            tipo = actor.get('tipo_institucional', '')
            if tipo not in TIPOS_INSTITUCIONALES:
                errors.append(
                    f'{prefix}: tipo_institucional "{tipo}" no valido. '
                    f'Opciones: {", ".join(sorted(TIPOS_INSTITUCIONALES))}'
                )
            else:
                tipos_encontrados.add(tipo)

            # Rol en el proyecto
            rol = actor.get('rol_proyecto', '')
            if rol not in ROLES_PROYECTO:
                errors.append(
                    f'{prefix}: rol_proyecto "{rol}" no valido. '
                    f'Opciones: {", ".join(sorted(ROLES_PROYECTO))}'
                )
            else:
                roles_encontrados.add(rol)
                if rol == 'opositor_potencial':
                    tiene_opositor = True

            # Poder (1-5)
            poder = actor.get('poder', 0)
            if not isinstance(poder, (int, float)) or not (1 <= poder <= 5):
                errors.append(f'{prefix}: Poder debe ser 1-5 (valor: {poder})')

            # Interes (1-5)
            interes = actor.get('interes', 0)
            if not isinstance(interes, (int, float)) or not (1 <= interes <= 5):
                errors.append(f'{prefix}: Interes debe ser 1-5 (valor: {interes})')

            # Actitud
            actitud = actor.get('actitud', '')
            if actitud not in ACTITUDES_VALIDAS:
                errors.append(f'{prefix}: Actitud "{actitud}" no valida')

            # Estrategia
            estrategia = actor.get('estrategia', '')
            if estrategia not in ESTRATEGIAS_VALIDAS:
                errors.append(f'{prefix}: Estrategia "{estrategia}" no valida')

            # Coherencia poder/interes <-> estrategia
            if (isinstance(poder, (int, float)) and isinstance(interes, (int, float))
                    and estrategia in ESTRATEGIAS_VALIDAS):
                esperada = _estrategia_esperada(poder, interes)
                if estrategia != esperada:
                    errors.append(
                        f'{prefix}: Incoherencia poder/interes-estrategia: '
                        f'poder={poder}, interes={interes} -> esperada '
                        f'"{esperada}", asignada "{estrategia}"'
                    )

            # Problemas percibidos (deben ser PROB_xx reales)
            problemas = actor.get('problemas_percibidos', [])
            if isinstance(problemas, list):
                for p in problemas:
                    problemas_referenciados.add(p)

            # OE vinculados
            oes = actor.get('oe_vinculados', [])
            if isinstance(oes, list):
                for oe in oes:
                    oes_con_actor.add(oe)

        # Al menos 1 por tipo institucional
        missing_tipos = TIPOS_INSTITUCIONALES - tipos_encontrados
        if missing_tipos:
            errors.append(
                f'ACT_LISTA: Faltan actores de tipo institucional: '
                f'{", ".join(sorted(missing_tipos))}'
            )

        # Al menos 1 opositor
        if not tiene_opositor:
            errors.append('ACT_LISTA: Se requiere al menos 1 actor con rol opositor_potencial')

        # --- ACT_MAPA_PI ---
        mapa = canonical_data.get(K.ACT_MAPA_PI)
        if not mapa:
            errors.append('ACT_MAPA_PI: Mapa poder-interes no generado')
        elif isinstance(mapa, dict):
            for cuadrante in ESTRATEGIAS_VALIDAS:
                if cuadrante not in mapa:
                    errors.append(f'ACT_MAPA_PI: Falta cuadrante "{cuadrante}"')

        # --- ACT_RELACIONES ---
        relaciones = canonical_data.get(K.ACT_RELACIONES)
        if not relaciones:
            errors.append('ACT_RELACIONES: No se generaron relaciones inter-actores')
        elif isinstance(relaciones, list):
            if len(relaciones) < MIN_RELACIONES:
                errors.append(
                    f'ACT_RELACIONES: Se requieren al menos {MIN_RELACIONES} '
                    f'relaciones (encontradas: {len(relaciones)})'
                )
            for idx, rel in enumerate(relaciones):
                tipo_rel = rel.get('tipo', '')
                if tipo_rel not in TIPOS_RELACION:
                    errors.append(
                        f'ACT_RELACIONES[{idx}]: tipo "{tipo_rel}" no valido'
                    )

        # --- ACT_VINC_OE ---
        vinc = canonical_data.get(K.ACT_VINC_OE)
        if not vinc:
            errors.append('ACT_VINC_OE: No se genero vinculacion actores-OE')

        # --- ACT_RIESGOS ---
        riesgos = canonical_data.get(K.ACT_RIESGOS)
        if not riesgos:
            errors.append('ACT_RIESGOS: No se generaron riesgos de conflicto')

        # --- ACT_SUPUESTOS ---
        supuestos = canonical_data.get(K.ACT_SUPUESTOS)
        if not supuestos:
            errors.append('ACT_SUPUESTOS: No se generaron supuestos candidatos')
        elif isinstance(supuestos, list):
            if len(supuestos) < MIN_SUPUESTOS:
                errors.append(
                    f'ACT_SUPUESTOS: Se requieren al menos {MIN_SUPUESTOS} '
                    f'supuestos (encontrados: {len(supuestos)})'
                )
            alta_count = sum(1 for s in supuestos if s.get('criticidad') == 'alta')
            if alta_count < 1:
                errors.append('ACT_SUPUESTOS: Al menos 1 supuesto debe tener criticidad alta')

        # --- ACT_NARRATIVA ---
        narrativa = canonical_data.get(K.ACT_NARRATIVA)
        if not narrativa:
            errors.append('ACT_NARRATIVA: No se genero narrativa')
        elif isinstance(narrativa, str):
            word_count = len(narrativa.split())
            if word_count < 800:
                errors.append(
                    f'ACT_NARRATIVA: Extension insuficiente ({word_count} palabras, '
                    f'minimo 800)'
                )

        return errors

    def validate_upstream_coherence(self, canonical_data, upstream_data):
        """Valida coherencia de los datos producidos contra datos upstream."""
        warnings = []

        actores = canonical_data.get(K.ACT_LISTA, [])
        if not isinstance(actores, list):
            return warnings

        # Recolectar OEs reales del upstream
        oes_reales = set()
        for i in range(1, 6):
            key = f'OBJ_OE_{i:02d}'
            if upstream_data.get(key):
                oes_reales.add(key)

        # Recolectar causas directas reales del upstream
        causas_directas_reales = set()
        for i in range(1, 6):
            key = f'PROB_CD_{i:02d}'
            if upstream_data.get(key):
                causas_directas_reales.add(key)

        # Recolectar todos los PROB_xx reales
        prob_reales = set()
        for prefix in ('PROB_CD_', 'PROB_CE_', 'PROB_CSD_', 'PROB_CSI_'):
            for i in range(1, 6):
                key = f'{prefix}{i:02d}'
                if upstream_data.get(key):
                    prob_reales.add(key)

        # Verificar que todos los OEs tengan al menos 1 actor
        oes_con_actor = set()
        problemas_referenciados = set()

        for actor in actores:
            for oe in actor.get('oe_vinculados', []):
                oes_con_actor.add(oe)
            for prob in actor.get('problemas_percibidos', []):
                problemas_referenciados.add(prob)

        oes_sin_actor = oes_reales - oes_con_actor
        if oes_sin_actor:
            warnings.append(
                f'OEs sin actor vinculado: {", ".join(sorted(oes_sin_actor))}'
            )

        # Verificar que todas las causas directas tengan al menos 1 actor
        causas_sin_actor = causas_directas_reales - problemas_referenciados
        if causas_sin_actor:
            warnings.append(
                f'Causas directas sin actor que las perciba: '
                f'{", ".join(sorted(causas_sin_actor))}'
            )

        # Verificar que los problemas referenciados existan en el arbol
        problemas_fantasma = problemas_referenciados - prob_reales
        if problemas_fantasma:
            warnings.append(
                f'Problemas percibidos no existen en el arbol upstream: '
                f'{", ".join(sorted(problemas_fantasma))}'
            )

        # Verificar que los OEs referenciados existan
        oes_referenciados = set()
        for actor in actores:
            for oe in actor.get('oe_vinculados', []):
                oes_referenciados.add(oe)
        oes_fantasma = oes_referenciados - oes_reales
        if oes_fantasma:
            warnings.append(
                f'OEs vinculados no existen en el arbol upstream: '
                f'{", ".join(sorted(oes_fantasma))}'
            )

        return warnings

    # ── Readiness ──

    def is_ready(self, project_id):
        """Verifica disponibilidad de inputs via busqueda semantica."""
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id):
        _, missing = self._resolve_inputs(project_id)
        return missing

    # ── Contexto para el LLM ──

    def _build_context(self, project_id, user_inputs=None):
        """Construye contexto via RAG 2 etapas (busqueda semantica por bloques).

        En vez de hardcodear 60+ claves canonicas, busca datos por significado
        en la memoria compartida. Cada bloque tematico se busca con un query
        semantico que describe QUE informacion necesita, no DONDE esta.
        """
        context_parts = []

        # Bloque 1: Datos basicos del proyecto
        result = self.store.search_memory_semantic(
            project_id,
            'datos basicos proyecto nombre pais region sector tematico'
        )
        if result:
            context_parts.append(f'DATOS DEL PROYECTO:')
            if result.get('narrative_summary'):
                context_parts.append(result['narrative_summary'][:500])
            for item in result.get('data_items', [])[:8]:
                val = item.get('valor', '')
                if val:
                    context_parts.append(
                        f"  {item.get('descripcion', '')}: {str(val)[:300]}"
                    )

        # Bloque 2: Delimitacion geografica y poblacion
        result = self.store.search_memory_semantic(
            project_id,
            'delimitacion zona intervencion poblacion beneficiarios problema diagnostico'
        )
        if result:
            context_parts.append(f'\nDELIMITACION Y PROBLEMA:')
            if result.get('narrative_summary'):
                context_parts.append(result['narrative_summary'][:500])
            for item in result.get('data_items', [])[:10]:
                val = item.get('valor', '')
                if val:
                    context_parts.append(
                        f"  {item.get('descripcion', '')}: {str(val)[:300]}"
                    )

        # Bloque 3: Arbol de problemas (causas y consecuencias)
        result = self.store.search_memory_semantic(
            project_id,
            'arbol problemas causas directas estructurales consecuencias problema central'
        )
        if result:
            context_parts.append(f'\nARBOL DE PROBLEMAS:')
            if result.get('narrative_summary'):
                context_parts.append(result['narrative_summary'][:800])
            for item in result.get('data_items', [])[:20]:
                val = item.get('valor', '')
                if val:
                    context_parts.append(
                        f"  {item.get('descripcion', '')}: {str(val)[:200]}"
                    )

        # Bloque 4: Arbol de objetivos (OG, OEs, medios, supuestos)
        result = self.store.search_memory_semantic(
            project_id,
            'objetivo general especifico medios directos fines supuestos arbol objetivos'
        )
        if result:
            context_parts.append(f'\nARBOL DE OBJETIVOS:')
            if result.get('narrative_summary'):
                context_parts.append(result['narrative_summary'][:800])
            for item in result.get('data_items', [])[:20]:
                val = item.get('valor', '')
                if val:
                    context_parts.append(
                        f"  {item.get('descripcion', '')}: {str(val)[:200]}"
                    )

        # Bloque 5: ONG ejecutora
        result = self.store.search_memory_semantic(
            project_id,
            'organizacion ONG ejecutora datos institucionales mision experiencia'
        )
        if result:
            context_parts.append(f'\nORGANIZACION EJECUTORA:')
            if result.get('narrative_summary'):
                context_parts.append(result['narrative_summary'][:400])

        # Actores adicionales del usuario (input directo, no RAG)
        if user_inputs and user_inputs.get('actores_adicionales'):
            context_parts.append(
                f'\nACTORES ADICIONALES SUGERIDOS POR EL USUARIO:\n'
                f'{user_inputs["actores_adicionales"]}'
            )

        return '\n\n'.join(context_parts)

    # ── Parseo de respuesta del LLM ──

    def _parse_llm_response(self, content):
        """Parsea la respuesta del LLM extrayendo JSON y narrativa."""
        json_data = {}
        narrativa = ''

        # Extraer bloque JSON
        json_match = re.search(r'```json\s*\n(.*?)\n```', content, re.DOTALL)
        if json_match:
            try:
                json_data = json.loads(json_match.group(1).strip())
            except json.JSONDecodeError as e:
                logger.error('Error parseando JSON del LLM: %s', e)
                # Intento de recuperacion: buscar el JSON mas grande en la respuesta
                json_data = self._fallback_json_parse(content)
        else:
            # Fallback: buscar JSON sin marcadores
            json_data = self._fallback_json_parse(content)

        # Extraer bloque narrativa
        md_match = re.search(r'```markdown\s*\n(.*?)\n```', content, re.DOTALL)
        if md_match:
            narrativa = md_match.group(1).strip()
        else:
            # Fallback: todo lo que no es el bloque JSON
            text_without_json = content
            if json_match:
                text_without_json = (
                    content[:json_match.start()] + content[json_match.end():]
                )
            # Limpiar marcadores residuales
            text_without_json = re.sub(r'```\w*\s*\n?', '', text_without_json)
            narrativa = text_without_json.strip()

        return json_data, narrativa

    def _fallback_json_parse(self, content):
        """Intento de recuperacion para extraer JSON de la respuesta."""
        # Buscar el primer { y el ultimo } balanceado
        content_stripped = content.strip()
        brace_start = content_stripped.find('{')
        if brace_start < 0:
            return {}

        depth = 0
        for i in range(brace_start, len(content_stripped)):
            ch = content_stripped[i]
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(content_stripped[brace_start:i + 1])
                    except json.JSONDecodeError:
                        return {}
        return {}

    # ── Ejecucion ──

    def execute(self, project_id, user_inputs=None):
        """Ejecuta el agente: genera el analisis de actores completo."""
        start_time = time.time()
        errors = []
        warnings = []
        user_inputs = user_inputs or {}

        # Obtener datos upstream para validacion de coherencia
        upstream_data = self.store.get_all_canonical(project_id)

        # Construir contexto via RAG 2 etapas
        context = self._build_context(project_id, user_inputs)

        # Instruccion de tipos obligatorios
        mandatory_types_instruction = (
            '\nOBLIGATORIO: El analisis DEBE incluir al menos un actor de cada tipo:\n'
            '- gobierno_local, gobierno_nacional, sociedad_civil, sector_privado,\n'
            '  academia, organizacion_base, cooperacion_internacional\n'
            'Para sector_privado: identificar empresas, cooperativas o actores\n'
            'economicos presentes en la cadena de valor del problema central.\n\n'
        )

        # Cadena causal via RAG semantico
        prob_chain_parts = []
        prob_result = self.store.search_memory_semantic(
            project_id,
            'problema central causas directas estructurales arbol problemas'
        )
        if prob_result:
            for item in prob_result.get('data_items', [])[:15]:
                val = item.get('valor', '')
                desc = item.get('descripcion', '')
                if val and ('problema' in desc.lower() or 'causa' in desc.lower()
                            or 'consecuencia' in desc.lower()):
                    prob_chain_parts.append(f'  {desc}: {str(val)[:200]}')
        causal_context = ''
        if prob_chain_parts:
            causal_context = (
                'CADENA CAUSAL (cada actor DEBE percibir al menos una causa directa):\n'
                + '\n'.join(prob_chain_parts) + '\n\n'
            )

        # Llamada al LLM
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': (
                'Con base en los siguientes datos del proyecto, realiza el '
                'analisis de actores completo. Produce DOS bloques de salida: '
                '1) JSON canonico entre ```json...``` y 2) narrativa markdown '
                'entre ```markdown...```.\n\n'
                'IMPORTANTE: Los problemas_percibidos DEBEN referenciar las claves '
                'PROB_CD_xx, PROB_CSD_xx del arbol de problemas proporcionado. '
                'Los oe_vinculados DEBEN referenciar las claves OBJ_OE_xx del '
                'arbol de objetivos proporcionado.\n\n'
                + mandatory_types_instruction
                + causal_context
                + f'{context}'
            )},
        ]

        llm_result = self.ai.generate(messages, max_tokens=16000, temperature=0.3)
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

        # Parsear respuesta (JSON + narrativa)
        json_data, narrativa = self._parse_llm_response(llm_result.content)

        if not json_data:
            return {
                'success': False,
                'canonical_data': {},
                'errors': ['No se pudo parsear la respuesta JSON del LLM'],
                'warnings': [],
                'tokens_used': tokens_used,
                'latency_ms': latency_ms,
            }

        # Mapear a claves canonicas
        canonical = {
            K.ACT_LISTA: json_data.get('actores', []),
            K.ACT_MAPA_PI: json_data.get('mapa_poder_interes', {}),
            K.ACT_RELACIONES: json_data.get('relaciones', []),
            K.ACT_VINC_OE: json_data.get('vinculacion_oe', {}),
            K.ACT_RIESGOS: json_data.get('riesgos_conflicto', []),
            K.ACT_SUPUESTOS: json_data.get('supuestos_candidatos_ml', []),
            K.ACT_NARRATIVA: narrativa,
        }

        # Validacion estructural
        validation_errors = self.validate(canonical)
        if validation_errors:
            errors.extend(validation_errors)

        # Validacion de coherencia con upstream
        coherence_warnings = self.validate_upstream_coherence(canonical, upstream_data)
        if coherence_warnings:
            warnings.extend(coherence_warnings)

        # Post-procesamiento portable (funciona sin shared/)
        try:
            from shared.sanitizer import sanitize
            from shared.semantic_validator import validate_coherence

            canonical_clean, s_warns = sanitize(canonical)
            canonical.update(canonical_clean)
            warnings.extend(s_warns)

            anchor = upstream_data.get('PROB_PC', '')
            gravity = {}
            conv_013 = upstream_data.get('CONV_013', '')
            if conv_013:
                gravity['CONV_013'] = str(conv_013)
            score, sem_errs, sem_warns = validate_coherence(
                canonical, anchor, gravity,
                target_keys=['ACT_NARRATIVA'],
                geo_anchor=upstream_data.get('DEL_005', ''),
            )
            warnings.extend(sem_warns)
            if score < 0.3:
                errors.extend(sem_errs)
        except ImportError:
            pass  # Agente portable: funciona sin shared/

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
        """Construye entrada de memoria RAG de 2 niveles con bloques semanticos."""
        from datetime import datetime
        canonical = result.get('canonical_data', {})

        # --- Bloque ACTORES_LISTA ---
        actores_lista_valor = canonical.get(K.ACT_LISTA, [])

        # --- Bloque ACTORES_MAPA ---
        mapa_valor = {}
        for k in [K.ACT_MAPA_PI, K.ACT_RELACIONES, K.ACT_VINC_OE]:
            if canonical.get(k):
                mapa_valor[k] = canonical[k]

        # --- Bloque ACTORES_RIESGOS ---
        riesgos_valor = {}
        for k in [K.ACT_RIESGOS, K.ACT_SUPUESTOS]:
            if canonical.get(k):
                riesgos_valor[k] = canonical[k]

        # --- Bloque ACTORES_NARRATIVA ---
        narrativa_valor = canonical.get(K.ACT_NARRATIVA, '')

        data_section = {
            'ACTORES_LISTA': {
                'tag': 'actores_lista_clasificacion',
                'descripcion': 'Lista completa de 10+ actores del proyecto con 12 dimensiones: tipo institucional, rol, problemas percibidos, poder (1-5), interes (1-5), actitud y estrategia de relacionamiento',
                'narrative_hint': 'Para seccion de analisis de actores del documento. Identificar aliados, opositores y actores clave por cuadrante poder-interes.',
                'valor': actores_lista_valor,
            },
            'ACTORES_MAPA': {
                'tag': 'actores_poder_interes_relaciones',
                'descripcion': 'Mapa poder-interes con actores por cuadrante (gestionar de cerca, mantener satisfecho, informar, monitorear), relaciones inter-actores y vinculacion a OEs',
                'narrative_hint': 'Para la matriz de actores y estrategias de participacion en el documento.',
                'valor': mapa_valor,
            },
            'ACTORES_RIESGOS': {
                'tag': 'actores_riesgos_supuestos',
                'descripcion': 'Riesgos de conflicto entre actores con probabilidad e impacto, y supuestos candidatos para el marco logico derivados del analisis de actores',
                'narrative_hint': 'A12 integra estos riesgos en su analisis. Los supuestos alimentan la columna de supuestos del marco logico.',
                'valor': riesgos_valor,
            },
            'ACTORES_NARRATIVA': {
                'tag': 'actores_narrativa_documento',
                'descripcion': 'Texto narrativo completo del analisis de actores (2000+ palabras) con tablas descriptivas y analisis por cuadrante',
                'narrative_hint': 'A20 copia textualmente para la seccion de actores del documento del proyecto (regla C18: copiar sin parafrasear).',
                'valor': narrativa_valor,
            },
        }

        # --- Narrative ---
        n_actores = len(actores_lista_valor) if isinstance(actores_lista_valor, list) else 0
        mapa_pi = canonical.get(K.ACT_MAPA_PI, {})
        gestionar_cerca = mapa_pi.get('gestionar_de_cerca', []) if isinstance(mapa_pi, dict) else []
        relaciones = canonical.get(K.ACT_RELACIONES, [])
        n_relaciones = len(relaciones) if isinstance(relaciones, list) else 0
        supuestos = canonical.get(K.ACT_SUPUESTOS, [])
        n_supuestos = len(supuestos) if isinstance(supuestos, list) else 0
        narrative_content = (
            f"Analisis de {n_actores} actores. "
            f"Cuadrante gestionar de cerca: {', '.join(str(a) for a in gestionar_cerca)}. "
            f"{n_relaciones} relaciones inter-actores. "
            f"{n_supuestos} supuestos candidatos."
        ) if n_actores else 'Sin datos disponibles.'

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


def _estrategia_esperada(poder, interes):
    """Retorna la estrategia esperada segun cuadrante poder-interes."""
    if poder >= 3 and interes >= 3:
        return 'gestionar_de_cerca'
    elif poder >= 3 and interes < 3:
        return 'mantener_satisfecho'
    elif poder < 3 and interes >= 3:
        return 'mantener_informado'
    else:
        return 'monitorear'
