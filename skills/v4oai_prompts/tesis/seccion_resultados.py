"""Prompt para la Seccion 4 — Resultados y Discusion de la tesis."""

from __future__ import annotations

from typing import TYPE_CHECKING

from formulador.core.schema import Keys

if TYPE_CHECKING:
    from formulador.core.data_bus import DataBus


def build_rag_query(bus: DataBus) -> str:
    """Consulta RAG especifica para resultados."""
    og = bus.get(Keys.OG_FINAL, "")
    return (
        f"resultados esperados discusion hallazgos indicadores "
        f"{og} marco logico analisis triangulacion"
    )


def build_prompt(bus: DataBus, rag_context: str) -> str:
    """Prompt completo con datos reales del proyecto."""
    import json
    logframe = bus.get(Keys.F5_LOGFRAME, {})
    logframe_str = json.dumps(logframe, ensure_ascii=False) if isinstance(logframe, dict) else str(logframe)
    actividades = bus.get(Keys.F5_ACTIVIDADES, {})
    act_str = json.dumps(actividades, ensure_ascii=False) if isinstance(actividades, (dict, list)) else str(actividades)

    return PROMPT_SECCION_RESULTADOS.format(
        og_final=str(bus.get(Keys.OG_FINAL, "")),
        oes_finales=str(bus.get(Keys.OES_FINALES, "")),
        logframe=logframe_str,
        actividades=act_str,
        indicadores=str(bus.get(Keys.F4_INDICADORES, "")),
        marco_logico_oficial=str(bus.get(Keys.F7_MARCO_LOGICO, "")),
        rag_context=rag_context,
    )


def build_schema() -> dict:
    """JSON schema para validar la respuesta."""
    return {
        "type": "object",
        "required": ["seccion_resultados"],
        "properties": {
            "seccion_resultados": {
                "type": "object",
                "required": ["resultados_esperados", "analisis_por_objetivo",
                             "discusion", "triangulacion"],
                "properties": {
                    "resultados_esperados": {"type": "string"},
                    "analisis_por_objetivo": {"type": "array", "items": {
                        "type": "object",
                        "properties": {
                            "objetivo": {"type": "string"},
                            "resultados": {"type": "string"},
                            "indicadores_logro": {"type": "string"},
                        },
                    }},
                    "discusion": {"type": "string"},
                    "triangulacion": {"type": "string"},
                },
            }
        },
    }


PROMPT_SECCION_RESULTADOS = """\
Eres experto en redaccion academica. Genera la SECCION 4 — RESULTADOS Y DISCUSION.

=== DATOS REALES DEL PROYECTO (NO inventar) ===
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Marco Logico (F5): {logframe}
Actividades (F5): {actividades}
Indicadores (F4): {indicadores}
Marco Logico Oficial (F7): {marco_logico_oficial}

=== CONTEXTO RAG ===
{rag_context}

=== ESTRUCTURA REQUERIDA ===
1. Resultados esperados (descripcion general de lo que se espera lograr)
2. Analisis por objetivo especifico (un apartado por cada OE):
   - Que resultados se esperan
   - Indicadores de logro (usar los de F4/F7)
   - Productos/entregables asociados
3. Discusion (como los resultados contribuyen al objetivo general)
4. Triangulacion (relacion con la literatura del marco teorico)

=== REGLAS ===
1. Usar SOLO datos reales del proyecto. NO inventar resultados ni cifras.
2. Los indicadores deben ser exactamente los del marco logico, no otros.
3. Cada objetivo especifico debe tener su apartado de resultados.
4. La discusion debe vincular resultados con el problema original.
5. Extension: 3000-5000 palabras aproximadas.

Devuelve SOLO JSON:
{{
  "seccion_resultados": {{
    "resultados_esperados": "Descripcion general de resultados esperados...",
    "analisis_por_objetivo": [
      {{
        "objetivo": "OE1: texto del objetivo especifico",
        "resultados": "Resultados esperados para este OE...",
        "indicadores_logro": "Indicadores y metas de verificacion..."
      }}
    ],
    "discusion": "Texto de discusion...",
    "triangulacion": "Texto de triangulacion con literatura..."
  }}
}}"""
