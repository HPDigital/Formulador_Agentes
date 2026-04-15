"""Agente 3: Investigador de Precios.

Busca precios unitarios por jerarquia de fuentes.
Normaliza moneda, fecha, ubicacion.
Marca confiabilidad y consolida precio recomendado.

USA LLM + potencial web search.
"""
import json
import logging
import re
from pathlib import Path

from services.pricing_utils import consolidate_prices, normalize_to_eur

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
Eres un especialista en estimacion de costos para proyectos de cooperacion \
internacional. Tu tarea es INVESTIGAR y PROPONER precios unitarios para \
cada recurso del proyecto.

JERARQUIA DE FUENTES:
- Nivel A (oficial): Portales gubernamentales, INE, compras publicas, escalas \
  salariales oficiales. Confiabilidad: 0.85-0.95
- Nivel B (formal): Proveedores formales, marketplaces, camaras empresariales. \
  Confiabilidad: 0.70-0.85
- Nivel C (referencial): Referencias secundarias, experiencia de proyectos similares. \
  Confiabilidad: 0.40-0.70

PARA CADA RECURSO, proporciona:
1. Al menos 1 estimacion de precio (idealmente 2-3)
2. La fuente y su tipo (A/B/C)
3. El pais y moneda de referencia
4. Un score de confiabilidad (0.0-1.0)

REGLAS:
- Si no encuentras datos especificos, usa referencias de paises/contextos similares
- Siempre indica la moneda original y convierte a la moneda objetivo
- Para personal: usa escalas salariales del pais cuando sea posible
- Para equipos: busca en marketplaces del pais o region
- Para servicios: usa tarifas profesionales del sector
- Nunca copies el mismo precio para items diferentes sin justificacion

FORMATO DE RESPUESTA — JSON PURO:
{
  "precios": [
    {
      "item_id": "REC_01_01_01_01",
      "estimaciones": [
        {
          "fuente": "Escala salarial SICOES Bolivia 2025",
          "url": "",
          "tipo_fuente": "A",
          "precio": 1200.00,
          "moneda": "USD",
          "fecha_consulta": "2025-01-15",
          "pais": "Bolivia",
          "ciudad_region": "Cochabamba",
          "confiabilidad": 0.85,
          "observaciones": "Salario mensual ingeniero agronomo junior",
          "factor_ajuste": 1.0
        }
      ],
      "pu_recomendado": 1104.00,
      "moneda_final": "EUR",
      "metodo_consolidacion": "fuente_unica",
      "confiabilidad_consolidada": 0.85
    }
  ]
}
"""


class PriceResearcherAgent:
    """Agente 3: Investiga precios unitarios con jerarquia de fuentes."""

    def __init__(self, ai_service, store):
        self.ai = ai_service
        self.store = store

    BATCH_SIZE = 8  # recursos por lote

    def execute(self, project_id: str, recursos: list[dict],
                project_context: dict) -> dict:
        """Ejecuta la investigacion de precios.

        Si hay mas de BATCH_SIZE recursos, los procesa en lotes.

        Args:
            project_id: ID del proyecto
            recursos: Lista de recursos (output Etapa 2)
            project_context: Contexto del proyecto

        Returns:
            dict con 'success', 'items_costeados' (list), 'errors', 'warnings'
        """
        warnings = []
        errors = []
        all_precios = []
        total_tokens = 0

        pais = project_context.get('DEL_001') or project_context.get('pais', '')
        # CONV_008 es presupuesto maximo, no moneda. Moneda financiador = EUR.
        moneda_obj = 'EUR'
        tipo_cambio = project_context.get('PROY_010')

        # Dividir en lotes
        batches = [recursos[i:i + self.BATCH_SIZE]
                   for i in range(0, len(recursos), self.BATCH_SIZE)]
        logger.info('Costeando %d recursos en %d lotes', len(recursos), len(batches))

        for batch_idx, batch in enumerate(batches, 1):
            logger.info('Lote precios %d/%d: %d recursos', batch_idx, len(batches), len(batch))

            user_content = self._build_prompt(batch, pais, moneda_obj, project_context)
            messages = [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': user_content},
            ]

            result = self.ai.generate(messages, max_tokens=16000, temperature=0.3)
            total_tokens += result.tokens_in + result.tokens_out

            if not result.success:
                errors.append(f'LLM error lote {batch_idx}: {result.error}')
                continue

            precios_batch = self._parse_response(result.content)
            if not precios_batch:
                logger.error('Parse failed lote %d. Raw (first 500): %s',
                             batch_idx, result.content[:500])
                warnings.append(f'Lote precios {batch_idx}: no se pudieron parsear')
                continue

            all_precios.extend(precios_batch)
            logger.info('Lote precios %d: %d precios obtenidos', batch_idx, len(precios_batch))

        precios_raw = all_precios
        if not precios_raw:
            return {
                'success': False, 'items_costeados': [],
                'errors': errors or ['No se pudieron obtener precios en ningun lote'],
                'warnings': warnings,
                'tokens_used': total_tokens,
            }

        # Consolidar y construir items costeados
        items_costeados = self._build_cost_items(
            recursos, precios_raw, moneda_obj,
            float(tipo_cambio) if tipo_cambio else None
        )

        # Items sin precio
        costed_ids = {i['item_id'] for i in items_costeados}
        for r in recursos:
            rid = r.get('item_id', '')
            if rid and rid not in costed_ids:
                warnings.append(f"Recurso {rid} sin precio estimado")

        return {
            'success': True,
            'items_costeados': items_costeados,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': total_tokens,
        }

    def _build_prompt(self, recursos, pais, moneda, context) -> str:
        parts = [
            f'PROYECTO: pais={pais}, moneda_objetivo={moneda}',
            f'\nRECURSOS A COSTEAR ({len(recursos)} items):',
        ]
        for r in recursos:
            parts.append(json.dumps(r, ensure_ascii=False))

        parts.append(f'\nEstima precios unitarios para TODOS los recursos en formato JSON.')
        parts.append(f'Moneda objetivo: {moneda}. Pais de referencia: {pais}.')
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

        if isinstance(data, dict) and 'precios' in data:
            return data['precios']
        if isinstance(data, list):
            return data
        return []

    def _build_cost_items(self, recursos, precios_raw, moneda_obj,
                          tipo_cambio) -> list[dict]:
        """Construye items costeados fusionando recursos + precios."""
        # Index precios por item_id
        precio_map = {}
        for p in precios_raw:
            iid = p.get('item_id', '')
            if iid:
                precio_map[iid] = p

        items = []
        for r in recursos:
            rid = r.get('item_id', '')
            precio_info = precio_map.get(rid, {})

            # Obtener PU
            pu = precio_info.get('pu_recomendado', 0)
            estimaciones = precio_info.get('estimaciones', [])
            confiabilidad = precio_info.get('confiabilidad_consolidada', 0.5)

            if not pu and estimaciones:
                # Consolidar desde estimaciones
                consolidated = consolidate_prices([
                    {'precio': e.get('precio', 0),
                     'confiabilidad': e.get('confiabilidad', 0.5)}
                    for e in estimaciones
                ])
                pu = consolidated['pu']
                confiabilidad = consolidated['confiabilidad']

            if pu <= 0:
                continue  # Sin precio, skip

            # Normalizar a moneda objetivo
            moneda_precio = precio_info.get('moneda_final', moneda_obj)
            if moneda_precio != moneda_obj:
                custom_rate = float(tipo_cambio) if tipo_cambio else None
                pu = normalize_to_eur(pu, moneda_precio, custom_rate)

            cantidad = r.get('cantidad', 1)
            total = round(cantidad * pu, 2)

            # Fuentes de precio como lista de dicts
            fuentes = []
            for e in estimaciones:
                fuentes.append({
                    'fuente': e.get('fuente', ''),
                    'url': e.get('url', ''),
                    'tipo_fuente': e.get('tipo_fuente', 'C'),
                    'precio': e.get('precio', 0),
                    'moneda': e.get('moneda', moneda_obj),
                    'fecha_consulta': e.get('fecha_consulta', ''),
                    'pais': e.get('pais', ''),
                    'ciudad_region': e.get('ciudad_region', ''),
                    'confiabilidad': e.get('confiabilidad', 0.5),
                    'observaciones': e.get('observaciones', ''),
                    'factor_ajuste': e.get('factor_ajuste', 1.0),
                })

            items.append({
                'item_id': rid,
                'accion_id': r.get('accion_id', ''),
                're_id': r.get('re_id', ''),
                'oe_id': r.get('oe_id', ''),
                'nombre': r.get('nombre_recurso', ''),
                'categoria': r.get('categoria', ''),
                'subcategoria': r.get('subcategoria', ''),
                'unidad': r.get('unidad_medida', ''),
                'cantidad': cantidad,
                'regla_calculo': r.get('regla_calculo', ''),
                'pu_consolidado': round(pu, 2),
                'total': total,
                'fuentes_precio': fuentes,
                'confiabilidad_precio': round(confiabilidad, 2),
                'moneda': moneda_obj,
                'ajustes_aplicados': '',
                'es_directo': r.get('es_directo', True),
                'es_compra': r.get('es_compra', False),
                'periodo_uso': r.get('periodo_uso', ''),
            })

        return items
