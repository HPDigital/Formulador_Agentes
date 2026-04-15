"""Excel Writer — Llena plantillas Excel del formulario EU usando datos canónicos.

Soporta:
- A.2 Marco Lógico (1 hoja: matriz logframe + matriz actividades)
- A.3 Presupuesto (3 hojas: presupuesto, justificación, fuentes)

Usa datos canónicos del proyecto via búsqueda en data_store (RAG 2 capas).
"""
import logging
import re
from copy import copy

logger = logging.getLogger(__name__)


def _val(data: dict, key: str):
    """Extrae valor de formato enriquecido o plano."""
    v = data.get(key)
    if isinstance(v, dict) and 'valor' in v:
        return v['valor']
    return v


def _safe(v):
    """Convierte a string seguro para Excel."""
    if v is None:
        return ''
    return str(v)


def _copy_style(ws, src_row, dest_row, max_col):
    """Copia estilo de una fila a otra."""
    for col in range(1, max_col + 1):
        src_cell = ws.cell(row=src_row, column=col)
        dest_cell = ws.cell(row=dest_row, column=col)
        if src_cell.has_style:
            dest_cell.font = copy(src_cell.font)
            dest_cell.border = copy(src_cell.border)
            dest_cell.fill = copy(src_cell.fill)
            dest_cell.number_format = copy(src_cell.number_format)
            dest_cell.alignment = copy(src_cell.alignment)


def fill_marco_logico(wb, data: dict) -> list:
    """Llena la hoja 'Marco Lógico' del A.2.

    Tabla 1 (filas 3-26): Matriz del Marco Lógico
      - Impacto (OG): fila 4
      - Efectos (OE): fila 7
      - Producto 1-5: filas 11, 15, 19, 23, (27 si existe)

    Tabla 2 (filas 29+): Matriz de Actividades
      - Producto 1 + actividades: fila 31+
    """
    warnings = []
    ws = wb.active  # 'Marco Lógico'

    # === TABLA 1: Matriz del Marco Lógico ===

    # Fila 4: Impacto (Objetivo Global)
    ws['B4'] = _safe(_val(data, 'ORA_OG'))
    ws['C4'] = _safe(_val(data, 'ORA_OG_IOV'))
    ws['D4'] = ''  # Línea base OG (no aplica a nivel de impacto)
    ws['E4'] = ''  # Meta OG
    ws['F4'] = ''  # Valor final (se llena post-proyecto)
    ws['G4'] = _safe(_val(data, 'ORA_OG_FDV'))
    ws['H4'] = 'No aplicable a nivel de impacto'

    # Fila 7: Efectos (Objetivo Específico)
    ws['B7'] = _safe(_val(data, 'ORA_OE'))
    ws['C7'] = _safe(_val(data, 'ORA_OE_IOV'))
    ws['D7'] = _safe(_val(data, 'ORA_OE_LINEA_BASE'))
    ws['E7'] = _safe(_val(data, 'ORA_OE_META'))
    ws['F7'] = ''  # Se llena en evaluación final
    ws['G7'] = _safe(_val(data, 'ORA_OE_FDV'))
    ws['H7'] = _safe(_val(data, 'ORA_SUPUESTOS_OE'))

    # Productos (Resultados R1-R5)
    result_rows = [11, 15, 19, 23]  # Filas para Producto 1-4
    supuestos_r = _safe(_val(data, 'ORA_SUPUESTOS_R'))

    for i, row in enumerate(result_rows):
        r_num = i + 1
        r_key = f'ORA_R{r_num}'
        resultado = _val(data, r_key)
        if not resultado:
            continue

        ws.cell(row=row, column=1).value = f'Producto {r_num}'
        ws.cell(row=row, column=2).value = _safe(resultado)
        ws.cell(row=row, column=3).value = _safe(_val(data, f'{r_key}_IOV'))
        ws.cell(row=row, column=4).value = _safe(_val(data, f'{r_key}_LINEA_BASE'))
        ws.cell(row=row, column=5).value = _safe(_val(data, f'{r_key}_META'))
        ws.cell(row=row, column=6).value = ''  # Se llena en evaluación final
        ws.cell(row=row, column=7).value = _safe(_val(data, f'{r_key}_FDV'))
        ws.cell(row=row, column=8).value = f'Supuesto R{r_num}: ' + supuestos_r[:100] if supuestos_r else ''

    # R5 si existe (fila adicional después de Producto 4)
    r5 = _val(data, 'ORA_R5')
    if r5:
        row_r5 = 27  # Después de Producto 4
        ws.cell(row=row_r5, column=1).value = 'Producto 5'
        ws.cell(row=row_r5, column=2).value = _safe(r5)
        ws.cell(row=row_r5, column=3).value = _safe(_val(data, 'ORA_R5_IOV'))
        ws.cell(row=row_r5, column=4).value = _safe(_val(data, 'ORA_R5_LINEA_BASE'))
        ws.cell(row=row_r5, column=5).value = _safe(_val(data, 'ORA_R5_META'))
        ws.cell(row=row_r5, column=7).value = _safe(_val(data, 'ORA_R5_FDV'))

    # === TABLA 2: Matriz de Actividades ===
    act_start_row = 31
    current_row = act_start_row

    for r_num in range(1, 6):
        resultado = _val(data, f'ORA_R{r_num}')
        if not resultado:
            continue

        # Fila del producto
        ws.cell(row=current_row, column=2).value = f'Producto {r_num}: {_safe(resultado)}'

        # Actividades de este resultado
        act_col = 3  # Columna C
        for a_num in range(1, 5):
            act_key = f'ORA_ACT_{r_num}_{a_num}'
            actividad = _val(data, act_key)
            if not actividad:
                continue
            ws.cell(row=current_row, column=act_col).value = _safe(actividad)

            # Extraer costo si está en el texto de la actividad
            cost_match = re.search(r'(?:EUR|€)\s*([\d,.]+)', str(actividad))
            if cost_match:
                cost_str = cost_match.group(1).replace(',', '')
                ws.cell(row=current_row, column=5).value = f'EUR {cost_str}'

            # Supuestos
            ws.cell(row=current_row, column=7).value = _safe(_val(data, 'ORA_SUPUESTOS_R'))[:200] if _val(data, 'ORA_SUPUESTOS_R') else ''

            current_row += 1

        current_row += 1  # Espacio entre productos

    logger.info('Marco Lógico: %d filas de actividades escritas', current_row - act_start_row)
    return warnings


def fill_presupuesto(wb, data: dict) -> list:
    """Llena las 3 hojas del A.3 Presupuesto.

    Hoja 1: Presupuesto (rubros con unidad, cantidad, costo unitario, total)
    Hoja 2: Justificación (descripción y cálculo por rubro)
    Hoja 3: Fuentes de financiamiento (UE + cofinanciación)
    """
    warnings = []

    # Parsear presupuesto total
    pres_total_str = _safe(_val(data, 'ORA_PRESUPUESTO_TOTAL'))
    pres_r_str = _safe(_val(data, 'ORA_PRESUPUESTO_R'))
    rrhh_str = _safe(_val(data, 'ORA_RRHH_ESTRUCTURA'))
    consultores_str = _safe(_val(data, 'ORA_RRHH_CONSULTORES'))

    total_eur = _val(data, 'PROY_003') or 250000
    if isinstance(total_eur, str):
        try:
            total_eur = float(total_eur)
        except ValueError:
            total_eur = 250000

    cofin_eu_pct = _val(data, 'CONV_009') or 95.0
    if isinstance(cofin_eu_pct, str):
        try:
            cofin_eu_pct = float(cofin_eu_pct)
        except ValueError:
            cofin_eu_pct = 95.0

    # Parsear desglose por rubro del ORA_PRESUPUESTO_TOTAL
    rrhh_eur = 85000
    materiales_eur = 120000
    consultores_eur = 25000
    otros_eur = 20000

    match_rrhh = re.search(r'RRHH\s*=?\s*EUR\s*([\d,]+)', pres_total_str)
    if match_rrhh:
        rrhh_eur = int(match_rrhh.group(1).replace(',', ''))
    match_mat = re.search(r'materiales\s*=?\s*EUR\s*([\d,]+)', pres_total_str)
    if match_mat:
        materiales_eur = int(match_mat.group(1).replace(',', ''))
    match_cons = re.search(r'consultores\s*=?\s*EUR\s*([\d,]+)', pres_total_str)
    if match_cons:
        consultores_eur = int(match_cons.group(1).replace(',', ''))

    # Parsear desglose por resultado
    result_budgets = {}
    for match in re.finditer(r'R(\d):\s*EUR\s*([\d,]+)', pres_r_str):
        r_num = int(match.group(1))
        amount = int(match.group(2).replace(',', ''))
        result_budgets[r_num] = amount

    duracion_meses = 24

    # === HOJA 1: Presupuesto ===
    ws1 = wb['1. Presupuesto']

    # 1. Recursos Humanos
    # 1.1.1.1 Director/Project Manager
    ws1['C7'] = duracion_meses
    ws1['D7'] = round(rrhh_eur * 0.25 / duracion_meses)
    ws1['E7'] = round(rrhh_eur * 0.25)

    # 1.1.1.2 Coordinador
    ws1['C8'] = duracion_meses
    ws1['D8'] = round(rrhh_eur * 0.20 / duracion_meses)
    ws1['E8'] = round(rrhh_eur * 0.20)

    # 1.1.2.1 Personal administrativo
    ws1['C10'] = duracion_meses
    ws1['D10'] = round(rrhh_eur * 0.10 / duracion_meses)
    ws1['E10'] = round(rrhh_eur * 0.10)

    # 1.2 Consultores (si hay fila)
    if ws1['A11'].value and 'salarios' in str(ws1['A11'].value).lower():
        ws1['E11'] = consultores_eur

    # 1.3 Dietas
    ws1['C13'] = 4  # viajes internacionales
    ws1['D13'] = 250
    ws1['E13'] = 1000
    ws1['C14'] = 120  # dietas locales
    ws1['D14'] = 30
    ws1['E14'] = 3600
    ws1['C15'] = 50  # participantes seminarios
    ws1['D15'] = 20
    ws1['E15'] = 1000

    # Subtotal RRHH (fila 16 tiene fórmula SUM)

    # 2. Viajes
    ws1['C18'] = 4  # vuelos internacionales
    ws1['D18'] = 800
    ws1['E18'] = 3200
    ws1['C19'] = 24  # transporte local
    ws1['D19'] = 100
    ws1['E19'] = 2400

    # 3. Equipos y suministros
    ws1['E23'] = 5000   # mobiliario/equipos informáticos
    ws1['E24'] = 15000  # maquinaria, herramientas
    ws1['E25'] = 8000   # repuestos
    ws1['E26'] = materiales_eur - 28000  # otros materiales

    # 4. Oficina
    ws1['C29'] = 48   # viajes vehículo
    ws1['D29'] = 50
    ws1['E29'] = 2400
    ws1['C30'] = duracion_meses  # alquiler oficina
    ws1['D30'] = 300
    ws1['E30'] = 7200

    # 5. Otros costes, servicios (buscar filas 31+)
    # Buscar la fila de "Otros costes" o "5."
    for row_num in range(31, 50):
        cell_val = ws1.cell(row=row_num, column=1).value
        if cell_val and ('5.' in str(cell_val) or 'otros' in str(cell_val).lower()):
            break

    # 6. Actividades por resultado (buscar fila "6." o "Otros")
    for row_num in range(35, 80):
        cell_val = ws1.cell(row=row_num, column=1).value
        if cell_val and '6.' in str(cell_val):
            # Llenar actividades por resultado
            act_row = row_num + 1
            for r_num in range(1, 6):
                budget = result_budgets.get(r_num, 0)
                resultado = _val(data, f'ORA_R{r_num}')
                if not resultado or not budget:
                    continue
                ws1.cell(row=act_row, column=1).value = f'6.{r_num} Resultado {r_num}'
                ws1.cell(row=act_row, column=2).value = 'Global'
                ws1.cell(row=act_row, column=3).value = 1
                ws1.cell(row=act_row, column=4).value = budget
                ws1.cell(row=act_row, column=5).value = budget
                act_row += 1
            break

    # === HOJA 2: Justificación ===
    ws2 = wb['2. Justificación']

    # Llenar justificaciones para las rubros principales
    justificaciones = {
        7: ('Director del proyecto al 20% de dedicación', f'{duracion_meses} meses x EUR {round(rrhh_eur * 0.25 / duracion_meses)}/mes'),
        8: ('Coordinador técnico al 20% de dedicación', f'{duracion_meses} meses x EUR {round(rrhh_eur * 0.20 / duracion_meses)}/mes'),
        10: ('Personal administrativo y de apoyo al 20%', f'{duracion_meses} meses x EUR {round(rrhh_eur * 0.10 / duracion_meses)}/mes'),
        13: ('Misiones de seguimiento y coordinación con donante', '4 viajes x EUR 250/día x 1 día'),
        14: ('Desplazamientos del equipo técnico a comunidades', '120 días x EUR 30/día'),
        18: ('Vuelos para coordinación con co-solicitante UE', '4 vuelos x EUR 800'),
        19: ('Transporte terrestre entre comunidades', '24 viajes x EUR 100'),
        23: ('Equipos informáticos para oficina y campo', '2 laptops + 1 impresora + GPS'),
        24: ('Herramientas para conservación de suelos y riego', 'Picos, palas, carretillas, tuberías, geomembrana'),
    }

    for row_num, (desc, calc) in justificaciones.items():
        ws2.cell(row=row_num, column=3).value = desc
        ws2.cell(row=row_num, column=4).value = calc

    # === HOJA 3: Fuentes de Financiamiento ===
    ws3 = wb['3. Fuentes de financiamiento']

    contribucion_ue = round(total_eur * cofin_eu_pct / 100)
    cofinanciacion = total_eur - contribucion_ue

    ws3['C8'] = contribucion_ue  # Contribución UE (A)
    ws3['D8'] = cofin_eu_pct / 100  # Porcentaje

    # Cofinanciamiento (B)
    ws3['A13'] = _safe(_val(data, 'ONG_001')) or 'INPADE'  # Nombre co-financiador
    ws3['B13'] = 'Aporte propio'  # Condiciones
    ws3['C13'] = cofinanciacion

    logger.info('Presupuesto: EUR %d total, EUR %d UE (%.0f%%), EUR %d cofinanciación',
                total_eur, contribucion_ue, cofin_eu_pct, cofinanciacion)
    return warnings


def generate_excel(template_path: str, output_path: str, data: dict, doc_type: str) -> dict:
    """Genera un Excel llenando la plantilla con datos canónicos.

    Args:
        template_path: Ruta al Excel plantilla (A.2 o A.3)
        output_path: Ruta de salida
        data: Dict con todas las claves canónicas del proyecto
        doc_type: 'marco_logico' o 'presupuesto'

    Returns:
        dict con success, warnings, output_path
    """
    import openpyxl

    try:
        wb = openpyxl.load_workbook(template_path)
    except Exception as e:
        return {'success': False, 'warnings': [], 'errors': [f'Error abriendo plantilla: {e}']}

    warnings = []

    if doc_type == 'marco_logico':
        warnings = fill_marco_logico(wb, data)
    elif doc_type == 'presupuesto':
        warnings = fill_presupuesto(wb, data)
    else:
        return {'success': False, 'warnings': [], 'errors': [f'Tipo desconocido: {doc_type}']}

    try:
        wb.save(output_path)
        logger.info('Excel guardado: %s', output_path)
    except Exception as e:
        return {'success': False, 'warnings': warnings, 'errors': [f'Error guardando: {e}']}

    return {'success': True, 'warnings': warnings, 'errors': [], 'output_path': output_path}
