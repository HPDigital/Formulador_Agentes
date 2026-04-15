"""Prompt para la Seccion 3 — Metodologia de la tesis."""

from __future__ import annotations

from typing import TYPE_CHECKING

from formulador.core.schema import Keys

if TYPE_CHECKING:
    from formulador.core.data_bus import DataBus


def build_rag_query(bus: DataBus) -> str:
    """Consulta RAG especifica para metodologia."""
    problema = bus.get(Keys.PROBLEMA, "")
    return (
        f"metodologia investigacion diseno variables instrumentos "
        f"muestra {problema} PCM marco logico operacionalizacion"
    )


def build_prompt(bus: DataBus, rag_context: str) -> str:
    """Prompt completo con datos reales del proyecto."""
    import json
    vi = bus.get(Keys.VARIABLES_INDEPENDIENTES, [])
    vi_str = json.dumps(vi, ensure_ascii=False) if isinstance(vi, list) else str(vi)
    matriz_op = bus.get(Keys.F6_MATRIZ_OPERACIONALIZACION, {})
    matriz_str = json.dumps(matriz_op, ensure_ascii=False) if isinstance(matriz_op, dict) else str(matriz_op)

    return PROMPT_SECCION_METODOLOGIA.format(
        problema=str(bus.get(Keys.PROBLEMA, "")),
        donde=str(bus.get(Keys.DONDE, "")),
        quien_que=str(bus.get(Keys.QUIEN_QUE, "")),
        vdp=str(bus.get(Keys.VDP, "")),
        unidad_medida=str(bus.get(Keys.UNIDAD_MEDIDA, "")),
        unidad_analisis=str(bus.get(Keys.UNIDAD_ANALISIS, "")),
        variables_independientes=vi_str,
        matriz_operacionalizacion=matriz_str,
        indicadores=str(bus.get(Keys.F4_INDICADORES, "")),
        rag_context=rag_context,
    )


def build_schema() -> dict:
    """JSON schema para validar la respuesta."""
    return {
        "type": "object",
        "required": ["seccion_metodologia"],
        "properties": {
            "seccion_metodologia": {
                "type": "object",
                "required": ["enfoque_tipo", "diseno_investigacion",
                             "variables_operacionalizacion", "poblacion_muestra",
                             "tecnicas_instrumentos", "procedimiento"],
                "properties": {
                    "enfoque_tipo": {"type": "string"},
                    "diseno_investigacion": {"type": "string"},
                    "variables_operacionalizacion": {"type": "string"},
                    "poblacion_muestra": {"type": "string"},
                    "tecnicas_instrumentos": {"type": "string"},
                    "procedimiento": {"type": "string"},
                },
            }
        },
    }


PROMPT_SECCION_METODOLOGIA = """\
Eres experto en metodologia de investigacion. Genera la SECCION 3 — METODOLOGIA.

=== DATOS REALES DEL PROYECTO (NO inventar) ===
Problema central: {problema}
Zona de intervencion: {donde}
Poblacion objetivo: {quien_que}
Variable dependiente principal: {vdp}
Unidad de medida: {unidad_medida}
Unidad de analisis: {unidad_analisis}
Variables independientes: {variables_independientes}
Matriz de operacionalizacion (F6): {matriz_operacionalizacion}
Indicadores (F4): {indicadores}

=== CONTEXTO RAG ===
{rag_context}

=== ESTRUCTURA REQUERIDA ===
1. Enfoque y tipo de investigacion (cuantitativo/cualitativo/mixto)
2. Diseno de investigacion (experimental, cuasi-experimental, descriptivo, etc.)
3. Variables y operacionalizacion (usar la matriz F6 como base)
4. Poblacion y muestra (calcular tamanio muestral si aplica)
5. Tecnicas e instrumentos de recoleccion de datos
6. Procedimiento (fases de ejecucion del proyecto)

=== REGLAS ===
1. Usar SOLO datos reales del proyecto. NO inventar poblaciones ni cifras.
2. La operacionalizacion debe coincidir con la matriz F6 del proyecto.
3. Los indicadores deben ser los mismos de F4, no otros.
4. Redaccion academica formal.
5. Extension: 2000-3000 palabras aproximadas.

Devuelve SOLO JSON:
{{
  "seccion_metodologia": {{
    "enfoque_tipo": "Texto sobre enfoque y tipo...",
    "diseno_investigacion": "Texto del diseno...",
    "variables_operacionalizacion": "Texto de variables y operacionalizacion...",
    "poblacion_muestra": "Texto de poblacion y muestra...",
    "tecnicas_instrumentos": "Texto de tecnicas e instrumentos...",
    "procedimiento": "Texto del procedimiento..."
  }}
}}"""
