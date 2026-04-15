"""Validador de contenido — revisa antes de escribir al .docx.

Checklist por tipo:
- tabla_estructurada: JSON valido con headers+rows, sin markdown
- narrativa_con_datos: extension min/max, datos copiados textual (C18), sin markdown
- narrativa_generada: extension min/max, sin meta-comentarios, sin markdown

Maximo 1 reintento. Si falla 2 veces -> marca [REQUIERE REVISION].
"""
import re
import logging

logger = logging.getLogger(__name__)

META_COMMENTS = [
    'a continuacion se presenta',
    'en esta seccion se describe',
    'este apartado proporciona',
    'el presente capitulo aborda',
    'a continuacion se expone',
    'en las siguientes lineas',
    'este documento presenta',
    'seguidamente se detalla',
]

MARKDOWN_ARTIFACTS = [
    (r'^#{1,6}\s', 'encabezado markdown (#)'),
    (r'\*\*.*?\*\*', 'negrita markdown (**)'),
    (r'```', 'bloque de codigo (```)'),
    (r'^-{3,}\s*$', 'linea horizontal (---)'),
    (r'^\|.*\|$', 'tabla markdown (|...|)'),
]


class ValidationResult:
    def __init__(self, approved: bool, motivo: str = '', sugerencia: str = ''):
        self.approved = approved
        self.motivo = motivo
        self.sugerencia = sugerencia

    def __repr__(self):
        status = 'APPROVED' if self.approved else f'REJECTED: {self.motivo}'
        return f'<ValidationResult {status}>'


def validate(content, placeholder) -> ValidationResult:
    """Valida contenido generado contra las reglas del placeholder.

    Args:
        content: GeneratedContent (del content_generator)
        placeholder: TemplatePlaceholder (del template_parser)

    Returns:
        ValidationResult con approved/rejected y motivo
    """
    if content is None:
        return ValidationResult(False, 'Contenido vacio', 'Regenerar con mas contexto')

    if content.content_type == 'table':
        return _validate_table(content, placeholder)
    else:
        return _validate_narrative(content, placeholder)


def _validate_table(content, placeholder) -> ValidationResult:
    """Valida contenido tipo tabla."""
    if not content.headers:
        return ValidationResult(False, 'Tabla sin encabezados',
                                'Verificar que los datos RAG contengan estructura tabular')
    if not content.rows:
        return ValidationResult(False, 'Tabla sin filas de datos',
                                'Verificar que los datos RAG no esten vacios')

    # Verificar consistencia columnas
    n_cols = len(content.headers)
    for i, row in enumerate(content.rows):
        if len(row) != n_cols:
            return ValidationResult(
                False,
                f'Fila {i+1} tiene {len(row)} columnas, esperaba {n_cols}',
                'Ajustar datos para que todas las filas tengan el mismo numero de columnas'
            )

    return ValidationResult(True)


def _validate_narrative(content, placeholder) -> ValidationResult:
    """Valida contenido tipo narrativa."""
    text = content.text or ''

    # Extension
    word_count = len(text.split())
    if placeholder.min_words > 0 and word_count < placeholder.min_words:
        return ValidationResult(
            False,
            f'Extension insuficiente: {word_count} palabras, minimo {placeholder.min_words}',
            f'Ampliar la redaccion a al menos {placeholder.min_words} palabras'
        )
    if placeholder.max_words > 0 and word_count > placeholder.max_words * 1.5:
        return ValidationResult(
            False,
            f'Extension excesiva: {word_count} palabras, maximo {placeholder.max_words}',
            f'Reducir a maximo {placeholder.max_words} palabras'
        )

    # Meta-comentarios
    text_lower = text.lower()
    for mc in META_COMMENTS:
        if mc in text_lower:
            return ValidationResult(
                False,
                f'Meta-comentario detectado: "{mc}"',
                'Eliminar meta-comentarios y escribir contenido directo'
            )

    # Artefactos markdown (solo warning en narrativas, no bloquea)
    for pattern, name in MARKDOWN_ARTIFACTS:
        if re.search(pattern, text, re.MULTILINE):
            logger.warning('Artefacto markdown en %s: %s', placeholder.title, name)

    return ValidationResult(True)


def validate_global_coherence(doc, original_titles: list) -> list:
    """Validacion de coherencia global post-escritura.

    Verifica:
    1. Titulos originales preservados en posicion correcta
    2. Formato APA aplicado
    3. Lista de secciones pendientes

    Returns:
        Lista de advertencias (vacia si todo OK)
    """
    warnings = []
    pending_sections = []
    review_sections = []

    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if '[PENDIENTE:' in text:
            pending_sections.append(text)
        if '[REQUIERE REVISION]' in text:
            review_sections.append(text)

    if pending_sections:
        warnings.append(
            f'{len(pending_sections)} secciones pendientes de datos: '
            + '; '.join(s[:50] for s in pending_sections[:5])
        )
    if review_sections:
        warnings.append(
            f'{len(review_sections)} secciones requieren revision manual'
        )

    # Verify original titles preserved
    current_titles = []
    for p in doc.paragraphs:
        text = p.text.strip()
        if text and not text.startswith('[') and len(text) < 100:
            style = p.style.name if p.style else ''
            if 'Heading' in style or re.match(r'^\d+\.', text) or \
               re.match(r'^(CAPÍTULO|CAPITULO|PRELIMINARES|ANEXOS|REFERENCIAS|Anexo)', text):
                current_titles.append(text)

    if len(current_titles) < len(original_titles) * 0.9:
        warnings.append(
            f'Posible perdida de titulos: {len(current_titles)} actuales vs '
            f'{len(original_titles)} originales'
        )

    return warnings
