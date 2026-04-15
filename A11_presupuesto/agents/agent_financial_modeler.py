"""Agente 4: Modelador Financiero.

100% DETERMINISTICO, sin LLM.
Consolida presupuesto, genera flujo de caja con modelo de desembolsos,
estado de resultados, balance, Gantt con dependencias.
"""
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class FinancialModelerAgent:
    """Agente 4: Modelador financiero deterministico."""

    def __init__(self):
        pass

    def execute(self, acciones: list[dict], items_costeados: list[dict],
                project_context: dict) -> dict:
        """Ejecuta el modelado financiero completo.

        Args:
            acciones: Lista de acciones (Etapa 1)
            items_costeados: Lista de items costeados (Etapa 3)
            project_context: Contexto del proyecto

        Returns:
            dict con todas las tablas financieras
        """
        duracion = self._to_int(project_context.get('PROY_004'), 18)
        presupuesto_max = self._to_float(project_context.get('PROY_003'), 0)
        pct_financiador = self._to_float(project_context.get('CONV_009'), 100) / 100.0
        pct_local = self._to_float(project_context.get('CONV_010'), 0) / 100.0
        overhead_pct = self._to_float(project_context.get('overhead_pct'), 7) / 100.0
        # CONV_008 es presupuesto maximo, no moneda. Moneda financiador = EUR.
        moneda = 'EUR'

        # Index acciones por id
        accion_map = {}
        for a in acciones:
            aid = a.get('accion_id') or a.get('id', '')
            accion_map[aid] = a

        # A. Presupuesto detallado (lineas)
        budget_lines = self._build_budget_lines(items_costeados, accion_map)

        # Totales
        total_directo = sum(l['total'] for l in budget_lines if l.get('es_directo', True))
        total_indirecto = sum(l['total'] for l in budget_lines if not l.get('es_directo', True))
        overhead = round(total_directo * overhead_pct, 2)
        total_proyecto = round(total_directo + total_indirecto + overhead, 2)

        # B. Presupuesto resumido
        resumen = self._build_resumen(budget_lines, overhead, duracion)

        # C. RRHH
        rrhh = self._build_rrhh(budget_lines)

        # D. Adquisiciones
        adquisiciones = self._build_adquisiciones(budget_lines)

        # E. Gantt
        gantt = self._build_gantt(acciones, budget_lines, duracion)

        # F. Flujo de caja
        flujo_caja = self._build_cashflow(budget_lines, overhead, duracion,
                                          pct_financiador, total_proyecto)

        # G. Estado de resultados
        estado_resultados = self._build_income_statement(
            total_proyecto, budget_lines, overhead, pct_financiador, pct_local
        )

        # H. Balance proyectado
        balance = self._build_balance(total_proyecto, budget_lines, overhead)

        # Viabilidad
        viable = 'SI'
        exceso = 0.0
        if presupuesto_max > 0 and total_proyecto > presupuesto_max:
            viable = 'NO'
            exceso = round(total_proyecto - presupuesto_max, 2)

        return {
            'success': True,
            'budget_lines': budget_lines,
            'resumen': resumen,
            'rrhh': rrhh,
            'adquisiciones': adquisiciones,
            'gantt': gantt,
            'flujo_caja': flujo_caja,
            'estado_resultados': estado_resultados,
            'balance': balance,
            'totales': {
                'total_directo': total_directo,
                'total_indirecto': total_indirecto,
                'overhead': overhead,
                'overhead_pct': overhead_pct,
                'total_proyecto': total_proyecto,
                'moneda': moneda,
                'viable': viable,
                'exceso': exceso,
                'presupuesto_max': presupuesto_max,
            },
        }

    def _build_budget_lines(self, items: list, accion_map: dict) -> list[dict]:
        lines = []
        for item in items:
            aid = item.get('accion_id', '')
            accion = accion_map.get(aid, {})
            lines.append({
                'id': item.get('item_id', ''),
                'oe_id': item.get('oe_id', '') or accion.get('oe_id', ''),
                're_id': item.get('re_id', '') or accion.get('re_id', ''),
                'accion_id': aid,
                'item_id': item.get('item_id', ''),
                'nombre': item.get('nombre', ''),
                'categoria': item.get('categoria', ''),
                'subcategoria': item.get('subcategoria', ''),
                'unidad': item.get('unidad', ''),
                'cantidad': item.get('cantidad', 0),
                'pu': item.get('pu_consolidado', 0),
                'total': item.get('total', 0),
                'mes_inicio': accion.get('mes_inicio', 1),
                'mes_fin': accion.get('mes_fin', 1),
                'responsable': '',
                'fuente_precio': self._first_source(item),
                'es_directo': item.get('es_directo', True),
            })
        return lines

    def _first_source(self, item):
        fuentes = item.get('fuentes_precio', [])
        if fuentes:
            return fuentes[0].get('fuente', 'estimacion')
        return 'estimacion'

    def _build_resumen(self, lines: list, overhead: float,
                       duracion: int) -> dict:
        # Por OE
        por_oe = defaultdict(float)
        por_categoria = defaultdict(float)
        por_trimestre = defaultdict(float)

        for l in lines:
            por_oe[l.get('oe_id', 'sin_oe')] += l['total']
            por_categoria[l.get('categoria', 'otros')] += l['total']

            # Distribuir por trimestre
            inicio = max(1, l.get('mes_inicio', 1))
            fin = min(duracion, l.get('mes_fin', inicio))
            meses = list(range(inicio, fin + 1)) or [inicio]
            prorrata = l['total'] / len(meses)
            for m in meses:
                trimestre = f'T{((m - 1) // 3) + 1}'
                por_trimestre[trimestre] += prorrata

        por_categoria['overhead'] = overhead

        return {
            'por_oe': {k: round(v, 2) for k, v in sorted(por_oe.items())},
            'por_categoria': {k: round(v, 2) for k, v in sorted(por_categoria.items())},
            'por_trimestre': {k: round(v, 2) for k, v in sorted(por_trimestre.items())},
        }

    def _build_rrhh(self, lines: list) -> list[dict]:
        rrhh = []
        for l in lines:
            cat = (l.get('categoria', '') or '').lower()
            if 'personal' not in cat:
                continue
            meses = max(1, l.get('mes_fin', 1) - l.get('mes_inicio', 1) + 1)
            costo_mensual = round(l['total'] / meses, 2) if meses > 0 else l['total']
            rrhh.append({
                'perfil': l['nombre'][:80],
                'categoria': l['categoria'],
                'oe_id': l.get('oe_id', ''),
                'dedicacion_pct': 100,
                'meses': meses,
                'costo_mensual': costo_mensual,
                'costo_total': l['total'],
                'tipo_contrato': 'servicio' if 'consult' in l['nombre'].lower() else 'laboral',
            })
        return rrhh

    def _build_adquisiciones(self, lines: list) -> list[dict]:
        adquis = []
        for l in lines:
            cat = (l.get('categoria', '') or '').lower()
            if cat not in ('equipos', 'material_fungible'):
                continue
            monto = l['total']
            if monto >= 100000:
                metodo = 'licitacion internacional'
            elif monto >= 20000:
                metodo = 'licitacion competitiva'
            else:
                metodo = 'compra directa'
            adquis.append({
                'nombre': l['nombre'],
                'categoria': l['categoria'],
                'cantidad': l['cantidad'],
                'unidad': l['unidad'],
                'costo_total': l['total'],
                'metodo_sugerido': metodo,
                'mes_estimado': l.get('mes_inicio', 1),
            })
        return adquis

    def _build_gantt(self, acciones: list, lines: list,
                     duracion: int) -> list[dict]:
        tasks = []
        for a in acciones:
            aid = a.get('accion_id') or a.get('id', '')
            inicio = max(1, a.get('mes_inicio', 1))
            fin = min(duracion, a.get('mes_fin', inicio))
            dur = max(1, fin - inicio + 1)
            tasks.append({
                'id': aid,
                'accion_id': aid,
                'nombre': a.get('nombre_accion', '') or a.get('nombre', aid),
                'inicio': inicio,
                'fin': fin,
                'duracion': dur,
                'dependencia': a.get('dependencia'),
                'hito': False,
                'responsable': '',
                'meses_activos': list(range(inicio, fin + 1)),
            })
        return tasks

    def _build_cashflow(self, lines: list, overhead: float,
                        duracion: int, pct_financiador: float,
                        total_proyecto: float) -> list[dict]:
        if duracion <= 0:
            return []

        # Egresos mensuales
        mensual_egreso = [0.0] * duracion
        for l in lines:
            inicio = max(1, l.get('mes_inicio', 1))
            fin = min(duracion, l.get('mes_fin', inicio))
            meses = list(range(inicio, fin + 1)) or [inicio]
            prorrata = l['total'] / len(meses)
            for m in meses:
                if 1 <= m <= duracion:
                    mensual_egreso[m - 1] += prorrata
        # Overhead al mes 1
        mensual_egreso[0] += overhead

        # Ingresos: modelo de desembolsos del financiador
        # Anticipo 30%, luego trimestral proporcional, cierre 10%
        ingresos_financiador = total_proyecto * pct_financiador
        mensual_ingreso = [0.0] * duracion

        anticipo = ingresos_financiador * 0.30
        cierre = ingresos_financiador * 0.10
        intermedio = ingresos_financiador - anticipo - cierre

        mensual_ingreso[0] = anticipo

        # Desembolsos trimestrales intermedios
        n_trimestres = max(1, (duracion - 1) // 3)
        desembolso_trimestral = intermedio / n_trimestres if n_trimestres > 0 else 0
        for t in range(n_trimestres):
            mes_desembolso = min(duracion - 1, 3 + t * 3)
            mensual_ingreso[mes_desembolso] += desembolso_trimestral

        # Cierre ultimo mes
        mensual_ingreso[duracion - 1] += cierre

        # Flujo
        flujo = []
        saldo_acum = 0.0
        for mes in range(duracion):
            ing = round(mensual_ingreso[mes], 2)
            eg = round(mensual_egreso[mes], 2)
            saldo = round(ing - eg, 2)
            saldo_acum = round(saldo_acum + saldo, 2)
            flujo.append({
                'mes': mes + 1,
                'ingresos': ing,
                'egresos': eg,
                'saldo': saldo,
                'saldo_acumulado': saldo_acum,
            })
        return flujo

    def _build_income_statement(self, total: float, lines: list,
                                overhead: float, pct_fin: float,
                                pct_local: float) -> dict:
        directos = sum(l['total'] for l in lines if l.get('es_directo', True))
        indirectos = sum(l['total'] for l in lines if not l.get('es_directo', True))

        return {
            'ingresos': {
                'financiador_principal': round(total * pct_fin, 2),
                'cofinanciacion_local': round(total * pct_local, 2),
                'total_ingresos': round(total, 2),
            },
            'gastos': {
                'costos_directos': round(directos, 2),
                'costos_indirectos': round(indirectos, 2),
                'overhead': round(overhead, 2),
                'total_gastos': round(directos + indirectos + overhead, 2),
            },
            'resultado_neto': round(total - (directos + indirectos + overhead), 2),
        }

    def _build_balance(self, total: float, lines: list,
                       overhead: float) -> dict:
        equipos = sum(l['total'] for l in lines
                      if (l.get('categoria', '') or '').lower() in ('equipos',))
        return {
            'activos': {
                'efectivo_operativo': round(total * 0.10, 2),
                'anticipos_por_ejecutar': round(total * 0.25, 2),
                'activos_fijos': round(equipos, 2),
                'otros_activos': round(max(total * 0.65 - equipos, 0), 2),
                'total_activos': round(total, 2),
            },
            'pasivos_patrimonio': {
                'obligaciones_operativas': round(total * 0.20, 2),
                'fondos_afectados': round(total * 0.80, 2),
                'total_pasivos_patrimonio': round(total, 2),
            },
        }

    def _to_float(self, value, default=0.0):
        if value is None:
            return default
        try:
            v = float(str(value).replace(',', ''))
            return v if v > 0 else default
        except (ValueError, TypeError):
            return default

    def _to_int(self, value, default=0):
        return int(round(self._to_float(value, float(default))))
