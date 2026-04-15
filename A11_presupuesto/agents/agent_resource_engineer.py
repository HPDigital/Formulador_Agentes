"""Agente 2: Ingeniero de Recursos.

Deriva personal, materiales, equipos, servicios, transporte por accion.
Estima cantidades con regla de calculo explicita.
Clasifica directo vs indirecto.

USA LLM.
"""
import json
import logging
import re
from pathlib import Path

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
Eres un ingeniero de proyectos senior especializado en planificacion de recursos \
para proyectos de cooperacion internacional.

Tu tarea es DERIVAR los recursos necesarios para cada accion del proyecto.

CATEGORIAS DE RECURSOS:
1. personal_directo: Tecnico de campo, capacitador, facilitador, supervisor
2. personal_transversal: Coordinador, administrador, contador, M&E, logistica
3. material_fungible: Insumos, papeleria, kits, semillas, fertilizantes
4. equipos: Computadoras, herramientas, maquinaria, software
5. servicios: Consultoria, auditoria, diseno, impresion, comunicacion
6. transporte: Vehiculos, combustible, pasajes, fletes
7. alquileres: Oficina, salon, equipos alquilados
8. costos_administrativos: Overhead, servicios basicos, seguros

REGLA CRITICA — regla_calculo:
Cada cantidad DEBE tener una regla de calculo explicita y trazable. Ejemplos:
- "120 familias x 1 kit/familia = 120 kits"
- "2 talleres/trimestre x 6 trimestres x 3 dias/taller = 36 dias de facilitador"
- "1 vehiculo x 12 meses x 22 dias/mes x 40 km/dia = 10,560 km"
- "Coordinador al 30% dedicacion x 18 meses = 5.4 meses-persona"

NUNCA inventes cantidades sin justificacion. Si no hay datos suficientes, \
usa la informacion disponible de la accion (poblacion, frecuencia, duracion).

FORMATO DE RESPUESTA — JSON PURO:
{
  "recursos": [
    {
      "item_id": "REC_01_01_01_01",
      "accion_id": "ACC_01_01_01",
      "categoria": "personal_directo",
      "subcategoria": "Facilitador",
      "nombre_recurso": "Facilitador de talleres de riego",
      "especificacion_tecnica": "Ingeniero agronomo con experiencia en riego tecnificado",
      "unidad_medida": "mes-persona",
      "cantidad": 3.0,
      "regla_calculo": "1 facilitador x 3 meses de talleres = 3 meses-persona",
      "es_directo": true,
      "es_compra": false,
      "periodo_uso": "mes 4 a mes 6",
      "pais": "Bolivia",
      "ciudad": "Cochabamba",
      "moneda_objetivo": "EUR"
    }
  ]
}
"""


class ResourceEngineerAgent:
    """Agente 2: Deriva recursos por accion con regla de calculo."""

    def __init__(self, ai_service, store):
        self.ai = ai_service
        self.store = store

    BATCH_SIZE = 6  # acciones por lote para no desbordar contexto LLM

    def execute(self, project_id: str, acciones: list[dict],
                project_context: dict) -> dict:
        """Ejecuta la derivacion de recursos.

        Si hay mas de BATCH_SIZE acciones, las procesa en lotes
        para evitar timeouts y respuestas truncadas.

        Args:
            project_id: ID del proyecto
            acciones: Lista de acciones (output Etapa 1)
            project_context: Contexto del proyecto

        Returns:
            dict con 'success', 'recursos' (list), 'errors', 'warnings'
        """
        warnings = []
        errors = []
        all_recursos = []
        total_tokens = 0

        # Contexto adicional del proyecto
        duracion = project_context.get('PROY_004') or project_context.get('duracion_meses', 18)
        pais = project_context.get('DEL_001') or project_context.get('pais', '')
        ciudad = project_context.get('DEL_002') or project_context.get('ciudad', '')
        # CONV_008 es presupuesto maximo, no moneda. Moneda financiador = EUR por defecto.
        moneda = 'EUR'

        # Dividir en lotes
        batches = [acciones[i:i + self.BATCH_SIZE]
                   for i in range(0, len(acciones), self.BATCH_SIZE)]
        logger.info('Procesando %d acciones en %d lotes', len(acciones), len(batches))

        for batch_idx, batch in enumerate(batches, 1):
            logger.info('Lote %d/%d: %d acciones', batch_idx, len(batches), len(batch))

            user_content = self._build_prompt(batch, duracion, pais, ciudad, moneda,
                                              project_context)
            messages = [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': user_content},
            ]

            result = self.ai.generate(messages, max_tokens=16000, temperature=0.3)
            total_tokens += result.tokens_in + result.tokens_out

            if not result.success:
                errors.append(f'LLM error lote {batch_idx}: {result.error}')
                continue

            recursos_batch = self._parse_response(result.content)
            if not recursos_batch:
                logger.error('Parse failed lote %d. Raw (first 500): %s',
                             batch_idx, result.content[:500])
                warnings.append(f'Lote {batch_idx}: no se pudieron parsear recursos')
                continue

            all_recursos.extend(recursos_batch)
            logger.info('Lote %d: %d recursos derivados', batch_idx, len(recursos_batch))

        if not all_recursos:
            return {
                'success': False, 'recursos': [],
                'errors': errors or ['No se pudieron derivar recursos en ningun lote'],
                'warnings': warnings,
                'tokens_used': total_tokens,
            }

        recursos = all_recursos

        # Validar que cada recurso tiene regla_calculo
        for r in recursos:
            if not r.get('regla_calculo', '').strip():
                warnings.append(f"Recurso {r.get('item_id','')} sin regla de calculo")

        # Validar que cada accion tiene al menos un recurso
        accion_ids = {a.get('accion_id') or a.get('id', '') for a in acciones}
        recurso_accion_ids = {r.get('accion_id', '') for r in recursos}
        for aid in accion_ids:
            if aid not in recurso_accion_ids:
                warnings.append(f"Accion {aid} no tiene recursos asignados")

        return {
            'success': True,
            'recursos': recursos,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': result.tokens_in + result.tokens_out,
        }

    def _build_prompt(self, acciones, duracion, pais, ciudad, moneda,
                      context) -> str:
        parts = [
            f'PROYECTO: duracion={duracion} meses, pais={pais}, ciudad={ciudad}, '
            f'moneda={moneda}',
            f'\nACCIONES DEL PROYECTO ({len(acciones)} acciones):',
        ]
        for a in acciones:
            parts.append(json.dumps(a, ensure_ascii=False))

        # Contexto adicional
        relevant_keys = ['ORA_RRHH_ESTRUCTURA', 'ORA_RRHH_CONSULTORES',
                         'DEL_006', 'DEL_007', 'DEL_008']
        extra = []
        for k in relevant_keys:
            v = context.get(k)
            if v:
                extra.append(f'- {k}: {v}')
        if extra:
            parts.append('\nCONTEXTO ADICIONAL:')
            parts.extend(extra)

        parts.append('\nDeriva TODOS los recursos necesarios en formato JSON.')
        return '\n'.join(parts)

    def _parse_response(self, content: str) -> list[dict]:
        cleaned = content.strip()
        cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r'\{[\s\S]*\}', cleaned)
            if match:
                try:
                    data = json.loads(match.group())
                except json.JSONDecodeError:
                    return []
            else:
                return []

        if isinstance(data, dict) and 'recursos' in data:
            return data['recursos']
        if isinstance(data, list):
            return data
        return []
