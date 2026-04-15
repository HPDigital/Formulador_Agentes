"""Prompt para la Seccion 5 — Conclusiones y Recomendaciones de la tesis."""

from __future__ import annotations

from typing import TYPE_CHECKING

from formulador.core.schema import Keys

if TYPE_CHECKING:
    from formulador.core.data_bus import DataBus


def build_rag_query(bus: DataBus) -> str:
    """Consulta RAG especifica para conclusiones."""
    og = bus.get(Keys.OG_FINAL, "")
    return (
        f"conclusiones recomendaciones limitaciones lecciones aprendidas "
        f"{og} proyecto desarrollo PCM sostenibilidad"
    )


def build_prompt(bus: DataBus, rag_context: str) -> str:
    """Prompt completo con datos reales del proyecto."""
    return PROMPT_SECCION_CONCLUSIONES.format(
        problema=str(bus.get(Keys.PROBLEMA, "")),
        og_final=str(bus.get(Keys.OG_FINAL, "")),
        oes_finales=str(bus.get(Keys.OES_FINALES, "")),
        solucion_final=str(bus.get(Keys.SOLUCION_FINAL_TEXTO, "")),
        indicadores=str(bus.get(Keys.F4_INDICADORES, "")),
        rag_context=rag_context,
    )


def build_schema() -> dict:
    """JSON schema para validar la respuesta."""
    return {
        "type": "object",
        "required": ["seccion_conclusiones"],
        "properties": {
            "seccion_conclusiones": {
                "type": "object",
                "required": ["conclusiones_por_objetivo", "conclusion_general",
                             "recomendaciones", "limitaciones"],
                "properties": {
                    "conclusiones_por_objetivo": {"type": "array", "items": {
                        "type": "object",
                        "properties": {
                            "objetivo": {"type": "string"},
                            "conclusion": {"type": "string"},
                        },
                    }},
                    "conclusion_general": {"type": "string"},
                    "recomendaciones": {"type": "array", "items": {"type": "string"}},
                    "limitaciones": {"type": "array", "items": {"type": "string"}},
                },
            }
        },
    }


PROMPT_SECCION_CONCLUSIONES = """\
Eres experto en redaccion academica. Genera la SECCION 5 — CONCLUSIONES Y RECOMENDACIONES.

=== DATOS REALES DEL PROYECTO (NO inventar) ===
Problema central: {problema}
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Solucion aplicada: {solucion_final}
Indicadores: {indicadores}

=== CONTEXTO RAG ===
{rag_context}

=== ESTRUCTURA REQUERIDA ===
1. Conclusiones por objetivo especifico (una conclusion por cada OE)
2. Conclusion general (vinculada al objetivo general)
3. Recomendaciones (acciones concretas para mejorar/continuar)
4. Limitaciones del estudio/proyecto

=== REGLAS ===
1. Usar SOLO datos reales del proyecto. NO inventar hallazgos.
2. Cada conclusion debe responder directamente a su objetivo especifico.
3. Las recomendaciones deben ser concretas y viables.
4. Incluir limitaciones reales del diseno metodologico.
5. Extension: 1500-2500 palabras aproximadas.
6. Tono propositivo en recomendaciones, critico en limitaciones.

Devuelve SOLO JSON:
{{
  "seccion_conclusiones": {{
    "conclusiones_por_objetivo": [
      {{
        "objetivo": "OE1: texto del objetivo",
        "conclusion": "Conclusion especifica para este OE..."
      }}
    ],
    "conclusion_general": "Conclusion general vinculada al OG...",
    "recomendaciones": [
      "Recomendacion 1: descripcion concreta...",
      "Recomendacion 2: descripcion concreta..."
    ],
    "limitaciones": [
      "Limitacion 1: descripcion...",
      "Limitacion 2: descripcion..."
    ]
  }}
}}"""
