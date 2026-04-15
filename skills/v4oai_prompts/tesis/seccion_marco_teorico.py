"""Prompt para la Seccion 2 — Marco Teorico de la tesis."""

from __future__ import annotations

from typing import TYPE_CHECKING

from formulador.core.schema import Keys

if TYPE_CHECKING:
    from formulador.core.data_bus import DataBus


def build_rag_query(bus: DataBus) -> str:
    """Consulta RAG especifica para marco teorico."""
    problema = bus.get(Keys.PROBLEMA, "")
    vdp = bus.get(Keys.VDP, "")
    return (
        f"marco teorico revision literatura bases conceptuales "
        f"{problema} {vdp} estado del arte metodologia PCM UE"
    )


def build_prompt(bus: DataBus, rag_context: str) -> str:
    """Prompt completo con datos reales del proyecto."""
    import json
    vi = bus.get(Keys.VARIABLES_INDEPENDIENTES, [])
    vi_str = json.dumps(vi, ensure_ascii=False) if isinstance(vi, list) else str(vi)

    return PROMPT_SECCION_MARCO_TEORICO.format(
        problema=str(bus.get(Keys.PROBLEMA, "")),
        vdp=str(bus.get(Keys.VDP, "")),
        variables_independientes=vi_str,
        antecedentes=str(bus.get(Keys.F4_ANTECEDENTES, "")),
        sustento=str(bus.get(Keys.F4_SUSTENTO, "")),
        indicadores=str(bus.get(Keys.F4_INDICADORES, "")),
        rag_context=rag_context,
    )


def build_schema() -> dict:
    """JSON schema para validar la respuesta."""
    return {
        "type": "object",
        "required": ["seccion_marco_teorico"],
        "properties": {
            "seccion_marco_teorico": {
                "type": "object",
                "required": ["revision_literatura", "bases_conceptuales",
                             "marco_referencial", "estado_del_arte"],
                "properties": {
                    "revision_literatura": {"type": "string"},
                    "bases_conceptuales": {"type": "string"},
                    "marco_referencial": {"type": "string"},
                    "estado_del_arte": {"type": "string"},
                },
            }
        },
    }


PROMPT_SECCION_MARCO_TEORICO = """\
Eres experto en redaccion academica. Genera la SECCION 2 — MARCO TEORICO.

=== DATOS REALES DEL PROYECTO (NO inventar) ===
Problema central: {problema}
Variable dependiente principal: {vdp}
Variables independientes: {variables_independientes}
Antecedentes recopilados (F4): {antecedentes}
Sustento teorico (F4): {sustento}
Indicadores (F4): {indicadores}

=== CONTEXTO RAG ===
{rag_context}

=== ESTRUCTURA REQUERIDA ===
1. Revision de literatura (estudios previos relevantes al problema)
2. Bases conceptuales (definiciones clave, teorias fundamentales)
3. Marco referencial (normativas, politicas, marcos institucionales)
4. Estado del arte (avances recientes, gaps en el conocimiento)

=== REGLAS ===
1. Usar SOLO datos reales del proyecto. NO inventar referencias ni autores.
2. Integrar los antecedentes y sustento teorico de la Fase 4 como base.
3. Relacionar cada variable con su fundamentacion teorica.
4. Redaccion academica formal, estilo APA 7ma edicion.
5. Extension: 3000-5000 palabras aproximadas.
6. Incluir referencias al contexto RAG con formato (Autor, anio).

Devuelve SOLO JSON:
{{
  "seccion_marco_teorico": {{
    "revision_literatura": "Texto completo de revision...",
    "bases_conceptuales": "Texto de bases conceptuales...",
    "marco_referencial": "Texto del marco referencial...",
    "estado_del_arte": "Texto del estado del arte..."
  }}
}}"""
