"""Prompt para la Seccion 1 — Introduccion de la tesis."""

from __future__ import annotations

from typing import TYPE_CHECKING

from formulador.core.schema import Keys

if TYPE_CHECKING:
    from formulador.core.data_bus import DataBus


def build_rag_query(bus: DataBus) -> str:
    """Consulta RAG especifica para la seccion de introduccion."""
    problema = bus.get(Keys.PROBLEMA, "")
    pais = bus.get(Keys.PAIS, "")
    return (
        f"introduccion tesis investigacion antecedentes planteamiento "
        f"problema {problema} {pais} justificacion objetivos metodologia PCM"
    )


def build_prompt(bus: DataBus, rag_context: str) -> str:
    """Prompt completo con datos reales del proyecto."""
    return PROMPT_SECCION_INTRODUCCION.format(
        problema=str(bus.get(Keys.PROBLEMA, "")),
        problema_ampliado=str(bus.get(Keys.PROBLEMA_AMPLIADO, "")),
        donde=str(bus.get(Keys.DONDE, "")),
        quien_que=str(bus.get(Keys.QUIEN_QUE, "")),
        og_final=str(bus.get(Keys.OG_FINAL, "")),
        oes_finales=str(bus.get(Keys.OES_FINALES, "")),
        solucion_final=str(bus.get(Keys.SOLUCION_FINAL_TEXTO, "")),
        solucion_justificacion=str(bus.get(Keys.SOLUCION_JUSTIFICACION, "")),
        rag_context=rag_context,
    )


def build_schema() -> dict:
    """JSON schema para validar la respuesta."""
    return {
        "type": "object",
        "required": ["seccion_introduccion"],
        "properties": {
            "seccion_introduccion": {
                "type": "object",
                "required": ["antecedentes", "planteamiento_problema",
                             "justificacion", "objetivos", "estructura_documento"],
                "properties": {
                    "antecedentes": {"type": "string"},
                    "planteamiento_problema": {"type": "string"},
                    "justificacion": {"type": "string"},
                    "objetivos": {
                        "type": "object",
                        "properties": {
                            "general": {"type": "string"},
                            "especificos": {"type": "array", "items": {"type": "string"}},
                        },
                    },
                    "estructura_documento": {"type": "string"},
                },
            }
        },
    }


PROMPT_SECCION_INTRODUCCION = """\
Eres experto en redaccion academica de tesis y proyectos de desarrollo social.
Genera la SECCION 1 — INTRODUCCION del documento de tesis.

=== DATOS REALES DEL PROYECTO (NO inventar) ===
Problema central: {problema}
Problema ampliado: {problema_ampliado}
Zona de intervencion: {donde}
Poblacion objetivo: {quien_que}
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Solucion aplicada: {solucion_final}
Justificacion de la solucion: {solucion_justificacion}

=== CONTEXTO RAG ===
{rag_context}

=== ESTRUCTURA REQUERIDA ===
1. Antecedentes (contexto historico y situacional del problema)
2. Planteamiento del problema (descripcion academica formal)
3. Justificacion (por que es relevante investigar/intervenir)
4. Objetivos (general y especificos — usar los datos reales, NO inventar nuevos)
5. Estructura del documento (breve descripcion de cada capitulo)

=== REGLAS ===
1. Usar SOLO datos reales del proyecto. NO inventar datos ni estadisticas.
2. Redaccion academica formal en tercera persona.
3. Citar el contexto RAG cuando sea pertinente.
4. Extension: 2000-3000 palabras aproximadas.
5. Cada subseccion debe fluir logicamente a la siguiente.

Devuelve SOLO JSON:
{{
  "seccion_introduccion": {{
    "antecedentes": "Texto completo de antecedentes...",
    "planteamiento_problema": "Texto formal del planteamiento...",
    "justificacion": "Texto de justificacion...",
    "objetivos": {{
      "general": "Objetivo general tal cual del proyecto",
      "especificos": ["OE1...", "OE2...", "OE3..."]
    }},
    "estructura_documento": "Descripcion breve de la estructura..."
  }}
}}"""
