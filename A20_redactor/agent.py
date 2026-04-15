"""Agente A13: Redactor v2 — Coordinador de generacion de documento Word.

Flujo:
1. Recibe ruta de plantilla del orquestador
2. template_parser lee .docx y extrae placeholders
3. Para cada placeholder: RAG 2 capas -> content_generator -> validator
4. docx_writer escribe al documento con formato APA 7
5. validator hace pasada final de coherencia global

Principios:
- P1: Toda busqueda de datos via RAG 2 capas (discover_agents + retrieve_data)
- P2: Plantilla proporcionada por el orquestador (no decide por si mismo)
- P3: Formato APA 7ma edicion
- P4: Respetar estructura de titulos de la plantilla
"""
import json
import logging
import time
from pathlib import Path

from canonical_keys import K
from ai_service import get_ai_service
from template_parser import parse_template
from content_generator import ContentGenerator, GeneratedContent
from docx_writer import (
    setup_page, reset_table_counter, write_heading,
    write_narrative, write_table, write_pending, write_needs_review,
    apply_custom_format,
)
from validator import validate, validate_global_coherence

logger = logging.getLogger(__name__)


class AgentRedactor:
    """Agente A13: genera documento Word llenando plantilla .docx via RAG 2 capas."""

    AGENT_ID = 'A20'
    AGENT_NAME = 'Redactor'
    PRODUCES = K.ALL_KEYS
    REQUIRES = K.REQUIRES
    USES_LLM = True

    def __init__(self, store):
        self.store = store
        self.ai = get_ai_service()
        self.generator = ContentGenerator(self.ai)

    # ── Interface methods ──

    def save_results(self, project_id, result):
        return 0  # Redactor produces document, not canonical data

    def _resolve_inputs(self, project_id):
        if not K.REQUIRES_SEMANTIC:
            return {}, []
        return self.store.resolve_semantic(project_id, K.REQUIRES_SEMANTIC)

    def get_questions(self):
        return [
            {'field_key': 'template_path', 'label': 'Ruta a la plantilla .docx',
             'field_type': 'text', 'required': True,
             'help_text': 'Proporcionada por el orquestador'},
            {'field_key': 'output_path', 'label': 'Ruta del documento de salida',
             'field_type': 'text', 'required': False},
            {'field_key': 'sections_filter', 'label': 'Filtrar secciones (opcional)',
             'field_type': 'text', 'required': False},
        ]

    def validate(self, canonical_data):
        return []

    def is_ready(self, project_id):
        return True

    def get_missing_requirements(self, project_id):
        return []

    # ── RAG 2 capas: busqueda de datos para cada placeholder ──

    def _search_rag_for_placeholder(self, project_id, placeholder):
        """Busca datos via RAG 2 capas usando [BUSCAR_EN_MEMORIA].

        Nivel 1 (Agent Discovery): discover_agents(query) encuentra
        QUE agente tiene la informacion, leyendo agent_description
        y agent_role_tags.

        Nivel 2 (Data Retrieval): retrieve_data(filename) extrae
        datos especificos con narrative_hint y tag.

        Fallback: search_by_text busca en canonical (v1 y v2).
        """
        context_parts = []
        seen_keys = set()

        # Enriquecer terminos de busqueda segun tipo de seccion
        search_terms = list(placeholder.buscar_en_memoria)
        title_lower = placeholder.title.lower()
        if 'indicadores' in title_lower:
            search_terms.extend([
                'indicador objetivo general',
                'indicador objetivo especifico',
                'indicador resultado',
                'linea base meta',
                'fuente verificacion',
            ])

        for term in search_terms:
            # Nivel 1+2: Busqueda semantica en memoria de agentes
            result = self.store.search_memory_semantic(project_id, term)
            if result and result.get('narrative_summary'):
                agent_name = result.get('agent_name', 'upstream')
                key = f"{agent_name}:{result.get('placeholder', '')}"
                if key not in seen_keys:
                    seen_keys.add(key)
                    context_parts.append(
                        f'[Fuente: {agent_name}]\n{result["narrative_summary"]}'
                    )
                for item in result.get('data_items', []):
                    val = item.get('valor', '')
                    desc = item.get('descripcion', '')
                    if val and desc:
                        val_str = json.dumps(val, ensure_ascii=False, indent=2) \
                            if isinstance(val, (list, dict)) else str(val)
                        if len(val_str) < 1000:
                            context_parts.append(f'{desc}: {val_str}')
            else:
                # Fallback por termino: busqueda textual en canonical
                results = self.store.search_by_text(project_id, term)
                for sr in results[:3]:
                    clave = sr.get('clave', '')
                    if clave in seen_keys:
                        continue
                    seen_keys.add(clave)
                    val = sr.get('valor', '')
                    desc = sr.get('descripcion', '')
                    if val:
                        val_str = json.dumps(val, ensure_ascii=False, indent=2) \
                            if isinstance(val, (list, dict)) else str(val)
                        if len(val_str) < 1500:
                            label = desc if desc and desc != clave else clave
                            context_parts.append(f'{label}: {val_str}')

        # Fallback final: busqueda por titulo si nada encontrado
        if not context_parts:
            results = self.store.search_by_text(project_id, placeholder.title)
            for sr in results[:5]:
                val = sr.get('valor', '')
                desc = sr.get('descripcion', '')
                if val:
                    context_parts.append(f'{desc}: {str(val)[:300]}')

        return '\n\n'.join(context_parts)

    # ── Execute principal ──

    def execute(self, project_id, user_inputs=None):
        """Ejecuta: lee plantilla -> RAG 2 capas -> genera -> valida -> escribe .docx."""
        start_time = time.time()
        user_inputs = user_inputs or {}
        errors = []
        warnings = []
        total_tokens = 0

        # P2: Plantilla del orquestador — escalar si no la recibe
        template_path = user_inputs.get('template_path', '')
        if not template_path or not Path(template_path).exists():
            return {
                'success': False, 'canonical_data': {}, 'document': {},
                'errors': [{
                    'type': 'RAG_FAIL_TOTAL',
                    'agent_id': self.AGENT_ID,
                    'dato_buscado': 'ruta de la plantilla .docx asignada por el orquestador',
                    'datos_disponibles': list(user_inputs.keys()),
                    'accion_sugerida': 'solicitar al orquestador la plantilla del programa',
                }],
                'warnings': [], 'tokens_used': 0,
                'latency_ms': int((time.time() - start_time) * 1000),
            }

        # 1. Parse template
        doc, placeholders = parse_template(template_path)
        logger.info('Placeholders: %d', len(placeholders))

        # P4: Capturar titulos originales para verificacion posterior
        original_titles = [p.text.strip() for p in doc.paragraphs
                          if p.text.strip() and not p.text.strip().startswith('[META:')]

        # Detectar instrucciones de formato: usuario > plantilla > APA 7 default
        format_instructions = user_inputs.get('format_instructions', '')
        if not format_instructions:
            # Buscar en los primeros parrafos de la plantilla
            for p in doc.paragraphs[:10]:
                text = p.text.strip().lower()
                if any(kw in text for kw in ['arial', 'margenes', 'márgenes', 'espacio simple',
                                              'a un espacio', 'letra 10', 'letra 11', 'letra 12']):
                    format_instructions = p.text.strip()
                    break

        # Aplicar formato: personalizado si hay instrucciones, APA 7 si no
        if format_instructions:
            apply_custom_format(format_instructions)
            logger.info('Formato personalizado detectado: %s', format_instructions[:80])

        setup_page(doc)
        reset_table_counter()

        # P4: Aplicar estilos APA a TODOS los titulos de la plantilla
        from template_parser import detect_heading_level
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text or text.startswith('[META:'):
                continue
            level = detect_heading_level(text)
            if level > 0:
                write_heading(doc, p, text, level)

        # Filter sections if requested
        sections_filter = user_inputs.get('sections_filter', '')
        if sections_filter:
            keywords = [k.strip().lower() for k in sections_filter.split(',')]
            placeholders = [p for p in placeholders
                           if any(kw in p.title.lower() for kw in keywords)]

        # 2. Process each placeholder in REVERSE order to prevent index displacement
        #    When we insert paragraphs after a placeholder, it shifts all subsequent
        #    paragraph indices. Processing bottom-up avoids this problem.
        sections_generated = []
        sections_skipped = []

        for i, ph in enumerate(reversed(placeholders)):
            i = len(placeholders) - 1 - i  # original index for logging
            logger.info('[%d/%d] %s (%s)', i + 1, len(placeholders), ph.title, ph.tipo)

            # 2a. RAG 2 capas
            context = self._search_rag_for_placeholder(project_id, ph)

            if not context.strip():
                write_pending(doc, doc.paragraphs[ph.paragraph_index],
                             f'Sin datos en memoria para: {ph.title}')
                sections_skipped.append(ph.title)
                continue

            # 2b. Generate content (3 channels)
            content = self.generator.generate(ph, context, project_id, format_instructions)

            # Retry si extension insuficiente (solo narrativas)
            if (content.content_type == 'narrative'
                    and content.text
                    and ph.min_words > 0
                    and len(content.text.split()) < ph.min_words):
                try:
                    current_text = content.text
                    min_words = ph.min_words
                    retry_prompt = (
                        f'Amplia la siguiente seccion a {min_words} palabras minimo, '
                        f'manteniendo los datos textuales sin modificarlos:\n\n'
                        f'{current_text}'
                    )
                    extended = self.ai.generate(
                        [{'role': 'user', 'content': retry_prompt}],
                        max_tokens=4000, temperature=0.3
                    )
                    if extended.success and extended.content:
                        content.text = extended.content
                    else:
                        logger.warning('Extension retry failed for section: %s', ph.title)
                except Exception as e:
                    logger.warning('Extension retry failed: %s', e)

            # 2c. Validate
            result = validate(content, ph)

            if not result.approved:
                # Retry once with feedback
                if content.content_type == 'narrative' and content.text:
                    content = self.generator.regenerate_with_feedback(
                        ph, context, content,
                        f'{result.motivo}. {result.sugerencia}'
                    )
                    result = validate(content, ph)

                if not result.approved:
                    # Write with review marker
                    if content.text:
                        write_needs_review(doc, doc.paragraphs[ph.paragraph_index],
                                          content.text)
                    else:
                        write_pending(doc, doc.paragraphs[ph.paragraph_index],
                                     result.motivo)
                    warnings.append(f'{ph.title}: {result.motivo}')
                    sections_generated.append(ph.title)
                    total_tokens += content.tokens_used
                    continue

            # 2d. Write to document
            para = doc.paragraphs[ph.paragraph_index]
            if content.content_type == 'table' and content.headers:
                write_table(doc, para, ph.title, content.headers, content.rows)
            elif content.text:
                write_narrative(doc, para, content.text)
            else:
                write_pending(doc, para, 'Contenido generado vacio')
                sections_skipped.append(ph.title)
                continue

            sections_generated.append(ph.title)
            total_tokens += content.tokens_used

        # 2e. Limpiar placeholders [META:...] residuales y texto instruccional
        _INSTRUCCIONAL_MARKERS = [
            '[META:', '[TIPO:', '[RAG_ETAPA', '[INSTRUCCION_REDACCION',
            '[TABLA_COLUMNAS', '[TABLA_FILAS_MIN', '[PUNTO_CRITICO',
            '[BUSCAR_EN_MEMORIA', 'Plantilla con RAG',
            'Instrucciones: Cada seccion incluye bloques META',
        ]
        _INSTRUCCIONAL_CONTAINS = [
            'Max 3.5 paginas', 'espacio simple',
            'Formato: mes 1', 'Sin fechas especificas',
            'Repetir esta tabla', 'Max 10 acciones',
            'Seccion legal estandar', 'Firmar electronicamente',
            'Cumplimentar formato de presupuesto',
            'Plantilla con RAG Semantico',
        ]
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text:
                continue
            # Eliminar párrafos META residuales y texto instruccional de la plantilla
            is_meta = any(text.startswith(marker) for marker in _INSTRUCCIONAL_MARKERS)
            is_instruccional = any(phrase in text for phrase in _INSTRUCCIONAL_CONTAINS)
            if is_meta or is_instruccional:
                for run in p.runs:
                    run.text = ''
                # Ocultar el párrafo (font size 1, sin espacio)
                from docx.shared import Pt as _Pt
                if p.runs:
                    p.runs[0].font.size = _Pt(1)
                p.paragraph_format.space_before = _Pt(0)
                p.paragraph_format.space_after = _Pt(0)

        # 2f. Limpiar tablas residuales de la plantilla que tienen placeholders [extraer]
        _placeholder_patterns = ['[extraer', '[completar', '[nombre ong', '[titulo',
                                  '[pais', '[texto', '[IOV', '[FdV', '[meta ', '[fuente',
                                  '[cargo', '[firma', '[monto', '[sector']
        tables_to_remove = []
        for idx, table in enumerate(doc.tables):
            placeholder_cells = 0
            total_cells = 0
            for row in table.rows:
                for cell in row.cells:
                    total_cells += 1
                    cell_text = cell.text.strip().lower()
                    if any(pat.lower() in cell_text for pat in _placeholder_patterns):
                        placeholder_cells += 1
            # Si más del 30% de celdas son placeholders, marcar para eliminación
            if total_cells > 0 and placeholder_cells / total_cells > 0.3:
                tables_to_remove.append(idx)

        # Eliminar tablas con placeholders (en orden inverso para no desplazar índices)
        for idx in reversed(tables_to_remove):
            table = doc.tables[idx]
            tbl = table._tbl
            tbl.getparent().remove(tbl)
            warnings.append(f'Tabla residual {idx+1} eliminada (placeholders de plantilla)')

        # 3. Global coherence validation
        global_warnings = validate_global_coherence(doc, original_titles)
        warnings.extend(global_warnings)

        # 4. Save document
        output_path = user_inputs.get('output_path', '')
        if not output_path:
            output_dir = Path(__file__).resolve().parent.parent / 'test_run'
            output_dir.mkdir(exist_ok=True)
            output_path = str(output_dir / f'documento_{project_id}.docx')

        doc.save(output_path)
        logger.info('Document saved: %s', output_path)

        total_ms = int((time.time() - start_time) * 1000)
        from datetime import datetime

        # Calcular confidence global del documento
        total_ph = len(placeholders) if placeholders else 1
        confidence = len(sections_generated) / total_ph
        status = 'COMPLETE' if not sections_skipped else 'PARTIAL'

        return {
            'success': len(sections_generated) > 0,
            'canonical_data': {},
            'document': {
                'output_path': output_path,
                'template_used': template_path,
                'total_placeholders': total_ph,
                'sections_generated': sections_generated,
                'sections_skipped': sections_skipped,
            },
            'errors': errors,
            'warnings': warnings,
            'tokens_used': total_tokens,
            'latency_ms': total_ms,
            'sections_count': len(sections_generated),
            # Protocolo de entrega al orquestador
            'SECTION_COMPLETE': {
                'agent_id': self.AGENT_ID,
                'seccion': 'documento_completo',
                'status': status,
                'confidence': round(confidence, 2),
                'advertencias': warnings,
                'timestamp': datetime.now().isoformat(),
            },
        }
