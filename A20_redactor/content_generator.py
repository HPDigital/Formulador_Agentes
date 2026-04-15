"""Generador de contenido — 3 canales segun tipo de placeholder.

Canal 1 (tabla_estructurada): Python puro, datos de memoria -> JSON -> tabla Word
Canal 2 (narrativa_con_datos): LLM + datos textuales inyectados (C18)
Canal 3 (narrativa_generada): LLM libre con contexto RAG
"""
import json
import re
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class GeneratedContent:
    """Resultado de la generacion de contenido.

    Cumple protocolo de skills: retorna status + confidence para que
    el agente padre (agent.py) decida si graba y si valida.
    """
    content_type: str = 'narrative'  # 'table' | 'narrative'
    text: str = ''                   # para narrativas
    headers: list = field(default_factory=list)  # para tablas
    rows: list = field(default_factory=list)      # para tablas
    note: str = ''                   # nota debajo de tabla
    tokens_used: int = 0
    source: str = 'memory_direct'    # 'memory_direct' | 'llm_generated'
    status: str = 'SUCCESS'          # 'SUCCESS' | 'RAG_MISS' | 'INPUT_INSUFFICIENT'
    confidence: float = 0.0          # 0.0-1.0 segun tabla de confianza del skill


SYSTEM_PROMPT_NARRATIVA = """\
Eres un consultor senior en PCM con 20+ anios de experiencia redactando \
documentos de proyectos de cooperacion internacional.

REGLAS:
- C18: Copiar datos canonicos TEXTUALMENTE. Nunca parafrasear.
- Tono academico profesional, claro y conciso.
- Espanol con tildes correctas.
- Sin artefactos markdown (no **, ##, ```, ---). Texto limpio para Word.
- Sin meta-comentarios ("A continuacion se presenta...", "Este apartado...").
- Parrafos con transiciones fluidas, densos y sin relleno.
- Numeros 1-9 con palabras, >= 10 con cifras.
- Respetar estrictamente los limites de extension indicados (min/max palabras).
"""


class ContentGenerator:
    """Genera contenido por 3 canales segun el tipo de placeholder."""

    def __init__(self, ai_service):
        self.ai = ai_service

    def generate(self, placeholder, rag_context: str, project_id: str = '',
                 format_instructions: str = '') -> GeneratedContent:
        """Genera contenido segun el tipo del placeholder.

        Args:
            placeholder: TemplatePlaceholder con tipo y restricciones
            rag_context: Datos encontrados por RAG 2 capas
            project_id: ID del proyecto (para logging)
            format_instructions: Instrucciones de formato de la convocatoria

        Returns:
            GeneratedContent con el resultado
        """
        if placeholder.tipo == 'tabla_estructurada':
            return self._canal_tabla(placeholder, rag_context)
        elif placeholder.tipo == 'narrativa_con_datos':
            return self._canal_narrativa_datos(placeholder, rag_context, format_instructions)
        else:
            return self._canal_narrativa_libre(placeholder, rag_context, format_instructions)

    # ── Canal 1: Tablas (Python directo o LLM híbrido) ──

    # Tablas que necesitan LLM para estructurar datos correctamente
    _COMPLEX_TABLE_KEYWORDS = [
        'marco logico', 'logframe', 'marco lógico',
        'plan de accion', 'gantt', 'cronograma', 'duracion',
        'experiencia', 'acciones similares',
        'indicadores previstos',
        'informacion general', 'info general',
        'declaracion', 'declaración',
        'mandato', 'co-solicitante',
        'verificacion', 'checklist',
    ]

    def _is_complex_table(self, placeholder) -> bool:
        """Detecta si la tabla requiere canal híbrido (LLM).

        Todas las tablas del formulario A.1 necesitan LLM porque
        requieren seleccionar y estructurar datos específicos de
        entre cientos de claves canónicas disponibles.
        """
        title_lower = placeholder.title.lower()
        # Si tiene más de 2 columnas definidas en la plantilla, necesita LLM
        ph_cols = getattr(placeholder, 'tabla_columnas', [])
        if len(ph_cols) > 2:
            return True
        return any(kw in title_lower for kw in self._COMPLEX_TABLE_KEYWORDS)

    def _canal_tabla(self, placeholder, rag_context: str) -> GeneratedContent:
        """Construye tabla desde memoria. Usa LLM para tablas complejas."""
        if not rag_context.strip():
            return GeneratedContent(content_type='table', source='memory_direct',
                                    status='INPUT_INSUFFICIENT', confidence=0.0)

        # Tablas complejas (Gantt, Marco Lógico, Experiencia): canal híbrido con LLM
        if self._is_complex_table(placeholder):
            return self._canal_tabla_hibrida(placeholder, rag_context)

        # Tablas simples: key-value desde datos RAG
        headers, rows = self._extract_table_data(rag_context)

        if not headers:
            headers, rows = self._context_to_key_value_table(rag_context)

        # Usar columnas de la plantilla si están definidas
        ph_cols = getattr(placeholder, 'tabla_columnas', [])
        if ph_cols and (not headers or headers == ['Campo', 'Valor']):
            if len(ph_cols) == 2:
                # Key-value: filtrar y limitar filas
                headers = ph_cols
            else:
                # Multi-columna: necesita LLM
                return self._canal_tabla_hibrida(placeholder, rag_context)

        # Limitar filas para evitar tablas desbordadas
        max_rows = getattr(placeholder, 'tabla_filas_min', 0)
        if max_rows == 0:
            max_rows = 30  # default razonable
        if len(rows) > max_rows * 2:
            rows = rows[:max_rows]

        confidence = 0.90 if rows else 0.0
        status = 'SUCCESS' if rows else 'INPUT_INSUFFICIENT'

        return GeneratedContent(
            content_type='table',
            headers=headers,
            rows=rows,
            tokens_used=0,
            source='memory_direct',
            status=status,
            confidence=confidence,
        )

    def _canal_tabla_hibrida(self, placeholder, rag_context: str) -> GeneratedContent:
        """Canal híbrido: LLM estructura datos RAG en formato de tabla específico.

        Manejo especializado por tipo de tabla para evitar placeholders
        y garantizar que los datos canónicos se inyecten correctamente.
        """
        ph_cols = getattr(placeholder, 'tabla_columnas', ['Campo', 'Valor'])
        min_filas = getattr(placeholder, 'tabla_filas_min', 3)
        title_lower = placeholder.title.lower()

        # Instruccion especializada segun tipo de tabla
        tipo_especifico = ''
        if 'marco logico' in title_lower or 'logframe' in title_lower:
            tipo_especifico = (
                'TIPO: MARCO LOGICO (Logframe)\n'
                'Columnas obligatorias: Logica de intervencion | Indicadores verificables | Fuentes de verificacion | Supuestos\n'
                'Filas obligatorias: 1 fila para OG, 1 para OE, 1 fila por cada Resultado (R1, R2, R3...)\n'
                'EXTRAER de los datos: ORA_OG, ORA_OE, ORA_R1-R5 para logica; ORA_OG_IOV, ORA_OE_IOV, ORA_R1_IOV-R5_IOV para indicadores; '
                'ORA_OG_FDV, ORA_OE_FDV, ORA_R1_FDV-R5_FDV para fuentes; ORA_SUPUESTOS_OE, ORA_SUPUESTOS_R para supuestos.\n'
                'Copiar TEXTUALMENTE los valores encontrados en los datos.\n'
            )
            ph_cols = ['Logica de intervencion', 'Indicadores verificables', 'Fuentes de verificacion', 'Supuestos']
        elif 'gantt' in title_lower or 'plan de accion' in title_lower or 'duracion' in title_lower:
            tipo_especifico = (
                'TIPO: CRONOGRAMA GANTT\n'
                'FORMATO OBLIGATORIO DE LA TABLA — exactamente 6 columnas:\n'
                '| Actividad | S1 (M1-6) | S2 (M7-12) | S3 (M13-18) | S4 (M19-24) | Responsable |\n'
                '| --- | --- | --- | --- | --- | --- |\n'
                'En cada celda de semestre poner X si la actividad se ejecuta en ese periodo, dejar vacio si no.\n'
                'EXTRAER actividades y periodos de ORA_ACT_1_1, ORA_ACT_1_2, etc. y ORA_CRONOGRAMA.\n'
                'Ejemplo de fila correcta:\n'
                '| A1.1: Estudios topograficos | X | | | | INPADE |\n'
                'NUNCA uses otro formato. SIEMPRE 6 columnas con | separador.\n'
            )
            ph_cols = ['Actividad', 'S1 (M1-6)', 'S2 (M7-12)', 'S3 (M13-18)', 'S4 (M19-24)', 'Responsable']
        elif 'experiencia' in title_lower:
            tipo_especifico = (
                'TIPO: FICHA DE EXPERIENCIA\n'
                'Generar ficha con datos reales de la ONG.\n'
                'EXTRAER de: ONG_001 (nombre), ONG_017 (experiencia), ONG_016 (ambito).\n'
            )
        elif 'indicadores' in title_lower:
            tipo_especifico = (
                'TIPO: TABLA DE INDICADORES\n'
                'EXTRAER indicadores de: ORA_OG_IOV, ORA_OE_IOV, ORA_R1_IOV, ORA_R2_IOV, etc.\n'
                'Las metas deben ser numeros concretos extraidos de los datos, no placeholders.\n'
                'Las fuentes de verificacion de: ORA_OG_FDV, ORA_OE_FDV, ORA_R1_FDV, etc.\n'
            )
        elif 'verificacion' in title_lower or 'checklist' in title_lower:
            tipo_especifico = (
                'TIPO: LISTA DE VERIFICACION\n'
                'Columnas: Criterio | Si | No | N/A\n'
                'IMPORTANTE: En cada fila, poner "X" en la columna Si, No, o N/A segun corresponda.\n'
                'El proyecto CUMPLE (marcar Si):\n'
                '- Instrucciones de sintesis seguidas\n'
                '- Declaracion del solicitante cumplimentada y firmada\n'
                '- Propuesta escrita en espanol\n'
                '- Solicitante cumple criterios de elegibilidad\n'
                '- Proyecto se ejecuta en America Latina y Caribe\n'
                '- Duracion >= 18 meses (minimo permitido)\n'
                '- Contribucion solicitada <= EUR 250,000 (maximo permitido)\n'
                '- Porcentaje UE <= 95% (maximo permitido)\n'
                '- Presupuesto adjunto en formato solicitado\n'
                '- Marco logico cumplimentado\n'
                '- Lista de verificacion y declaracion enviadas\n'
            )
            ph_cols = ['Criterio', 'Si', 'No', 'N/A']
        elif 'declaracion' in title_lower:
            tipo_especifico = (
                'TIPO: DECLARACION DEL SOLICITANTE\n'
                'EXTRAER datos de: ONG_001 (nombre org), ONG_004 (forma juridica), '
                'ONG_006 (registro legal), ONG_007 (direccion), ONG_020 (representante), '
                'ONG_021 (cargo representante).\n'
            )
        elif 'informacion general' in title_lower or 'info general' in title_lower:
            tipo_especifico = (
                'TIPO: INFORMACION GENERAL DEL PROYECTO\n'
                'EXTRAER estos datos especificos:\n'
                '- Titulo: de PROY_001\n'
                '- Convocatoria: de CONV_001\n'
                '- Ubicacion: de DEL_001 + DEL_002 + DEL_004 + DEL_005\n'
                '- Objetivo General: de ORA_OG u OBJ_OG\n'
                '- Objetivo Especifico: de ORA_OE\n'
                '- Resultados: de ORA_R1, ORA_R2, ORA_R3\n'
                '- Beneficiarios directos: de DEL_008\n'
                '- Beneficiarios indirectos: de DEL_009\n'
                '- Duracion: de PROY_004 o CONV_012\n'
                '- Importe solicitado: de PROY_003\n'
                '- Cofinanciacion UE: de CONV_009\n'
                '- Solicitante: de ONG_001\n'
                '- Representante: de ONG_020 + ONG_021\n'
                '- Direccion: de ONG_007\n'
                '- Telefono: de ONG_010\n'
                '- Email: de ONG_011\n'
            )

        cols_str = ' | '.join(ph_cols)
        prompt = (
            f'SECCION: {placeholder.title}\n\n'
            f'{tipo_especifico}\n'
            f'Genera una tabla con estas columnas: {cols_str}\n'
            f'Minimo {min_filas} filas de datos.\n\n'
            f'DATOS DISPONIBLES DEL PROYECTO:\n\n'
            f'{rag_context}\n\n'
            f'REGLAS ESTRICTAS:\n'
            f'- PROHIBIDO usar placeholders como [extraer], [completar], [nombre], [texto], [IOV del OG]\n'
            f'- Cada celda debe tener contenido CONCRETO extraido de los DATOS DISPONIBLES\n'
            f'- Si un dato especifico no aparece en los datos, escribir "No disponible"\n'
            f'- Copiar datos TEXTUALMENTE de los DATOS DISPONIBLES (regla C18)\n'
            f'- Responde SOLO con la tabla markdown, nada mas:\n'
            f'| {cols_str} |\n'
            f'|{" --- |" * len(ph_cols)}\n'
            f'| dato1 | dato2 |...\n'
        )

        result = self.ai.generate(
            [{'role': 'system', 'content': (
                'Eres un experto en formulacion de proyectos de cooperacion internacional. '
                'Tu tarea es generar tablas con datos REALES del proyecto. '
                'REGLA ABSOLUTA: Nunca escribas corchetes [] en las celdas. '
                'Nunca escribas [extraer], [completar], [nombre], [IOV], [FdV], [texto]. '
                'Si encuentras el dato en los DATOS DISPONIBLES, copialo textualmente. '
                'Si NO lo encuentras, escribe "No disponible". '
                'Jamas inventes datos que no esten en los DATOS DISPONIBLES.'
            )},
             {'role': 'user', 'content': prompt}],
            max_tokens=4000, temperature=0.1,
        )

        if not result.success:
            logger.error('LLM error in canal_tabla_hibrida: %s', result.error)
            return GeneratedContent(content_type='table', source='llm_generated',
                                    status='RAG_MISS', confidence=0.0)

        # Parsear tabla markdown de la respuesta LLM
        headers, rows = self._extract_table_data(result.content)
        total_tokens = result.tokens_in + result.tokens_out

        # Post-procesamiento: eliminar filas/celdas con placeholders residuales
        if rows:
            clean_rows = []
            for row in rows:
                clean_row = []
                for cell in row:
                    if '[' in cell and ']' in cell:
                        cell = 'No disponible'
                    clean_row.append(cell)
                clean_rows.append(clean_row)
            rows = clean_rows

        # Forzar ajuste de columnas si el LLM genero cantidad incorrecta
        expected_cols = len(ph_cols)
        if rows and len(rows[0]) != expected_cols:
            logger.warning('Tabla hibrida: %d cols generadas, %d esperadas. Ajustando.',
                          len(rows[0]) if rows else 0, expected_cols)
            adjusted_rows = []
            for row in rows:
                if len(row) < expected_cols:
                    row = row + [''] * (expected_cols - len(row))
                elif len(row) > expected_cols:
                    row = row[:expected_cols]
                adjusted_rows.append(row)
            rows = adjusted_rows
            headers = ph_cols

        if not headers:
            headers = ph_cols
            _, rows = self._context_to_key_value_table(rag_context)
            if len(rows) > min_filas * 3:
                rows = rows[:min_filas * 2]

        return GeneratedContent(
            content_type='table',
            headers=headers,
            rows=rows,
            tokens_used=total_tokens,
            source='llm_generated',
            status='SUCCESS' if rows else 'INPUT_INSUFFICIENT',
            confidence=0.85 if rows else 0.0,
        )

    def _extract_table_data(self, context: str) -> tuple:
        """Extrae headers y rows de datos JSON o texto tabular."""
        # Try JSON parsing
        try:
            json_match = re.search(r'\[[\s\S]*?\]', context)
            if json_match:
                data = json.loads(json_match.group(0))
                if isinstance(data, list) and data and isinstance(data[0], dict):
                    headers = list(data[0].keys())
                    rows = [[str(item.get(h, '')) for h in headers] for item in data]
                    return headers, rows
        except (json.JSONDecodeError, IndexError):
            pass

        # Try dict parsing
        try:
            json_match = re.search(r'\{[\s\S]*?\}', context)
            if json_match:
                data = json.loads(json_match.group(0))
                if isinstance(data, dict) and not any(isinstance(v, dict) for v in data.values()):
                    headers = list(data.keys())
                    rows = [[str(v) for v in data.values()]]
                    return headers, rows
        except (json.JSONDecodeError, IndexError):
            pass

        # Try markdown table (| col | col |)
        lines = [l.strip() for l in context.split('\n') if '|' in l and not l.strip().startswith('|---')]
        if len(lines) >= 2:
            headers = [c.strip() for c in lines[0].split('|') if c.strip()]
            rows = []
            for line in lines[1:]:
                if line.startswith('|---') or line.startswith('| ---'):
                    continue
                row = [c.strip() for c in line.split('|') if c.strip()]
                if row:
                    rows.append(row)
            if headers and rows:
                return headers, rows

        return [], []

    def _context_to_key_value_table(self, context: str) -> tuple:
        """Convierte contexto narrativo en tabla campo-valor."""
        headers = ['Campo', 'Valor']
        rows = []
        for line in context.split('\n'):
            line = line.strip()
            if ':' in line and len(line) < 200:
                parts = line.split(':', 1)
                key = parts[0].strip().strip('-').strip()
                val = parts[1].strip()
                if key and val and not key.startswith('[') and not key.startswith('{'):
                    rows.append([key, val])
        return headers, rows

    # ── Canal 2: Narrativa con datos (LLM + C18) ──

    def _canal_narrativa_datos(self, placeholder, rag_context: str,
                               format_instructions: str = '') -> GeneratedContent:
        """LLM redacta integrando datos textuales (copia textual C18)."""
        if not rag_context.strip():
            return GeneratedContent(content_type='narrative', source='llm_generated',
                                    status='INPUT_INSUFFICIENT', confidence=0.0)

        instruccion = ''
        if hasattr(placeholder, 'instruccion_redaccion') and placeholder.instruccion_redaccion:
            instruccion = f'\nINSTRUCCION ESPECIFICA DE LA CONVOCATORIA:\n{placeholder.instruccion_redaccion}\n\n'

        # Enriquecimiento por tipo de seccion
        title_lower = placeholder.title.lower()
        if 'indicadores' in title_lower:
            instruccion += (
                '\nESTRUCTURA OBLIGATORIA PARA INDICADORES:\n'
                'Presentar los indicadores del proyecto en esta jerarquia:\n'
                '1. INDICADOR DE IMPACTO (Objetivo General - ORA_OG_IOV): mide el cambio de largo plazo.\n'
                '2. INDICADOR DE RESULTADO (Objetivo Especifico - ORA_OE_IOV): mide el logro del OE.\n'
                '3. INDICADORES POR RESULTADO ESPERADO (ORA_R1_IOV, ORA_R2_IOV, etc.): '
                'mide el avance de cada resultado al interior de cada objetivo especifico.\n'
                '4. Para cada indicador incluir: linea base, meta, fuente de verificacion.\n\n'
                'METODOLOGIA DE MEDICION OBLIGATORIA:\n'
                'Explicar que cada indicador se medira mediante la comparacion entre una medicion '
                'de linea base (antes de la implementacion del proyecto) y una medicion final '
                '(despues de la implementacion del proyecto). La diferencia entre ambas mediciones '
                'constituye la evidencia cuantitativa del logro de cada objetivo. '
                'Describir los instrumentos de medicion: encuestas, mediciones de campo, analisis '
                'de laboratorio, registros productivos, etc. segun corresponda a cada indicador.\n\n'
                'EXTRAER datos de: ORA_OG_IOV, ORA_OE_IOV, ORA_R1_IOV-R5_IOV, '
                'ORA_OG_FDV, ORA_OE_FDV, ORA_R1_FDV-R5_FDV, '
                'ORA_OE_LINEA_BASE, ORA_OE_META, ORA_R1_LINEA_BASE-R5_LINEA_BASE, ORA_R1_META-R5_META.\n'
                'Copiar TEXTUALMENTE los indicadores, lineas base y metas del proyecto.\n\n'
            )

        formato = ''
        if format_instructions:
            formato = f'\nFORMATO REQUERIDO POR LA CONVOCATORIA:\n{format_instructions}\nAjusta la extension y densidad del texto a este formato.\n\n'

        prompt = (
            f'SECCION: {placeholder.title}\n\n'
            f'EXTENSION: entre {placeholder.min_words} y {placeholder.max_words} palabras\n\n'
            f'{instruccion}'
            f'{formato}'
            f'DATOS DEL PROYECTO (copiar TEXTUALMENTE, regla C18):\n\n'
            f'{rag_context}\n\n'
            f'Redacta esta seccion integrando los datos anteriores de forma textual. '
            f'Los datos numericos y textuales deben aparecer palabra por palabra. '
            f'Sin titulo (ya existe). Sin markdown. Texto limpio para Word.'
        )

        result = self.ai.generate(
            [{'role': 'system', 'content': SYSTEM_PROMPT_NARRATIVA},
             {'role': 'user', 'content': prompt}],
            max_tokens=min(max(placeholder.max_words * 2, 500), 4000),
            temperature=0.3,
        )

        if not result.success:
            logger.error('LLM error in canal_narrativa_datos: %s', result.error)
            return GeneratedContent(content_type='narrative', source='llm_generated',
                                    status='RAG_MISS', confidence=0.0)

        return GeneratedContent(
            content_type='narrative',
            text=result.content.strip(),
            tokens_used=result.tokens_in + result.tokens_out,
            source='llm_generated',
            status='SUCCESS',
            confidence=0.80,  # Redactado con todos los inputs completos
        )

    # ── Canal 3: Narrativa libre (LLM) ──

    def _canal_narrativa_libre(self, placeholder, rag_context: str,
                               format_instructions: str = '') -> GeneratedContent:
        """LLM genera texto analitico libre con contexto RAG."""
        if not rag_context.strip():
            return GeneratedContent(content_type='narrative', source='llm_generated',
                                    status='INPUT_INSUFFICIENT', confidence=0.0)

        instruccion = ''
        if hasattr(placeholder, 'instruccion_redaccion') and placeholder.instruccion_redaccion:
            instruccion = f'\nINSTRUCCION ESPECIFICA DE LA CONVOCATORIA:\n{placeholder.instruccion_redaccion}\n\n'

        formato = ''
        if format_instructions:
            formato = f'\nFORMATO REQUERIDO POR LA CONVOCATORIA:\n{format_instructions}\nAjusta la extension y densidad del texto a este formato.\n\n'

        prompt = (
            f'SECCION: {placeholder.title}\n\n'
            f'EXTENSION: entre {placeholder.min_words} y {placeholder.max_words} palabras\n\n'
            f'{instruccion}'
            f'{formato}'
            f'CONTEXTO DEL PROYECTO:\n\n'
            f'{rag_context}\n\n'
            f'Redacta esta seccion con tono academico profesional. '
            f'Sin titulo (ya existe). Sin markdown. Texto limpio para Word.'
        )

        result = self.ai.generate(
            [{'role': 'system', 'content': SYSTEM_PROMPT_NARRATIVA},
             {'role': 'user', 'content': prompt}],
            max_tokens=min(max(placeholder.max_words * 2, 500), 4000),
            temperature=0.3,
        )

        if not result.success:
            logger.error('LLM error in canal_narrativa_libre: %s', result.error)
            return GeneratedContent(content_type='narrative', source='llm_generated',
                                    status='RAG_MISS', confidence=0.0)

        return GeneratedContent(
            content_type='narrative',
            text=result.content.strip(),
            tokens_used=result.tokens_in + result.tokens_out,
            source='llm_generated',
            status='SUCCESS',
            confidence=0.75,  # Redactado libre con contexto parcial
        )

    def regenerate_with_feedback(self, placeholder, rag_context: str,
                                  previous_content: GeneratedContent,
                                  feedback: str) -> GeneratedContent:
        """Regenera contenido con feedback del validador (reintento)."""
        prompt = (
            f'SECCION: {placeholder.title}\n\n'
            f'EXTENSION: entre {placeholder.min_words} y {placeholder.max_words} palabras\n\n'
            f'CONTEXTO DEL PROYECTO:\n\n'
            f'{rag_context}\n\n'
            f'FEEDBACK DE VALIDACION (corregir estos problemas):\n'
            f'{feedback}\n\n'
            f'INTENTO ANTERIOR (fue rechazado):\n'
            f'{previous_content.text[:500]}\n\n'
            f'Genera una version corregida. Sin titulo. Sin markdown. Texto limpio.'
        )

        result = self.ai.generate(
            [{'role': 'system', 'content': SYSTEM_PROMPT_NARRATIVA},
             {'role': 'user', 'content': prompt}],
            max_tokens=min(max(placeholder.max_words * 2, 500), 4000),
            temperature=0.3,
        )

        if not result.success:
            return previous_content

        return GeneratedContent(
            content_type='narrative',
            text=result.content.strip(),
            tokens_used=result.tokens_in + result.tokens_out,
            source='llm_generated',
        )
