"""Motor Word APA 7ma Edicion — escribe contenido formateado en .docx.

Responsabilidades:
- Configurar pagina (margenes, tamano, numeracion)
- Escribir tablas formato APA (3 lineas horizontales, sin bordes verticales)
- Escribir parrafos narrativos (Times New Roman 12pt, interlineado doble)
- Aplicar 5 niveles de titulo APA
- Limpiar artefactos markdown
- Marcar secciones pendientes con resaltado
"""
import re
import logging
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

logger = logging.getLogger(__name__)

# Default format: APA 7
FONT_NAME = 'Times New Roman'
FONT_SIZE_TEXT = Pt(12)
FONT_SIZE_TABLE = Pt(11)
LINE_SPACING = WD_LINE_SPACING.DOUBLE
MARGIN = Cm(2.54)
FIRST_LINE_INDENT = Cm(1.27)
APA_TABLE_BORDER_COLOR = '000000'

# Table counter for auto-numbering
_table_counter = 0


def apply_custom_format(format_instructions: str):
    """Aplica formato personalizado segun instrucciones de la convocatoria.

    Parsea instrucciones como: "Arial 10, margenes 2cm, espacio simple"
    y modifica las constantes del modulo para que todo el documento
    use el formato solicitado.
    """
    global FONT_NAME, FONT_SIZE_TEXT, FONT_SIZE_TABLE, LINE_SPACING, MARGIN, FIRST_LINE_INDENT

    if not format_instructions:
        return

    text = format_instructions.lower()

    # Detectar fuente
    if 'arial' in text:
        FONT_NAME = 'Arial'
    elif 'calibri' in text:
        FONT_NAME = 'Calibri'
    elif 'times' in text:
        FONT_NAME = 'Times New Roman'

    # Detectar tamano de fuente
    import re
    font_match = re.search(r'(?:arial|calibri|times)[^\d]*(\d+)', text)
    if font_match:
        size = int(font_match.group(1))
        FONT_SIZE_TEXT = Pt(size)
        FONT_SIZE_TABLE = Pt(max(size - 1, 8))
    else:
        size_match = re.search(r'letra\s+(\d+)', text)
        if size_match:
            size = int(size_match.group(1))
            FONT_SIZE_TEXT = Pt(size)
            FONT_SIZE_TABLE = Pt(max(size - 1, 8))

    # Detectar margenes - soporta variaciones: "margenes de 2cm", "margenes seran de 2 cm", etc.
    margin_match = re.search(r'm[aá]rgen(?:es)?[\s\w]*?(\d+(?:[.,]\d+)?)\s*cm', text)
    if margin_match:
        margin_cm = float(margin_match.group(1).replace(',', '.'))
        MARGIN = Cm(margin_cm)

    # Detectar interlineado
    if 'espacio simple' in text or 'un espacio' in text or 'a un espacio' in text or 'simple' in text:
        LINE_SPACING = WD_LINE_SPACING.SINGLE
        FIRST_LINE_INDENT = Cm(0)  # Sin sangria en formato compacto
    elif 'espacio 1.5' in text or '1.5' in text:
        LINE_SPACING = WD_LINE_SPACING.ONE_POINT_FIVE
        FIRST_LINE_INDENT = Cm(0.75)
    elif 'doble' in text:
        LINE_SPACING = WD_LINE_SPACING.DOUBLE
        FIRST_LINE_INDENT = Cm(1.27)

    logger.info('Formato personalizado aplicado: %s %spt, margenes %.1fcm, interlineado %s',
                FONT_NAME, FONT_SIZE_TEXT, MARGIN / 360000, LINE_SPACING)


def reset_table_counter():
    global _table_counter
    _table_counter = 0


def setup_page(doc: Document):
    """Configura pagina APA 7: margenes 2.54cm, A4."""
    for section in doc.sections:
        section.top_margin = MARGIN
        section.bottom_margin = MARGIN
        section.left_margin = MARGIN
        section.right_margin = MARGIN
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)


def _set_font(run, size=FONT_SIZE_TEXT, bold=False, italic=False, color=None):
    """Aplica fuente Times New Roman con parametros."""
    run.font.name = FONT_NAME
    run.font.size = size
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    # Force Times New Roman for East Asian fallback
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="{FONT_NAME}" w:hAnsi="{FONT_NAME}"/>')
        rPr.append(rFonts)
    else:
        rFonts.set(qn('w:ascii'), FONT_NAME)
        rFonts.set(qn('w:hAnsi'), FONT_NAME)


def _set_paragraph_apa(paragraph, alignment=WD_ALIGN_PARAGRAPH.LEFT,
                       first_indent=None, left_indent=None,
                       spacing=LINE_SPACING, space_before=Pt(0), space_after=Pt(0)):
    """Aplica formato APA 7 a un parrafo."""
    pf = paragraph.paragraph_format
    pf.alignment = alignment
    pf.line_spacing_rule = spacing
    pf.space_before = space_before
    pf.space_after = space_after
    if first_indent is not None:
        pf.first_line_indent = first_indent
    if left_indent is not None:
        pf.left_indent = left_indent


def sanitize_markdown(text: str) -> str:
    """Limpia artefactos markdown del texto."""
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^-{3,}\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\*{3,}\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'```[\s\S]*?```', '', text)
    return text.strip()


def write_heading(doc, paragraph, text: str, level: int):
    """Escribe un titulo APA 7 en el estilo del nivel correspondiente.

    Asigna estilos Word reales (Heading 1/2/3/4) para que:
    - El panel de navegacion de Word los reconozca
    - La tabla de contenidos los incluya
    - La jerarquia del documento sea correcta
    No crea parrafos nuevos — modifica el parrafo existente de la plantilla.
    """
    # Asignar estilo Word real segun nivel
    heading_styles = {1: 'Heading 1', 2: 'Heading 2', 3: 'Heading 3', 4: 'Heading 4'}
    if level in heading_styles:
        try:
            paragraph.style = doc.styles[heading_styles[level]]
        except KeyError:
            pass  # Si el estilo no existe en la plantilla, aplicar formato manual

    # Clear existing runs
    for run in paragraph.runs:
        run.text = ''
    if paragraph.runs:
        run = paragraph.runs[0]
    else:
        run = paragraph.add_run()
    run.text = text

    # Aplicar formato APA 7 adicional sobre el estilo base
    if level == 1:
        _set_paragraph_apa(paragraph, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                           space_before=Pt(24), space_after=Pt(12))
        _set_font(run, size=Pt(14), bold=True)
    elif level == 2:
        _set_paragraph_apa(paragraph, alignment=WD_ALIGN_PARAGRAPH.LEFT,
                           space_before=Pt(18), space_after=Pt(6))
        _set_font(run, size=Pt(13), bold=True)
    elif level == 3:
        _set_paragraph_apa(paragraph, alignment=WD_ALIGN_PARAGRAPH.LEFT,
                           space_before=Pt(12), space_after=Pt(6))
        _set_font(run, size=FONT_SIZE_TEXT, bold=True, italic=True)
    elif level == 4:
        _set_paragraph_apa(paragraph, left_indent=FIRST_LINE_INDENT,
                           space_before=Pt(12), space_after=Pt(6))
        _set_font(run, size=FONT_SIZE_TEXT, bold=True)
    elif level == 5:
        _set_paragraph_apa(paragraph, left_indent=FIRST_LINE_INDENT,
                           space_before=Pt(12), space_after=Pt(6))
        _set_font(run, size=FONT_SIZE_TEXT, bold=True, italic=True)


def write_narrative(doc, paragraph, text: str):
    """Reemplaza un parrafo placeholder con texto narrativo APA 7.

    Maneja multiples parrafos (separados por doble newline).
    El primer parrafo reusa el existente; los siguientes se insertan despues.
    Soporta **negrita** y *cursiva* inline.
    """
    text = sanitize_markdown(text)
    paragraphs_text = [p.strip() for p in text.split('\n\n') if p.strip()]

    if not paragraphs_text:
        return

    # First paragraph: reuse existing
    _write_single_paragraph(paragraph, paragraphs_text[0])

    # Additional paragraphs: insert after
    current = paragraph
    for para_text in paragraphs_text[1:]:
        new_para = _insert_paragraph_after(current)
        _write_single_paragraph(new_para, para_text)
        current = new_para


def _write_single_paragraph(paragraph, text: str):
    """Escribe un parrafo individual con formato APA 7."""
    # Clear existing
    for run in paragraph.runs:
        run.text = ''

    _set_paragraph_apa(paragraph, first_indent=FIRST_LINE_INDENT)

    # Parse inline formatting: **bold** and *italic*
    parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', text)
    first_run = True
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.runs[0] if first_run and paragraph.runs else paragraph.add_run()
            run.text = part[2:-2]
            _set_font(run, bold=True)
        elif part.startswith('*') and part.endswith('*'):
            run = paragraph.runs[0] if first_run and paragraph.runs else paragraph.add_run()
            run.text = part[1:-1]
            _set_font(run, italic=True)
        else:
            run = paragraph.runs[0] if first_run and paragraph.runs else paragraph.add_run()
            run.text = part
            _set_font(run)
        first_run = False


def _insert_paragraph_after(paragraph):
    """Inserta un parrafo nuevo despues del parrafo dado."""
    new_p = parse_xml(f'<w:p {nsdecls("w")}/>')
    paragraph._element.addnext(new_p)
    from docx.text.paragraph import Paragraph
    new_para = Paragraph(new_p, paragraph._parent)
    return new_para


def write_table(doc, paragraph, title: str, headers: list,
                rows: list, note: str = None):
    """Escribe una tabla formato APA 7 reemplazando el parrafo placeholder.

    APA 7 tables:
    - Title above in italic (Tabla N. Titulo)
    - Only 3 horizontal lines: top, below header, bottom
    - NO vertical borders
    - Header row bold and centered
    - Note below: "Nota. " in italic + text
    """
    global _table_counter
    _table_counter += 1

    # Clear placeholder text
    for run in paragraph.runs:
        run.text = ''

    # Write table title (italic, above table)
    if paragraph.runs:
        run = paragraph.runs[0]
    else:
        run = paragraph.add_run()
    run.text = f'Tabla {_table_counter}'
    _set_font(run, italic=True)
    title_run = paragraph.add_run(f'\n{title}')
    _set_font(title_run, italic=True)
    _set_paragraph_apa(paragraph, spacing=WD_LINE_SPACING.DOUBLE)

    # Create table after the title paragraph
    n_rows = len(rows) + 1  # +1 for header
    n_cols = len(headers)
    if n_cols == 0:
        return

    table = doc.add_table(rows=n_rows, cols=n_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Move table after the title paragraph
    paragraph._element.addnext(table._tbl)

    # Remove all borders first
    _remove_all_borders(table)

    # Header row
    for j, header in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ''
        run = cell.paragraphs[0].add_run(str(header))
        _set_font(run, size=FONT_SIZE_TABLE, bold=True)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Data rows
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            if j < n_cols:
                cell = table.rows[i + 1].cells[j]
                cell.text = ''
                run = cell.paragraphs[0].add_run(str(value))
                _set_font(run, size=FONT_SIZE_TABLE)

    # Apply APA 3-line borders
    _apply_apa_borders(table)

    # Note below table
    if note:
        note_para = _insert_paragraph_after_element(table._tbl, doc)
        nota_run = note_para.add_run('Nota. ')
        _set_font(nota_run, italic=True, size=FONT_SIZE_TABLE)
        text_run = note_para.add_run(note)
        _set_font(text_run, size=FONT_SIZE_TABLE)
        _set_paragraph_apa(note_para, spacing=WD_LINE_SPACING.DOUBLE)


def _remove_all_borders(table):
    """Remueve todos los bordes de la tabla."""
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    existing = tblPr.find(qn('w:tblBorders'))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(borders)


def _apply_apa_borders(table):
    """Aplica las 3 lineas horizontales APA: arriba header, debajo header, fondo tabla."""
    border_xml = (
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="{APA_TABLE_BORDER_COLOR}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{APA_TABLE_BORDER_COLOR}"/>'
        '</w:tcBorders>'
    )
    bottom_only = (
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{APA_TABLE_BORDER_COLOR}"/>'
        '</w:tcBorders>'
    )

    # Header row: top + bottom borders
    for cell in table.rows[0].cells:
        tcPr = cell._element.get_or_add_tcPr()
        existing = tcPr.find(qn('w:tcBorders'))
        if existing is not None:
            tcPr.remove(existing)
        tcPr.append(parse_xml(border_xml))

    # Last row: bottom border only
    if len(table.rows) > 1:
        last_row = table.rows[-1]
        for cell in last_row.cells:
            tcPr = cell._element.get_or_add_tcPr()
            existing = tcPr.find(qn('w:tcBorders'))
            if existing is not None:
                tcPr.remove(existing)
            tcPr.append(parse_xml(bottom_only))


def _insert_paragraph_after_element(element, doc):
    """Inserta un parrafo nuevo despues de un elemento XML (tabla, etc)."""
    new_p = parse_xml(f'<w:p {nsdecls("w")}/>')
    element.addnext(new_p)
    from docx.text.paragraph import Paragraph
    return Paragraph(new_p, doc.element.body)


def write_pending(doc, paragraph, message: str):
    """Escribe un marcador [PENDIENTE] con resaltado amarillo."""
    for run in paragraph.runs:
        run.text = ''
    run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
    run.text = f'[PENDIENTE: {message}]'
    _set_font(run, italic=True)
    # Yellow highlight
    rPr = run._element.get_or_add_rPr()
    highlight = parse_xml(f'<w:highlight {nsdecls("w")} w:val="yellow"/>')
    rPr.append(highlight)


def write_needs_review(doc, paragraph, text: str):
    """Escribe contenido con marcador [REQUIERE REVISION] en naranja."""
    for run in paragraph.runs:
        run.text = ''
    marker = paragraph.add_run('[REQUIERE REVISION] ')
    _set_font(marker, bold=True, italic=True)
    rPr = marker._element.get_or_add_rPr()
    highlight = parse_xml(f'<w:highlight {nsdecls("w")} w:val="darkYellow"/>')
    rPr.append(highlight)

    content_run = paragraph.add_run(text)
    _set_font(content_run)
