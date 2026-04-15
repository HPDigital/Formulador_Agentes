"""Generador de Excel con 12 hojas auditables.

Usa openpyxl para crear celdas con formulas reales (no valores pegados).
Formato condicional en Gantt y semaforo en validacion.
"""
import logging
from pathlib import Path
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)

# Estilos
HEADER_FONT = Font(bold=True, size=11, color='FFFFFF')
HEADER_FILL = PatternFill(start_color='2F5496', end_color='2F5496', fill_type='solid')
SUBHEADER_FILL = PatternFill(start_color='D6E4F0', end_color='D6E4F0', fill_type='solid')
CURRENCY_FMT = '#,##0.00'
PCT_FMT = '0.0%'
THIN_BORDER = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)
GREEN_FILL = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
YELLOW_FILL = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
RED_FILL = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
GANTT_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
LIGHT_GRAY = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')


def _style_header(ws, row, max_col):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center', wrap_text=True)
        cell.border = THIN_BORDER


def _style_cell(cell, fmt=None, border=True):
    if fmt:
        cell.number_format = fmt
    if border:
        cell.border = THIN_BORDER
    return cell


def create_workbook(financial_data: dict, acciones: list,
                    recursos: list, items_costeados: list,
                    validation_issues: list,
                    project_context: dict) -> Workbook:
    """Crea el workbook Excel completo con 12 hojas.

    Args:
        financial_data: Output del FinancialModelerAgent
        acciones: Lista de acciones (Etapa 1)
        recursos: Lista de recursos (Etapa 2)
        items_costeados: Lista de items costeados (Etapa 3)
        validation_issues: Lista de issues de validacion
        project_context: Contexto del proyecto

    Returns:
        openpyxl.Workbook listo para guardar
    """
    wb = Workbook()

    # Hoja 1: Marco Logico
    write_marco_logico(wb, acciones, project_context)

    # Hoja 2: Recursos por Accion
    write_recursos(wb, recursos)

    # Hoja 3: Precios Unitarios
    write_precios(wb, items_costeados)

    # Hoja 4: Presupuesto Detallado
    write_presupuesto_detallado(wb, financial_data.get('budget_lines', []))

    # Hoja 5: Presupuesto Resumido
    write_resumen(wb, financial_data.get('resumen', {}),
                  financial_data.get('totales', {}))

    # Hoja 6: RRHH
    write_rrhh(wb, financial_data.get('rrhh', []))

    # Hoja 7: Adquisiciones
    write_adquisiciones(wb, financial_data.get('adquisiciones', []))

    # Hoja 8: Gantt
    duracion = int(project_context.get('PROY_004') or
                   project_context.get('duracion_meses') or 18)
    write_gantt(wb, financial_data.get('gantt', []), duracion)

    # Hoja 9: Flujo de Caja
    write_flujo_caja(wb, financial_data.get('flujo_caja', []))

    # Hoja 10: Estado de Resultados
    write_estado_resultados(wb, financial_data.get('estado_resultados', {}))

    # Hoja 11: Balance Proyectado
    write_balance(wb, financial_data.get('balance', {}))

    # Hoja 12: Validacion
    write_validacion(wb, validation_issues)

    # Eliminar la hoja por defecto si quedo vacia
    if 'Sheet' in wb.sheetnames and len(wb.sheetnames) > 1:
        del wb['Sheet']

    return wb


def write_marco_logico(wb: Workbook, acciones: list, context: dict):
    ws = wb.create_sheet('1. Marco Logico')
    headers = ['OE', 'RE', 'Accion ID', 'Nombre Accion', 'Proposito',
               'Entregable', 'Duracion (meses)', 'Inicio', 'Fin']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    # OG/OE context
    og = context.get('ORA_OG') or context.get('OG', '')
    if og:
        ws.cell(row=2, column=1, value='OG:')
        ws.cell(row=2, column=2, value=str(og)[:200])
        ws.merge_cells(start_row=2, start_column=2, end_row=2, end_column=len(headers))

    start_row = 4 if og else 2
    for i, a in enumerate(acciones, start=start_row):
        ws.cell(row=i, column=1, value=a.get('oe_id', ''))
        ws.cell(row=i, column=2, value=a.get('re_id', ''))
        ws.cell(row=i, column=3, value=a.get('accion_id', ''))
        ws.cell(row=i, column=4, value=a.get('nombre_accion', '') or a.get('nombre', ''))
        ws.cell(row=i, column=5, value=a.get('proposito', ''))
        ws.cell(row=i, column=6, value=a.get('entregable', ''))
        ws.cell(row=i, column=7, value=a.get('duracion_meses', ''))
        ws.cell(row=i, column=8, value=a.get('mes_inicio', ''))
        ws.cell(row=i, column=9, value=a.get('mes_fin', ''))
        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    # Conteo formulas
    end_row = start_row + len(acciones)
    ws.cell(row=end_row + 1, column=1, value='Total acciones:')
    ws.cell(row=end_row + 1, column=2).value = f'=COUNTA(C{start_row}:C{end_row - 1})'
    ws.cell(row=end_row + 1, column=2).font = Font(bold=True)

    _autofit(ws)


def write_recursos(wb: Workbook, recursos: list):
    ws = wb.create_sheet('2. Recursos')
    headers = ['Item ID', 'Accion ID', 'Categoria', 'Subcategoria',
               'Nombre Recurso', 'Especificacion', 'Unidad', 'Cantidad',
               'Regla de Calculo', 'Directo', 'Compra', 'Periodo']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    for i, r in enumerate(recursos, start=2):
        ws.cell(row=i, column=1, value=r.get('item_id', ''))
        ws.cell(row=i, column=2, value=r.get('accion_id', ''))
        ws.cell(row=i, column=3, value=r.get('categoria', ''))
        ws.cell(row=i, column=4, value=r.get('subcategoria', ''))
        ws.cell(row=i, column=5, value=r.get('nombre_recurso', ''))
        ws.cell(row=i, column=6, value=r.get('especificacion_tecnica', ''))
        ws.cell(row=i, column=7, value=r.get('unidad_medida', ''))
        _style_cell(ws.cell(row=i, column=8, value=r.get('cantidad', 0)), CURRENCY_FMT)
        ws.cell(row=i, column=9, value=r.get('regla_calculo', ''))
        ws.cell(row=i, column=10, value='Si' if r.get('es_directo', True) else 'No')
        ws.cell(row=i, column=11, value='Si' if r.get('es_compra', False) else 'No')
        ws.cell(row=i, column=12, value=r.get('periodo_uso', ''))
        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    _autofit(ws)


def write_precios(wb: Workbook, items: list):
    ws = wb.create_sheet('3. Precios Unitarios')
    headers = ['Item ID', 'Nombre', 'PU Consolidado', 'Moneda',
               'Confiabilidad', 'N Fuentes', 'Fuente Principal',
               'Tipo Fuente', 'Observaciones']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    for i, item in enumerate(items, start=2):
        ws.cell(row=i, column=1, value=item.get('item_id', ''))
        ws.cell(row=i, column=2, value=item.get('nombre', ''))
        _style_cell(ws.cell(row=i, column=3, value=item.get('pu_consolidado', 0)), CURRENCY_FMT)
        ws.cell(row=i, column=4, value=item.get('moneda', 'EUR'))
        _style_cell(ws.cell(row=i, column=5, value=item.get('confiabilidad_precio', 0)), PCT_FMT)

        fuentes = item.get('fuentes_precio', [])
        ws.cell(row=i, column=6, value=len(fuentes))
        if fuentes:
            ws.cell(row=i, column=7, value=fuentes[0].get('fuente', ''))
            ws.cell(row=i, column=8, value=fuentes[0].get('tipo_fuente', ''))
            ws.cell(row=i, column=9, value=fuentes[0].get('observaciones', ''))

        # Semaforo de confiabilidad
        conf = item.get('confiabilidad_precio', 0)
        cell = ws.cell(row=i, column=5)
        if conf >= 0.7:
            cell.fill = GREEN_FILL
        elif conf >= 0.4:
            cell.fill = YELLOW_FILL
        else:
            cell.fill = RED_FILL

        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    _autofit(ws)


def write_presupuesto_detallado(wb: Workbook, lines: list):
    ws = wb.create_sheet('4. Presupuesto Detallado')
    headers = ['ID', 'OE', 'RE', 'Accion', 'Item', 'Nombre',
               'Categoria', 'Unidad', 'Cantidad', 'PU', 'Total',
               'Mes Inicio', 'Mes Fin', 'Fuente Precio', 'Directo']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    cant_col = 9   # I
    pu_col = 10    # J
    total_col = 11 # K

    for i, l in enumerate(lines, start=2):
        ws.cell(row=i, column=1, value=l.get('id', ''))
        ws.cell(row=i, column=2, value=l.get('oe_id', ''))
        ws.cell(row=i, column=3, value=l.get('re_id', ''))
        ws.cell(row=i, column=4, value=l.get('accion_id', ''))
        ws.cell(row=i, column=5, value=l.get('item_id', ''))
        ws.cell(row=i, column=6, value=l.get('nombre', ''))
        ws.cell(row=i, column=7, value=l.get('categoria', ''))
        ws.cell(row=i, column=8, value=l.get('unidad', ''))
        _style_cell(ws.cell(row=i, column=cant_col, value=l.get('cantidad', 0)), CURRENCY_FMT)
        _style_cell(ws.cell(row=i, column=pu_col, value=l.get('pu', 0)), CURRENCY_FMT)
        # Formula: =Cantidad*PU
        ws.cell(row=i, column=total_col).value = f'=I{i}*J{i}'
        _style_cell(ws.cell(row=i, column=total_col), CURRENCY_FMT)
        ws.cell(row=i, column=12, value=l.get('mes_inicio', ''))
        ws.cell(row=i, column=13, value=l.get('mes_fin', ''))
        ws.cell(row=i, column=14, value=l.get('fuente_precio', ''))
        ws.cell(row=i, column=15, value='Si' if l.get('es_directo', True) else 'No')
        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    # Totals
    end_row = len(lines) + 1
    total_row = end_row + 1
    ws.cell(row=total_row, column=8, value='TOTAL:')
    ws.cell(row=total_row, column=8).font = Font(bold=True)
    ws.cell(row=total_row, column=total_col).value = f'=SUM(K2:K{end_row})'
    _style_cell(ws.cell(row=total_row, column=total_col), CURRENCY_FMT)
    ws.cell(row=total_row, column=total_col).font = Font(bold=True)

    _autofit(ws)


def write_resumen(wb: Workbook, resumen: dict, totales: dict):
    ws = wb.create_sheet('5. Presupuesto Resumido')

    row = 1
    ws.cell(row=row, column=1, value='PRESUPUESTO RESUMIDO')
    ws.cell(row=row, column=1).font = Font(bold=True, size=14)
    row += 2

    # Por OE
    ws.cell(row=row, column=1, value='Por Objetivo Especifico')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    ws.cell(row=row, column=1, value='OE')
    ws.cell(row=row, column=2, value='Monto')
    _style_header(ws, row, 2)
    row += 1
    por_oe = resumen.get('por_oe', {})
    start = row
    for oe, monto in por_oe.items():
        ws.cell(row=row, column=1, value=oe)
        _style_cell(ws.cell(row=row, column=2, value=monto), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL OEs').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)
    row += 2

    # Por Categoria
    ws.cell(row=row, column=1, value='Por Categoria de Costo')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    ws.cell(row=row, column=1, value='Categoria')
    ws.cell(row=row, column=2, value='Monto')
    _style_header(ws, row, 2)
    row += 1
    por_cat = resumen.get('por_categoria', {})
    start = row
    for cat, monto in por_cat.items():
        ws.cell(row=row, column=1, value=cat)
        _style_cell(ws.cell(row=row, column=2, value=monto), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)
    row += 2

    # Por Trimestre
    ws.cell(row=row, column=1, value='Por Trimestre')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    ws.cell(row=row, column=1, value='Trimestre')
    ws.cell(row=row, column=2, value='Monto')
    _style_header(ws, row, 2)
    row += 1
    por_trim = resumen.get('por_trimestre', {})
    start = row
    for trim, monto in por_trim.items():
        ws.cell(row=row, column=1, value=trim)
        _style_cell(ws.cell(row=row, column=2, value=monto), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)
    row += 2

    # Totales
    ws.cell(row=row, column=1, value='TOTALES DEL PROYECTO')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    for label, key in [('Costos Directos', 'total_directo'),
                        ('Costos Indirectos', 'total_indirecto'),
                        ('Overhead', 'overhead'),
                        ('TOTAL PROYECTO', 'total_proyecto'),
                        ('Presupuesto Maximo', 'presupuesto_max'),
                        ('Viable', 'viable'),
                        ('Exceso', 'exceso')]:
        ws.cell(row=row, column=1, value=label)
        val = totales.get(key, '')
        if isinstance(val, (int, float)):
            _style_cell(ws.cell(row=row, column=2, value=val), CURRENCY_FMT)
        else:
            ws.cell(row=row, column=2, value=str(val))
        if label == 'TOTAL PROYECTO':
            ws.cell(row=row, column=1).font = Font(bold=True)
            ws.cell(row=row, column=2).font = Font(bold=True)
        row += 1

    _autofit(ws)


def write_rrhh(wb: Workbook, rrhh: list):
    ws = wb.create_sheet('6. RRHH')
    headers = ['Perfil', 'Categoria', 'OE', 'Tipo Contrato',
               'Dedicacion %', 'Meses', 'Costo Mensual', 'Costo Total']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    ded_col = 5  # E
    mes_col = 6  # F
    cm_col = 7   # G
    ct_col = 8   # H

    for i, r in enumerate(rrhh, start=2):
        ws.cell(row=i, column=1, value=r.get('perfil', ''))
        ws.cell(row=i, column=2, value=r.get('categoria', ''))
        ws.cell(row=i, column=3, value=r.get('oe_id', ''))
        ws.cell(row=i, column=4, value=r.get('tipo_contrato', ''))
        _style_cell(ws.cell(row=i, column=ded_col, value=r.get('dedicacion_pct', 100)), PCT_FMT)
        ws.cell(row=i, column=mes_col, value=r.get('meses', 0))
        _style_cell(ws.cell(row=i, column=cm_col, value=r.get('costo_mensual', 0)), CURRENCY_FMT)
        # Formula: =Meses*CostoMensual
        ws.cell(row=i, column=ct_col).value = f'=F{i}*G{i}'
        _style_cell(ws.cell(row=i, column=ct_col), CURRENCY_FMT)
        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    # Total
    end_row = len(rrhh) + 1
    total_row = end_row + 1
    ws.cell(row=total_row, column=7, value='TOTAL:').font = Font(bold=True)
    ws.cell(row=total_row, column=ct_col).value = f'=SUM(H2:H{end_row})'
    _style_cell(ws.cell(row=total_row, column=ct_col), CURRENCY_FMT)
    ws.cell(row=total_row, column=ct_col).font = Font(bold=True)

    _autofit(ws)


def write_adquisiciones(wb: Workbook, adquis: list):
    ws = wb.create_sheet('7. Adquisiciones')
    headers = ['Nombre', 'Categoria', 'Cantidad', 'Unidad',
               'Costo Total', 'Metodo Sugerido', 'Mes Estimado']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    for i, a in enumerate(adquis, start=2):
        ws.cell(row=i, column=1, value=a.get('nombre', ''))
        ws.cell(row=i, column=2, value=a.get('categoria', ''))
        ws.cell(row=i, column=3, value=a.get('cantidad', 0))
        ws.cell(row=i, column=4, value=a.get('unidad', ''))
        _style_cell(ws.cell(row=i, column=5, value=a.get('costo_total', 0)), CURRENCY_FMT)
        ws.cell(row=i, column=6, value=a.get('metodo_sugerido', ''))
        ws.cell(row=i, column=7, value=a.get('mes_estimado', ''))
        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    end_row = len(adquis) + 1
    total_row = end_row + 1
    ws.cell(row=total_row, column=4, value='TOTAL:').font = Font(bold=True)
    ws.cell(row=total_row, column=5).value = f'=SUM(E2:E{end_row})'
    _style_cell(ws.cell(row=total_row, column=5), CURRENCY_FMT)
    ws.cell(row=total_row, column=5).font = Font(bold=True)

    _autofit(ws)


def write_gantt(wb: Workbook, gantt: list, duracion: int):
    ws = wb.create_sheet('8. Gantt')

    # Headers
    fixed_headers = ['ID', 'Accion', 'Inicio', 'Fin', 'Duracion', 'Dependencia']
    for col, h in enumerate(fixed_headers, 1):
        ws.cell(row=1, column=col, value=h)

    # Meses columns
    mes_start_col = len(fixed_headers) + 1
    for m in range(1, duracion + 1):
        ws.cell(row=1, column=mes_start_col + m - 1, value=f'M{m}')

    total_cols = mes_start_col + duracion - 1
    _style_header(ws, 1, total_cols)

    for i, t in enumerate(gantt, start=2):
        ws.cell(row=i, column=1, value=t.get('id', ''))
        ws.cell(row=i, column=2, value=t.get('nombre', ''))
        ws.cell(row=i, column=3, value=t.get('inicio', 1))
        ws.cell(row=i, column=4, value=t.get('fin', 1))
        ws.cell(row=i, column=5, value=t.get('duracion', 1))
        ws.cell(row=i, column=6, value=t.get('dependencia', '') or '')

        for col in range(1, len(fixed_headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

        # Barras Gantt con formato condicional
        inicio = t.get('inicio', 1)
        fin = t.get('fin', 1)
        meses_activos = t.get('meses_activos', list(range(inicio, fin + 1)))

        for m in range(1, duracion + 1):
            cell = ws.cell(row=i, column=mes_start_col + m - 1)
            if m in meses_activos:
                cell.fill = GANTT_FILL
                cell.value = 'X'
                cell.font = Font(color='FFFFFF', bold=True)
                cell.alignment = Alignment(horizontal='center')
            cell.border = THIN_BORDER

    # Column widths
    for col in range(1, len(fixed_headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 15
    ws.column_dimensions['B'].width = 40
    for m in range(duracion):
        ws.column_dimensions[get_column_letter(mes_start_col + m)].width = 4


def write_flujo_caja(wb: Workbook, flujo: list):
    ws = wb.create_sheet('9. Flujo de Caja')
    headers = ['Mes', 'Ingresos', 'Egresos', 'Saldo Mensual', 'Saldo Acumulado']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    for i, f in enumerate(flujo, start=2):
        ws.cell(row=i, column=1, value=f.get('mes', i - 1))
        _style_cell(ws.cell(row=i, column=2, value=f.get('ingresos', 0)), CURRENCY_FMT)
        _style_cell(ws.cell(row=i, column=3, value=f.get('egresos', 0)), CURRENCY_FMT)
        # Saldo = Ingresos - Egresos
        ws.cell(row=i, column=4).value = f'=B{i}-C{i}'
        _style_cell(ws.cell(row=i, column=4), CURRENCY_FMT)
        # Saldo Acumulado
        if i == 2:
            ws.cell(row=i, column=5).value = f'=D{i}'
        else:
            ws.cell(row=i, column=5).value = f'=E{i - 1}+D{i}'
        _style_cell(ws.cell(row=i, column=5), CURRENCY_FMT)

        # Resaltar meses con tension de caja
        saldo_acum = f.get('saldo_acumulado', 0)
        if saldo_acum < 0:
            for col in range(1, 6):
                ws.cell(row=i, column=col).fill = RED_FILL

        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    # Totales
    end_row = len(flujo) + 1
    total_row = end_row + 1
    ws.cell(row=total_row, column=1, value='TOTAL').font = Font(bold=True)
    ws.cell(row=total_row, column=2).value = f'=SUM(B2:B{end_row})'
    ws.cell(row=total_row, column=3).value = f'=SUM(C2:C{end_row})'
    for col in [2, 3]:
        _style_cell(ws.cell(row=total_row, column=col), CURRENCY_FMT)
        ws.cell(row=total_row, column=col).font = Font(bold=True)

    _autofit(ws)


def write_estado_resultados(wb: Workbook, estado: dict):
    ws = wb.create_sheet('10. Estado Resultados')

    row = 1
    ws.cell(row=row, column=1, value='ESTADO DE RESULTADOS PROYECTADO')
    ws.cell(row=row, column=1).font = Font(bold=True, size=14)
    row += 2

    # Ingresos
    ws.cell(row=row, column=1, value='INGRESOS')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    ingresos = estado.get('ingresos', {})
    ing_start = row
    for label, key in [('Financiador principal', 'financiador_principal'),
                        ('Cofinanciacion local', 'cofinanciacion_local')]:
        ws.cell(row=row, column=1, value=label)
        _style_cell(ws.cell(row=row, column=2, value=ingresos.get(key, 0)), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL INGRESOS').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{ing_start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)
    row += 2

    # Gastos
    ws.cell(row=row, column=1, value='GASTOS')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    gastos = estado.get('gastos', {})
    gas_start = row
    for label, key in [('Costos directos', 'costos_directos'),
                        ('Costos indirectos', 'costos_indirectos'),
                        ('Overhead', 'overhead')]:
        ws.cell(row=row, column=1, value=label)
        _style_cell(ws.cell(row=row, column=2, value=gastos.get(key, 0)), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL GASTOS').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{gas_start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)
    total_gastos_row = row
    row += 2

    # Resultado neto
    ws.cell(row=row, column=1, value='RESULTADO NETO').font = Font(bold=True, size=12)
    total_ingresos_row = ing_start + 2  # row of TOTAL INGRESOS
    ws.cell(row=row, column=2).value = f'=B{total_ingresos_row}-B{total_gastos_row}'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True, size=12)

    _autofit(ws)


def write_balance(wb: Workbook, balance: dict):
    ws = wb.create_sheet('11. Balance Proyectado')

    row = 1
    ws.cell(row=row, column=1, value='BALANCE GENERAL PROYECTADO')
    ws.cell(row=row, column=1).font = Font(bold=True, size=14)
    row += 2

    # Activos
    ws.cell(row=row, column=1, value='ACTIVOS')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    activos = balance.get('activos', {})
    act_start = row
    for label, key in [('Efectivo operativo', 'efectivo_operativo'),
                        ('Anticipos por ejecutar', 'anticipos_por_ejecutar'),
                        ('Activos fijos', 'activos_fijos'),
                        ('Otros activos', 'otros_activos')]:
        ws.cell(row=row, column=1, value=label)
        _style_cell(ws.cell(row=row, column=2, value=activos.get(key, 0)), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL ACTIVOS').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{act_start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)
    row += 2

    # Pasivos
    ws.cell(row=row, column=1, value='PASIVOS Y PATRIMONIO')
    ws.cell(row=row, column=1).font = Font(bold=True, size=12)
    row += 1
    pasivos = balance.get('pasivos_patrimonio', {})
    pas_start = row
    for label, key in [('Obligaciones operativas', 'obligaciones_operativas'),
                        ('Fondos afectados', 'fondos_afectados')]:
        ws.cell(row=row, column=1, value=label)
        _style_cell(ws.cell(row=row, column=2, value=pasivos.get(key, 0)), CURRENCY_FMT)
        row += 1
    ws.cell(row=row, column=1, value='TOTAL PASIVOS + PATRIMONIO').font = Font(bold=True)
    ws.cell(row=row, column=2).value = f'=SUM(B{pas_start}:B{row - 1})'
    _style_cell(ws.cell(row=row, column=2), CURRENCY_FMT)
    ws.cell(row=row, column=2).font = Font(bold=True)

    _autofit(ws)


def write_validacion(wb: Workbook, issues: list):
    ws = wb.create_sheet('12. Validacion')
    headers = ['ID', 'Tipo', 'Severidad', 'Entidad', 'Campo',
               'Mensaje', 'Sugerencia']
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)
    _style_header(ws, 1, len(headers))

    for i, issue in enumerate(issues, start=2):
        ws.cell(row=i, column=1, value=issue.get('id', ''))
        ws.cell(row=i, column=2, value=issue.get('tipo', ''))
        ws.cell(row=i, column=3, value=issue.get('severidad', ''))
        ws.cell(row=i, column=4, value=issue.get('entidad', ''))
        ws.cell(row=i, column=5, value=issue.get('campo', ''))
        ws.cell(row=i, column=6, value=issue.get('mensaje', ''))
        ws.cell(row=i, column=7, value=issue.get('sugerencia', ''))

        # Semaforo por tipo
        tipo = issue.get('tipo', '')
        if tipo == 'error':
            ws.cell(row=i, column=2).fill = RED_FILL
        elif tipo == 'warning':
            ws.cell(row=i, column=2).fill = YELLOW_FILL
        else:
            ws.cell(row=i, column=2).fill = GREEN_FILL

        for col in range(1, len(headers) + 1):
            _style_cell(ws.cell(row=i, column=col))

    # Summary
    end_row = len(issues) + 1
    summary_row = end_row + 2
    ws.cell(row=summary_row, column=1, value='RESUMEN DE VALIDACION')
    ws.cell(row=summary_row, column=1).font = Font(bold=True, size=12)
    ws.cell(row=summary_row + 1, column=1, value='Errores:')
    ws.cell(row=summary_row + 1, column=2).value = f'=COUNTIF(B2:B{end_row},"error")'
    ws.cell(row=summary_row + 1, column=2).fill = RED_FILL
    ws.cell(row=summary_row + 2, column=1, value='Advertencias:')
    ws.cell(row=summary_row + 2, column=2).value = f'=COUNTIF(B2:B{end_row},"warning")'
    ws.cell(row=summary_row + 2, column=2).fill = YELLOW_FILL
    ws.cell(row=summary_row + 3, column=1, value='Info:')
    ws.cell(row=summary_row + 3, column=2).value = f'=COUNTIF(B2:B{end_row},"info")'
    ws.cell(row=summary_row + 3, column=2).fill = GREEN_FILL
    ws.cell(row=summary_row + 4, column=1, value='Total issues:')
    ws.cell(row=summary_row + 4, column=2).value = f'=COUNTA(A2:A{end_row})'
    ws.cell(row=summary_row + 4, column=2).font = Font(bold=True)

    _autofit(ws)


def save_workbook(wb: Workbook, output_path: str | Path) -> str:
    """Guarda el workbook en disco."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(path))
    logger.info('Excel guardado: %s', path)
    return str(path)


def _autofit(ws, min_width=8, max_width=50):
    """Auto-ajusta ancho de columnas."""
    for col_cells in ws.columns:
        max_len = min_width
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells[:50]:  # Sample first 50 rows
            if cell.value:
                cell_len = len(str(cell.value))
                max_len = max(max_len, min(cell_len + 2, max_width))
        ws.column_dimensions[col_letter].width = max_len
