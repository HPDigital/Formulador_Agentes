"""Agente A11: BudgetLogic v2 — Presupuestacion basada en Marco Logico.

Pipeline de 4 etapas con 3 agentes LLM + 1 deterministico,
RAG de 2 capas en el input, HITL en 4 puntos, y Excel auditable.

Wrapper principal que integra con el protocolo multi-agente existente.
"""
import logging
import time
from datetime import datetime
from pathlib import Path

from canonical_keys import K

logger = logging.getLogger(__name__)

SKILL_FILES = ['skill-financial-engine.md', 'skill-action-extractor.md']


def _read_skill_context() -> str:
    skills_dir = Path(__file__).resolve().parent / 'skills'
    fragments = []
    for filename in SKILL_FILES:
        path = skills_dir / filename
        if path.exists():
            fragments.append(path.read_text(encoding='utf-8').strip())
    return "\n\n".join(fragments)


class AgentPresupuesto:
    AGENT_ID = 'A11'
    AGENT_NAME = 'BudgetLogic v2'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True
    SKILL_FILES = SKILL_FILES
    AGENT_DESCRIPTION = (
        "Agente de presupuestacion basado en Marco Logico. "
        "Pipeline de 4 etapas: extraccion de acciones (LLM), "
        "derivacion de recursos (LLM), investigacion de precios (LLM), "
        "y modelado financiero (deterministico). "
        "Produce Excel auditable con 12 hojas."
    )
    AGENT_ROLE_TAGS = [
        "presupuesto", "costos", "cofinanciamiento", "budget",
        "categorias de costo", "desglose financiero", "gastos elegibles",
        "recursos", "precios", "flujo de caja", "gantt", "excel",
    ]
    NARRATIVE_PLACEHOLDER = "{{PROJECT_BUDGET}}"
    MEMORY_FILENAME = "presupuesto"

    def __init__(self, store, ai_service=None):
        self.store = store
        self.ai = ai_service
        self.skill_context = _read_skill_context()

    # ── Metodos de interfaz con el protocolo multi-agente ──

    def save_results(self, project_id, result):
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

    def _resolve_inputs(self, project_id):
        """Resuelve inputs usando busqueda semantica."""
        if not K.REQUIRES_SEMANTIC:
            return {}, []
        return self.store.resolve_semantic(project_id, K.REQUIRES_SEMANTIC)

    def get_questions(self):
        return []

    def validate(self, canonical_data):
        errors = []
        total = canonical_data.get(K.PRES_TOTAL_EUR)
        if total is None or total <= 0:
            errors.append('PRES_TOTAL_EUR: Presupuesto total no calculado o invalido')
        if not canonical_data.get(K.PRES_LINEAS):
            errors.append('PRES_LINEAS: No se generaron lineas presupuestarias')
        if not canonical_data.get(K.PRES_ACCIONES):
            errors.append('PRES_ACCIONES: No hay acciones presupuestadas')
        return errors

    def is_ready(self, project_id):
        _, missing = self._resolve_inputs(project_id)
        return len(missing) == 0

    def get_missing_requirements(self, project_id):
        _, missing = self._resolve_inputs(project_id)
        return missing

    def execute(self, project_id, user_inputs=None, auto_approve=False):
        """Ejecuta el pipeline completo de presupuestacion.

        Para HITL interactivo, use el orchestrator directamente
        via run.py con --generate / --review / --approve.
        """
        start_time = time.time()

        from orchestrator import Orchestrator
        orch = Orchestrator(self.store, self.ai)
        pipeline_result = orch.run_pipeline(
            project_id,
            start_stage=1,
            auto_approve=auto_approve,
        )

        # Convertir resultado del pipeline a formato canonical
        canonical_data = self._pipeline_to_canonical(pipeline_result)

        errors = []
        warnings = pipeline_result.get('warnings', [])
        if not pipeline_result.get('success'):
            errors.extend(pipeline_result.get('errors', []))

        errors.extend(self.validate(canonical_data))

        return {
            'success': len(errors) == 0,
            'canonical_data': canonical_data,
            'errors': errors,
            'warnings': warnings,
            'tokens_used': pipeline_result.get('tokens_used', 0),
            'latency_ms': int((time.time() - start_time) * 1000),
            'keys_produced': list(canonical_data.keys()),
            'keys_count': len(canonical_data),
            'stage_completed': pipeline_result.get('stage_completed', 0),
            'resumen': self._build_resumen(canonical_data, pipeline_result),
        }

    def _pipeline_to_canonical(self, pipeline_result: dict) -> dict:
        """Convierte el resultado del pipeline a claves canonicas."""
        fd = pipeline_result.get('financial_data', {})
        totales = fd.get('totales', {})
        acciones = pipeline_result.get('acciones', [])
        recursos = pipeline_result.get('recursos', [])
        items = pipeline_result.get('items_costeados', [])

        return {
            K.PRES_TOTAL_EUR: totales.get('total_proyecto', 0),
            K.PRES_TOTAL_LOCAL: None,
            K.PRES_MONEDA_LOCAL: totales.get('moneda', 'EUR'),
            K.PRES_TIPO_CAMBIO: None,
            K.PRES_POR_RUBRO: fd.get('resumen', {}).get('por_categoria', {}),
            K.PRES_LINEAS: fd.get('budget_lines', []),
            K.PRES_CONTRATACIONES: fd.get('rrhh', []),
            K.PRES_ADQUISICIONES: fd.get('adquisiciones', []),
            K.PRES_OVERHEAD: totales.get('overhead', 0),
            K.PRES_CONTINGENCIA: 0,
            K.PRES_VIABLE: totales.get('viable', 'NO'),
            K.PRES_EXCESO: totales.get('exceso', 0),
            K.PRES_GANTT: fd.get('gantt', []),
            K.PRES_RRHH: fd.get('rrhh', []),
            K.PRES_FLUJO_CAJA: fd.get('flujo_caja', []),
            K.PRES_ESTADO_RES: fd.get('estado_resultados', {}),
            K.PRES_BALANCE: fd.get('balance', {}),
            K.PRES_ACCIONES: acciones,
            K.PRES_RECURSOS: recursos,
            K.PRES_ITEMS_COSTEADOS: items,
            K.PRES_RESUMEN: fd.get('resumen', {}),
            K.PRES_VALIDACION: pipeline_result.get('validation_issues', []),
        }

    def _build_resumen(self, canonical, pipeline_result):
        fd = pipeline_result.get('financial_data', {})
        totales = fd.get('totales', {})
        return {
            'total_eur': totales.get('total_proyecto', 0),
            'moneda': totales.get('moneda', 'EUR'),
            'viable': totales.get('viable', '?'),
            'exceso': totales.get('exceso', 0),
            'n_acciones': len(pipeline_result.get('acciones', [])),
            'n_recursos': len(pipeline_result.get('recursos', [])),
            'n_items_costeados': len(pipeline_result.get('items_costeados', [])),
            'n_lineas': len(fd.get('budget_lines', [])),
            'n_rrhh': len(fd.get('rrhh', [])),
            'n_adquisiciones': len(fd.get('adquisiciones', [])),
            'n_validation_issues': len(pipeline_result.get('validation_issues', [])),
            'stage_completed': pipeline_result.get('stage_completed', 0),
        }

    def build_memory_entry(self, project_id, result):
        """Construye entrada de memoria RAG de 2 niveles.

        Produce datos ricos y granulares para:
        1. A20 Redactor: secciones narrativas del documento final
        2. Financiadores: items individuales con nombre, descripcion y monto
           para completar formularios de presupuesto
        3. Busqueda semantica: cada item tiene tag, descripcion y narrative_hint
        """
        canonical = result.get('canonical_data', {})
        data_section = {}

        # ── Totales globales del proyecto ──
        total = canonical.get(K.PRES_TOTAL_EUR, 0)
        moneda = canonical.get(K.PRES_MONEDA_LOCAL, 'EUR')
        viable = canonical.get(K.PRES_VIABLE, '?')
        overhead = canonical.get(K.PRES_OVERHEAD, 0)
        rubros = canonical.get(K.PRES_POR_RUBRO, {})

        data_section['BUDGET_TOTAL'] = {
            'tag': 'presupuesto_total',
            'descripcion': 'Presupuesto total del proyecto',
            'narrative_hint': ('Incluir en la seccion de presupuesto del documento. '
                               'Este es el monto total consolidado del proyecto.'),
            'valor': {
                'total_eur': total,
                'moneda': moneda,
                'viable': viable,
                'overhead_eur': overhead,
            },
        }

        # ── Desglose por categoria de costo (para tabla resumen) ──
        if rubros:
            data_section['BUDGET_POR_CATEGORIA'] = {
                'tag': 'presupuesto_resumen',
                'descripcion': 'Presupuesto desglosado por categoria de costo',
                'narrative_hint': ('Usar como tabla resumen de presupuesto en el '
                                   'documento. Cada categoria con su monto. '
                                   'Util para formularios de financiadores.'),
                'valor': rubros,
            }

        # ── Desglose por OE (para formularios de financiadores) ──
        resumen_data = canonical.get(K.PRES_RESUMEN, {})
        por_oe = resumen_data.get('por_oe', {})
        if por_oe:
            data_section['BUDGET_POR_OE'] = {
                'tag': 'presupuesto_por_objetivo',
                'descripcion': 'Presupuesto desglosado por Objetivo Especifico',
                'narrative_hint': ('Usar en la seccion de presupuesto por componente. '
                                   'Cada OE con su monto total. Requerido por la '
                                   'mayoria de formularios de financiadores.'),
                'valor': por_oe,
            }

        # ── Desglose por trimestre (para cronograma financiero) ──
        por_trim = resumen_data.get('por_trimestre', {})
        if por_trim:
            data_section['BUDGET_POR_TRIMESTRE'] = {
                'tag': 'presupuesto_cronograma',
                'descripcion': 'Presupuesto distribuido por trimestre',
                'narrative_hint': ('Usar en la seccion de cronograma financiero. '
                                   'Muestra la distribucion temporal del gasto.'),
                'valor': por_trim,
            }

        # ── LINEAS PRESUPUESTARIAS INDIVIDUALES ──
        # Cada item con nombre, descripcion, monto — listo para formularios
        lineas = canonical.get(K.PRES_LINEAS, [])
        items_costeados = canonical.get(K.PRES_ITEMS_COSTEADOS, [])

        # Construir tabla de items con toda la info necesaria para formularios
        items_para_formulario = []
        for item in (items_costeados or lineas):
            entry = {
                'item_id': item.get('item_id', item.get('id', '')),
                'nombre': item.get('nombre', item.get('descripcion', '')),
                'categoria': item.get('categoria', ''),
                'oe_id': item.get('oe_id', ''),
                're_id': item.get('re_id', ''),
                'accion_id': item.get('accion_id', ''),
                'unidad': item.get('unidad', item.get('unidad_medida', '')),
                'cantidad': item.get('cantidad', 0),
                'precio_unitario': item.get('pu_consolidado', item.get('pu', 0)),
                'monto_total': item.get('total', item.get('costo_total_eur', 0)),
                'moneda': item.get('moneda', moneda),
                'regla_calculo': item.get('regla_calculo', ''),
                'es_directo': item.get('es_directo', True),
            }
            # Agregar fuente de precio si existe
            fuentes = item.get('fuentes_precio', [])
            if fuentes:
                entry['fuente_precio'] = fuentes[0].get('fuente', '')
                entry['confiabilidad_precio'] = item.get('confiabilidad_precio', 0)
            items_para_formulario.append(entry)

        if items_para_formulario:
            data_section['BUDGET_ITEMS_DETALLADOS'] = {
                'tag': 'presupuesto_lineas',
                'descripcion': ('Lineas presupuestarias detalladas: cada item con '
                                'nombre, descripcion, unidad, cantidad, precio '
                                'unitario y monto total'),
                'narrative_hint': ('Tabla principal del presupuesto detallado. '
                                   'Cada linea es un item presupuestario individual '
                                   'con su nombre descriptivo y monto. Usar para '
                                   'llenar formularios de financiadores y para la '
                                   'seccion de presupuesto detallado del documento.'),
                'valor': items_para_formulario,
            }

        # ── RRHH detallado (para seccion de recursos humanos) ──
        rrhh = canonical.get(K.PRES_RRHH, [])
        if rrhh:
            rrhh_para_memoria = []
            for r in rrhh:
                rrhh_para_memoria.append({
                    'perfil': r.get('perfil', ''),
                    'categoria': r.get('categoria', ''),
                    'tipo_contrato': r.get('tipo_contrato', ''),
                    'dedicacion_pct': r.get('dedicacion_pct', 100),
                    'meses': r.get('meses', 0),
                    'costo_mensual': r.get('costo_mensual', 0),
                    'costo_total': r.get('costo_total', 0),
                    'moneda': moneda,
                })
            data_section['BUDGET_RRHH'] = {
                'tag': 'presupuesto_rrhh',
                'descripcion': ('Recursos humanos del proyecto: perfiles, '
                                'dedicacion, duracion y costos'),
                'narrative_hint': ('Usar en la seccion de recursos humanos. '
                                   'Incluye cada perfil con su costo mensual '
                                   'y total. Necesario para formularios de '
                                   'financiadores que piden desglose de RRHH.'),
                'valor': rrhh_para_memoria,
            }

            # Total RRHH como dato separado para facil extraccion
            total_rrhh = sum(r.get('costo_total', 0) for r in rrhh)
            data_section['BUDGET_TOTAL_RRHH'] = {
                'tag': 'presupuesto_total_rrhh',
                'descripcion': 'Costo total de recursos humanos del proyecto',
                'narrative_hint': 'Monto total de RRHH. Insertar en resumen de costos.',
                'valor': f'{total_rrhh:,.2f} {moneda}',
            }

        # ── Adquisiciones (para seccion de equipos/compras) ──
        adquis = canonical.get(K.PRES_ADQUISICIONES, [])
        if adquis:
            adquis_para_memoria = []
            for a in adquis:
                adquis_para_memoria.append({
                    'nombre': a.get('nombre', a.get('descripcion', '')),
                    'cantidad': a.get('cantidad', 0),
                    'unidad': a.get('unidad', ''),
                    'costo_total': a.get('costo_total', a.get('costo_total_eur', 0)),
                    'metodo_compra': a.get('metodo_sugerido', ''),
                    'mes_estimado': a.get('mes_estimado', ''),
                    'moneda': moneda,
                })
            data_section['BUDGET_ADQUISICIONES'] = {
                'tag': 'presupuesto_adquisiciones',
                'descripcion': ('Plan de adquisiciones: equipos y materiales con '
                                'metodo de compra sugerido'),
                'narrative_hint': ('Usar en la seccion de plan de adquisiciones. '
                                   'Incluye metodo de compra segun umbral del '
                                   'financiador.'),
                'valor': adquis_para_memoria,
            }

        # ── Gantt resumen (para cronograma) ──
        gantt = canonical.get(K.PRES_GANTT, [])
        if gantt:
            gantt_para_memoria = []
            for t in gantt:
                gantt_para_memoria.append({
                    'actividad': t.get('nombre', t.get('actividad', '')),
                    'mes_inicio': t.get('inicio', t.get('mes_inicio', 1)),
                    'mes_fin': t.get('fin', t.get('mes_fin', 1)),
                    'duracion_meses': t.get('duracion', t.get('duracion_meses', 1)),
                    'dependencia': t.get('dependencia', ''),
                })
            data_section['BUDGET_CRONOGRAMA'] = {
                'tag': 'presupuesto_cronograma',
                'descripcion': ('Cronograma Gantt: actividades con mes de inicio, '
                                'fin y dependencias'),
                'narrative_hint': ('Usar en la seccion de cronograma del documento. '
                                   'Incluye dependencias entre actividades.'),
                'valor': gantt_para_memoria,
            }

        # ── Flujo de caja (para seccion financiera) ──
        flujo = canonical.get(K.PRES_FLUJO_CAJA, [])
        if flujo:
            data_section['BUDGET_FLUJO_CAJA'] = {
                'tag': 'presupuesto_flujo',
                'descripcion': ('Flujo de caja mensual: ingresos por desembolso '
                                'del financiador, egresos y saldo acumulado'),
                'narrative_hint': ('Usar en la seccion de flujo de caja o plan '
                                   'financiero. Muestra cuando se reciben fondos '
                                   'vs cuando se gastan. Identificar meses con '
                                   'tension de caja.'),
                'valor': flujo,
            }

        # ── Cofinanciamiento (dato clave para financiadores) ──
        estado = canonical.get(K.PRES_ESTADO_RES, {})
        ingresos = estado.get('ingresos', {})
        if ingresos:
            data_section['BUDGET_COFINANCIAMIENTO'] = {
                'tag': 'presupuesto_cofinanciamiento',
                'descripcion': ('Estructura de financiamiento: aporte del financiador '
                                'principal y cofinanciacion local'),
                'narrative_hint': ('Dato obligatorio en formularios de financiadores. '
                                   'Muestra cuanto aporta cada fuente. Incluir en '
                                   'la seccion de financiamiento del documento.'),
                'valor': {
                    'financiador_principal': ingresos.get('financiador_principal', 0),
                    'cofinanciacion_local': ingresos.get('cofinanciacion_local', 0),
                    'total': ingresos.get('total_ingresos', total),
                    'moneda': moneda,
                },
            }

        # ── Acciones por OE/RE (para seccion de actividades) ──
        acciones = canonical.get(K.PRES_ACCIONES, [])
        if acciones:
            acciones_para_memoria = []
            for a in acciones:
                acciones_para_memoria.append({
                    'oe_id': a.get('oe_id', ''),
                    're_id': a.get('re_id', ''),
                    'nombre': (a.get('nombre_accion', '')
                               or a.get('nombre', '')
                               or a.get('accion_id', '')),
                    'entregable': a.get('entregable', ''),
                    'duracion_meses': a.get('duracion_meses', 0),
                    'poblacion_objetivo': a.get('poblacion_objetivo', ''),
                })
            data_section['BUDGET_ACCIONES'] = {
                'tag': 'presupuesto_acciones',
                'descripcion': ('Acciones presupuestadas por OE y RE con '
                                'entregables y poblacion objetivo'),
                'narrative_hint': ('Usar en la seccion de actividades del documento. '
                                   'Cada accion vinculada a su OE/RE.'),
                'valor': acciones_para_memoria,
            }

        # ── Resumen narrativo para for_narrative_agent ──
        narrative_parts = []
        narrative_parts.append(
            f'El presupuesto total del proyecto es de {total:,.2f} {moneda}.'
        )

        if rubros:
            cats = [f'{k}: {v:,.2f} {moneda}' for k, v in rubros.items()
                    if isinstance(v, (int, float)) and v > 0]
            if cats:
                narrative_parts.append(
                    'Distribucion por categoria: ' + '; '.join(cats) + '.'
                )

        if overhead:
            narrative_parts.append(f'Costos indirectos (overhead): {overhead:,.2f} {moneda}.')

        if ingresos:
            fin = ingresos.get('financiador_principal', 0)
            loc = ingresos.get('cofinanciacion_local', 0)
            if fin or loc:
                narrative_parts.append(
                    f'Financiamiento: financiador principal {fin:,.2f} {moneda}, '
                    f'cofinanciacion local {loc:,.2f} {moneda}.'
                )

        if rrhh:
            n_rrhh = len(rrhh)
            total_rrhh = sum(r.get('costo_total', 0) for r in rrhh)
            narrative_parts.append(
                f'Recursos humanos: {n_rrhh} perfiles, '
                f'costo total {total_rrhh:,.2f} {moneda}.'
            )

        if items_para_formulario:
            narrative_parts.append(
                f'El presupuesto contiene {len(items_para_formulario)} lineas '
                f'detalladas con nombre, cantidad, precio unitario y monto.'
            )

        if gantt:
            narrative_parts.append(
                f'Cronograma: {len(gantt)} actividades programadas.'
            )

        narrative_parts.append(
            f'Viabilidad presupuestaria: {viable}.'
        )

        return {
            'agent_name': self.AGENT_NAME,
            'agent_description': self.AGENT_DESCRIPTION,
            'agent_role_tags': self.AGENT_ROLE_TAGS,
            'data': data_section,
            'for_narrative_agent': {
                'placeholder': self.NARRATIVE_PLACEHOLDER,
                'content': ' '.join(narrative_parts),
            },
            'trazabilidad': {
                'timestamp': datetime.now().isoformat(),
                'status': 'completed' if result.get('success') else 'partial',
                'confianza': 'alta' if result.get('success') else 'media',
                'limitaciones': '; '.join(result.get('warnings', [])) or 'Ninguna',
                'fuentes': [{
                    'descripcion': 'Pipeline BudgetLogic v2 de 4 etapas'
                }],
            },
        }
