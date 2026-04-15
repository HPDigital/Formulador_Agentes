"""Motor de validacion para la cadena de consistencia presupuestaria.

Implementa las reglas de negocio RN-01 a RN-10 del PRD.
Valida: semantica, numerica, estructural y plausibilidad.
"""
import logging
from collections import Counter

logger = logging.getLogger(__name__)


def validate_chain_consistency(acciones: list, recursos: list,
                               items_costeados: list) -> list[dict]:
    """Valida la cadena OE > RE > Accion > Recurso > Costo."""
    issues = []
    idx = 0

    accion_ids = {a.get('accion_id') or a.get('id', '') for a in acciones}
    recurso_accion_ids = {r.get('accion_id', '') for r in recursos}
    item_ids_in_cost = {i.get('item_id', '') for i in items_costeados}
    recurso_ids = {r.get('item_id', '') for r in recursos}

    # RN-01: Ningun costo sin accion
    for item in items_costeados:
        if item.get('accion_id', '') not in accion_ids:
            idx += 1
            issues.append(_issue(idx, 'error', 'alta', 'BudgetItem',
                                 'accion_id',
                                 f"Item {item.get('item_id','')} sin accion asociada (RN-01)",
                                 'Vincular a una accion existente'))

    # RN-02: Ninguna accion sin RE
    for a in acciones:
        if not a.get('re_id', ''):
            idx += 1
            issues.append(_issue(idx, 'error', 'alta', 'Action',
                                 're_id',
                                 f"Accion {a.get('accion_id','')} sin RE asociado (RN-02)",
                                 'Asignar un Resultado Esperado'))

    # RN-03: Ningun RE sin OE
    re_ids = set()
    for a in acciones:
        re_id = a.get('re_id', '')
        oe_id = a.get('oe_id', '')
        if re_id and not oe_id:
            idx += 1
            issues.append(_issue(idx, 'error', 'alta', 'Result',
                                 'oe_id',
                                 f"RE {re_id} sin OE asociado (RN-03)",
                                 'Asignar un Objetivo Especifico'))
        if re_id:
            re_ids.add(re_id)

    # RN-04: Todo precio con fuente y fecha
    for item in items_costeados:
        fuentes = item.get('fuentes_precio', [])
        if not fuentes:
            idx += 1
            issues.append(_issue(idx, 'warning', 'media', 'PriceRecord',
                                 'fuente',
                                 f"Item {item.get('item_id','')} sin fuentes de precio (RN-04)",
                                 'Agregar al menos una fuente de precio'))

    # RN-05: Toda cantidad con regla de calculo
    for r in recursos:
        if not r.get('regla_calculo', '').strip():
            idx += 1
            issues.append(_issue(idx, 'error', 'alta', 'Resource',
                                 'regla_calculo',
                                 f"Recurso {r.get('item_id','')} sin regla de calculo (RN-05)",
                                 'Agregar formula que justifique la cantidad'))

    # Acciones sin recursos
    for aid in accion_ids:
        if aid not in recurso_accion_ids:
            idx += 1
            issues.append(_issue(idx, 'warning', 'media', 'Action',
                                 'recursos',
                                 f"Accion {aid} no tiene recursos asignados",
                                 'Derivar recursos para esta accion'))

    # Recursos sin precio
    for rid in recurso_ids:
        if rid not in item_ids_in_cost:
            idx += 1
            issues.append(_issue(idx, 'warning', 'media', 'Resource',
                                 'precio',
                                 f"Recurso {rid} no tiene precio asignado",
                                 'Buscar precio unitario'))

    return issues


def validate_numeric_ranges(items_costeados: list,
                            duracion_proyecto: int = 36,
                            pais: str = '') -> list[dict]:
    """Validaciones numericas y de plausibilidad."""
    issues = []
    idx = 0

    for item in items_costeados:
        cant = item.get('cantidad', 0)
        pu = item.get('pu_consolidado', 0) or item.get('pu', 0)
        total = item.get('total', 0)

        # cantidad > 0
        if cant <= 0:
            idx += 1
            issues.append(_issue(idx, 'error', 'alta', 'CostItem',
                                 'cantidad',
                                 f"Item {item.get('item_id','')}: cantidad <= 0",
                                 'Corregir cantidad'))

        # PU > 0
        if pu <= 0:
            idx += 1
            issues.append(_issue(idx, 'error', 'alta', 'CostItem',
                                 'pu',
                                 f"Item {item.get('item_id','')}: PU <= 0",
                                 'Corregir precio unitario'))

        # total == cantidad * PU
        if cant > 0 and pu > 0:
            expected = round(cant * pu, 2)
            if abs(total - expected) > 0.01:
                idx += 1
                issues.append(_issue(idx, 'error', 'alta', 'CostItem',
                                     'total',
                                     f"Item {item.get('item_id','')}: "
                                     f"total ({total}) != cant ({cant}) * PU ({pu}) = {expected}",
                                     'Recalcular total'))

        # Plausibilidad: salarios fuera de rango
        cat = (item.get('categoria', '') or '').lower()
        if 'personal' in cat and pu > 15000:
            idx += 1
            issues.append(_issue(idx, 'warning', 'media', 'CostItem',
                                 'pu',
                                 f"Item {item.get('item_id','')}: salario mensual "
                                 f"muy alto ({pu} EUR)",
                                 'Verificar si el PU es mensual'))

    return issues


def detect_duplicates(recursos: list) -> list[dict]:
    """Detecta recursos duplicados en la misma accion."""
    issues = []
    idx = 0
    seen = Counter()
    for r in recursos:
        key = (r.get('accion_id', ''), r.get('nombre_recurso', '').lower().strip())
        seen[key] += 1

    for (accion, nombre), count in seen.items():
        if count > 1:
            idx += 1
            issues.append(_issue(idx, 'warning', 'media', 'Resource',
                                 'nombre_recurso',
                                 f"Recurso '{nombre}' duplicado {count}x en accion {accion}",
                                 'Consolidar o diferenciar recursos'))
    return issues


def validate_overhead(items_costeados: list, max_pct: float = 0.10) -> list[dict]:
    """Valida que costos administrativos no excedan el limite."""
    issues = []
    total = sum(i.get('total', 0) for i in items_costeados)
    admin = sum(i.get('total', 0) for i in items_costeados
                if 'admin' in (i.get('categoria', '') or '').lower())
    if total > 0 and admin / total > max_pct:
        issues.append(_issue(1, 'warning', 'media', 'Budget',
                             'overhead',
                             f"Costos administrativos ({admin/total:.0%}) exceden "
                             f"limite ({max_pct:.0%})",
                             'Revisar clasificacion de costos'))
    return issues


def generate_full_validation(acciones: list, recursos: list,
                             items_costeados: list,
                             duracion_proyecto: int = 36,
                             pais: str = '') -> list[dict]:
    """Ejecuta todas las validaciones y retorna log consolidado."""
    all_issues = []
    all_issues.extend(validate_chain_consistency(acciones, recursos, items_costeados))
    all_issues.extend(validate_numeric_ranges(items_costeados, duracion_proyecto, pais))
    all_issues.extend(detect_duplicates(recursos))
    all_issues.extend(validate_overhead(items_costeados))

    # Re-numerar
    for i, issue in enumerate(all_issues, 1):
        issue['id'] = f'VAL_{i:03d}'

    return all_issues


def _issue(idx: int, tipo: str, severidad: str, entidad: str,
           campo: str, mensaje: str, sugerencia: str = '') -> dict:
    return {
        'id': f'VAL_{idx:03d}',
        'tipo': tipo,
        'severidad': severidad,
        'entidad': entidad,
        'campo': campo,
        'mensaje': mensaje,
        'sugerencia': sugerencia,
    }
