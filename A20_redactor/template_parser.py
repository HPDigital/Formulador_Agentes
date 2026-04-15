"""Template Parser — Lee .docx y extrae placeholders con metadatos.

Detecta parrafos con [META:...] y parsea:
- [META: max=X, min=Y, formato=Z]
- [TIPO: tipo_contenido]
- [BUSCAR_EN_MEMORIA:] + lineas - "termino"
"""
import re
import logging
from dataclasses import dataclass, field
from docx import Document

logger = logging.getLogger(__name__)


@dataclass
class TemplatePlaceholder:
    """Un placeholder extraido de la plantilla .docx."""
    paragraph_index: int
    title: str
    title_index: int
    max_words: int = 500
    min_words: int = 100
    formato: str = 'narrativa'
    tipo: str = 'narrativa_generada'
    buscar_en_memoria: list = field(default_factory=list)
    heading_level: int = 0
    raw_text: str = ''
    instruccion_redaccion: str = ''
    tabla_columnas: list = field(default_factory=list)
    tabla_filas_min: int = 0
    punto_critico: str = ''


def detect_heading_level(title: str) -> int:
    """Detecta el nivel de titulo APA segun la numeracion.

    - CAPITULO X, PRELIMINARES, ANEXOS, REFERENCIAS -> Nivel 1
    - 1.1, 2.3 (un punto) -> Nivel 2
    - 1.1.1, 2.3.4 (dos puntos) -> Nivel 3
    - 1.1.1.1 (tres puntos) -> Nivel 4
    - Resto -> 0 (sin nivel detectado)
    """
    t = title.strip()
    if re.match(r'^(CAPÍTULO|CAPITULO|PRELIMINARES|ANEXOS|REFERENCIAS)', t, re.IGNORECASE):
        return 1
    if re.match(r'^\d+\.\d+\.\d+\.\d+', t):
        return 4
    if re.match(r'^\d+\.\d+\.\d+', t):
        return 3
    if re.match(r'^\d+\.\d+', t):
        return 2
    if re.match(r'^Anexo\s+[A-Z]', t):
        return 2
    return 0


def parse_template(docx_path: str) -> tuple:
    """Lee un .docx y extrae todos los placeholders con metadatos.

    Returns:
        (doc, placeholders) — Document object y lista de TemplatePlaceholder
    """
    doc = Document(docx_path)
    placeholders = []
    current_title = None
    current_title_idx = 0

    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if not text:
            continue

        if text.startswith('[META:'):
            meta = _parse_meta_block(text)
            level = detect_heading_level(current_title or '')
            placeholders.append(TemplatePlaceholder(
                paragraph_index=i,
                title=current_title or f'Seccion_{i}',
                title_index=current_title_idx,
                max_words=int(meta.get('max', 500)),
                min_words=int(meta.get('min', 100)),
                formato=meta.get('formato', 'narrativa'),
                tipo=meta.get('tipo', 'narrativa_generada'),
                buscar_en_memoria=meta.get('buscar', []),
                heading_level=level,
                raw_text=text,
                instruccion_redaccion=meta.get('instruccion_redaccion', ''),
                tabla_columnas=meta.get('tabla_columnas', []),
                tabla_filas_min=meta.get('tabla_filas_min', 0),
                punto_critico=meta.get('punto_critico', ''),
            ))
        else:
            current_title = text
            current_title_idx = i

    logger.info('Template parsed: %d placeholders from %s', len(placeholders), docx_path)
    return doc, placeholders


def _parse_meta_block(text: str) -> dict:
    """Parsea un bloque de metadatos de la plantilla.

    Reconoce estos tags en el texto:
    - [META: max=X, min=Y, formato=Z]
    - [TIPO: tipo_contenido]
    - [RAG_ETAPA_1_FILTRO: termino1 | termino2]
    - [RAG_ETAPA_2_SELECCION: campo1 | campo2]
    - [INSTRUCCION_REDACCION: texto libre]
    - [TABLA_COLUMNAS: col1 | col2]
    - [TABLA_FILAS_MIN: N]
    - [BUSCAR_EN_MEMORIA:] + lineas - "termino"
    - [PUNTO_CRITICO: ...]
    """
    meta = {}
    for line in text.split('\n'):
        line = line.strip()
        if line.startswith('[META:'):
            inner = line.replace('[META:', '').replace(']', '').strip()
            for part in inner.split(','):
                if '=' in part:
                    k, v = part.strip().split('=', 1)
                    meta[k.strip()] = v.strip()
        elif line.startswith('[TIPO:'):
            meta['tipo'] = line.replace('[TIPO:', '').replace(']', '').strip()
        elif line.startswith('[RAG_ETAPA_1_FILTRO:'):
            raw = line.replace('[RAG_ETAPA_1_FILTRO:', '').rstrip(']').strip()
            terms = [t.strip() for t in raw.split('|') if t.strip()]
            meta.setdefault('buscar', []).extend(terms)
        elif line.startswith('[RAG_ETAPA_2_SELECCION:'):
            raw = line.replace('[RAG_ETAPA_2_SELECCION:', '').rstrip(']').strip()
            terms = [t.strip() for t in raw.split('|') if t.strip()]
            meta.setdefault('buscar', []).extend(terms)
        elif line.startswith('[INSTRUCCION_REDACCION:'):
            raw = line.replace('[INSTRUCCION_REDACCION:', '').rstrip(']').strip()
            meta['instruccion_redaccion'] = raw
        elif line.startswith('[TABLA_COLUMNAS:'):
            raw = line.replace('[TABLA_COLUMNAS:', '').rstrip(']').strip()
            meta['tabla_columnas'] = [c.strip() for c in raw.split('|') if c.strip()]
        elif line.startswith('[TABLA_FILAS_MIN:'):
            raw = line.replace('[TABLA_FILAS_MIN:', '').rstrip(']').strip()
            try:
                meta['tabla_filas_min'] = int(raw)
            except ValueError:
                pass
        elif line.startswith('[PUNTO_CRITICO:'):
            raw = line.replace('[PUNTO_CRITICO:', '').rstrip(']').strip()
            meta['punto_critico'] = raw
        elif line.startswith('- "') or line.startswith('- \\"'):
            term = line.lstrip('- ').strip().strip('"').strip('\\"')
            if '\u2192' in term:
                term = term.split('\u2192')[0].strip().rstrip('"')
            elif '"' in term:
                term = term.split('"')[0].strip()
            if term:
                meta.setdefault('buscar', []).append(term)
    return meta
