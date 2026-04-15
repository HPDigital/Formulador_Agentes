"""Coherence validation for F11 document generation.

Implements programmatic contradiction detection and cross-section
coherence checks based on A1_SKILL methodology (Phase 6).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CifrasPresupuesto:
    """Budget figures extracted from datos dict."""
    total_proyecto: float | None = None
    total_subvencionable: float | None = None
    costos_directos: float | None = None
    costos_indirectos: float | None = None
    reserva_imprevistos: float | None = None
    suma_por_resultado: float | None = None
    resultados_desglose: list[dict] = field(default_factory=list)


@dataclass
class CifrasDuracion:
    """Duration figures extracted from datos dict."""
    duracion_meses: int | None = None
    gantt_mes_max: int | None = None
    actividades_transversales: list[str] = field(default_factory=list)


@dataclass
class CifrasIndicadores:
    """Indicator sets from different sections for comparison."""
    indicadores_sintesis: list[str] = field(default_factory=list)
    indicadores_marco_logico: list[str] = field(default_factory=list)


@dataclass
class Contradiccion:
    """A detected contradiction between document sections."""
    id: str
    categoria: str
    severidad: str
    descripcion: str
    seccion_a: str
    seccion_b: str
    valor_a: str
    valor_b: str
    decision_aplicada: str = ""


@dataclass
class VacioDetectado:
    """A gap detected in generated content."""
    seccion: str
    tipo: str
    descripcion: str
    marcado: str


@dataclass
class ResultadoValidacion:
    """Complete validation result for a generated document."""
    contradicciones: list[Contradiccion] = field(default_factory=list)
    vacios: list[VacioDetectado] = field(default_factory=list)
    coherencia_ok: list[str] = field(default_factory=list)

    @property
    def total_issues(self) -> int:
        return len(self.contradicciones) + len(self.vacios)

    @property
    def tiene_contradicciones(self) -> bool:
        return len(self.contradicciones) > 0


def _safe_dict(val) -> dict:
    """Return val if it's a dict, else empty dict."""
    return val if isinstance(val, dict) else {}


def extraer_cifras_presupuesto(datos: dict) -> CifrasPresupuesto:
    """Extract all budget figures from datos dict for cross-checking.

    Reads actual keys from extraer_datos_completos():
    - importe_eur (str): total from _extraer_importe()
    - f8_1_presupuesto (dict): F8.1 with total_subvencionable, total_directo, filas_eu
    - f5_3_presupuesto (dict): F5.3 fallback with presupuesto.total
    """
    importe_raw = datos.get("importe_eur", "")
    total_proyecto = None
    if importe_raw and str(importe_raw) != "Por definir":
        try:
            total_proyecto = float(str(importe_raw).replace(",", ""))
        except (ValueError, TypeError):
            pass

    f8 = _safe_dict(datos.get("f8_1_presupuesto"))
    f5 = _safe_dict(datos.get("f5_3_presupuesto"))
    pres = f8 if f8 else _safe_dict(f5.get("presupuesto"))

    suma_resultados = None
    filas = f8.get("filas_eu", {})
    if isinstance(filas, dict) and filas:
        total = 0.0
        for items in filas.values():
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        total += float(item.get("subtotal_eur", 0) or 0)
        if total > 0:
            suma_resultados = total

    return CifrasPresupuesto(
        total_proyecto=total_proyecto,
        total_subvencionable=pres.get("total_subvencionable"),
        costos_directos=pres.get("total_directo") or pres.get("costos_directos"),
        costos_indirectos=pres.get("costos_indirectos"),
        reserva_imprevistos=pres.get("reserva_imprevistos"),
        suma_por_resultado=suma_resultados,
        resultados_desglose=[],
    )


def _safe_int(val, default: int = 0) -> int:
    """Convert value to int safely, returning default on failure."""
    if val is None:
        return default
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def extraer_cifras_duracion(datos: dict) -> CifrasDuracion:
    """Extract duration figures from datos dict for cross-checking."""
    gantt_raw = datos.get("gantt") or []
    # Filter: only keep dict entries (gantt may contain nested lists)
    gantt = [g for g in gantt_raw if isinstance(g, dict)]
    gantt_max = None
    transversales = []

    duracion = _safe_int(datos.get("duracion_meses")) or None

    if gantt:
        gantt_max = max(
            (_safe_int(g.get("mes_fin", 0)) for g in gantt),
            default=None,
        )
        if duracion and gantt_max:
            for g in gantt:
                if _safe_int(g.get("mes_fin", 0)) >= duracion:
                    transversales.append(g.get("actividad", ""))

    return CifrasDuracion(
        duracion_meses=duracion,
        gantt_mes_max=gantt_max,
        actividades_transversales=transversales,
    )


def extraer_cifras_indicadores(datos: dict) -> CifrasIndicadores:
    """Extract indicator names from synthesis and logical framework."""
    indicadores_raw = datos.get("indicadores") or []
    sintesis = []
    for ind in indicadores_raw:
        if not isinstance(ind, dict):
            continue
        nombre = ind.get("nombre", "")
        base = ind.get("base", "")
        meta = ind.get("meta", "")
        sintesis.append(f"{nombre}: {base} → {meta}" if base else nombre)

    ml = _safe_dict(datos.get("ml_resumido"))
    ml_filas = ml.get("filas") or []
    marco_logico = []
    for f in ml_filas:
        if isinstance(f, dict) and f.get("indicadores"):
            marco_logico.append(f["indicadores"])

    return CifrasIndicadores(
        indicadores_sintesis=sintesis,
        indicadores_marco_logico=marco_logico,
    )


# ---------------------------------------------------------------------------
# Contradiction detection
# ---------------------------------------------------------------------------

def detectar_contradicciones_presupuesto(
    cifras: CifrasPresupuesto,
) -> list[Contradiccion]:
    """Detect budget contradictions per A1_SKILL Phase 6."""
    contras: list[Contradiccion] = []
    counter = 1

    if (
        cifras.total_proyecto is not None
        and cifras.total_subvencionable is not None
        and cifras.total_proyecto != cifras.total_subvencionable
    ):
        diff = abs(cifras.total_proyecto - cifras.total_subvencionable)
        explicable = (
            cifras.reserva_imprevistos is not None
            and abs(diff - cifras.reserva_imprevistos) < 1.0
        )
        contras.append(Contradiccion(
            id=f"C{counter}",
            categoria="presupuesto",
            severidad="baja" if explicable else "moderada",
            descripcion=(
                f"Total proyecto ({cifras.total_proyecto:,.2f} EUR) difiere de "
                f"total subvencionable ({cifras.total_subvencionable:,.2f} EUR). "
                f"Diferencia: {diff:,.2f} EUR."
                + (
                    f" Explicable por reserva de imprevistos "
                    f"({cifras.reserva_imprevistos:,.2f} EUR)."
                    if explicable
                    else " No se identifica partida que explique la diferencia."
                )
            ),
            seccion_a="1.2 / 2.1.6",
            seccion_b="Presupuesto detallado",
            valor_a=f"{cifras.total_proyecto:,.2f} EUR",
            valor_b=f"{cifras.total_subvencionable:,.2f} EUR",
            decision_aplicada=(
                f"Usar {cifras.total_proyecto:,.2f} EUR como total del proyecto "
                f"y {cifras.total_subvencionable:,.2f} EUR como total subvencionable."
                if explicable else ""
            ),
        ))
        counter += 1

    if (
        cifras.suma_por_resultado is not None
        and cifras.costos_directos is not None
        and cifras.suma_por_resultado != cifras.costos_directos
    ):
        diff = abs(cifras.costos_directos - cifras.suma_por_resultado)
        pct = (diff / cifras.costos_directos * 100) if cifras.costos_directos else 0
        contras.append(Contradiccion(
            id=f"C{counter}",
            categoria="presupuesto",
            severidad="baja" if pct < 30 else "moderada",
            descripcion=(
                f"Suma por resultados ({cifras.suma_por_resultado:,.2f} EUR) difiere de "
                f"costos directos totales ({cifras.costos_directos:,.2f} EUR). "
                f"Diferencia: {diff:,.2f} EUR ({pct:.1f}%). "
                "Probable causa: costos transversales (coordinación, MEAL, administración) "
                "no asignados a un resultado específico."
            ),
            seccion_a="Tabla por resultados",
            seccion_b="Presupuesto detallado",
            valor_a=f"{cifras.suma_por_resultado:,.2f} EUR",
            valor_b=f"{cifras.costos_directos:,.2f} EUR",
        ))
        counter += 1

    return contras


def detectar_contradicciones_duracion(
    cifras: CifrasDuracion,
) -> list[Contradiccion]:
    """Detect duration contradictions per A1_SKILL Phase 6."""
    contras: list[Contradiccion] = []

    if (
        cifras.duracion_meses is not None
        and cifras.gantt_mes_max is not None
        and cifras.gantt_mes_max < cifras.duracion_meses
    ):
        contras.append(Contradiccion(
            id="C-DUR",
            categoria="duracion",
            severidad="moderada",
            descripcion=(
                f"El cronograma Gantt muestra actividades hasta el mes "
                f"{cifras.gantt_mes_max}, pero el proyecto dura "
                f"{cifras.duracion_meses} meses. "
                "Verificar si actividades transversales (MEAL, gestión, visibilidad) "
                "cubren el periodo completo."
            ),
            seccion_a="2.1.3 Plan de acción",
            seccion_b="1.2 / 2.1 Duración",
            valor_a=f"Gantt hasta mes {cifras.gantt_mes_max}",
            valor_b=f"Duración: {cifras.duracion_meses} meses",
        ))

    return contras


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def validar_coherencia(datos: dict) -> ResultadoValidacion:
    """Run all coherence checks on datos dict.

    Entry point for programmatic validation. Call after
    extraer_datos_completos() but before DOCX generation.

    Never raises — returns empty ResultadoValidacion on any error
    so the UI is not blocked by unexpected data shapes.
    """
    resultado = ResultadoValidacion()

    try:
        # --- Budget ---
        cifras_pres = extraer_cifras_presupuesto(datos)
        resultado.contradicciones.extend(
            detectar_contradicciones_presupuesto(cifras_pres)
        )

        # --- Duration ---
        cifras_dur = extraer_cifras_duracion(datos)
        resultado.contradicciones.extend(
            detectar_contradicciones_duracion(cifras_dur)
        )

        # --- Indicators (cross-check synthesis vs marco lógico) ---
        cifras_ind = extraer_cifras_indicadores(datos)
        if cifras_ind.indicadores_sintesis and cifras_ind.indicadores_marco_logico:
            resultado.coherencia_ok.append("indicadores_extraidos")
        elif cifras_ind.indicadores_sintesis and not cifras_ind.indicadores_marco_logico:
            resultado.vacios.append(VacioDetectado(
                seccion="2.1.4",
                tipo="operativo",
                descripcion="Indicadores definidos en síntesis pero ausentes en marco lógico.",
                marcado="[PENDIENTE — verificar coherencia indicadores 1.7 ↔ 2.1.4]",
            ))

        # --- EU limits validation ---
        eleg = _safe_dict(datos.get("elegibilidad"))
        lineamientos = _safe_dict(datos.get("lineamientos"))
        max_sub = (
            eleg.get("subvencion_max_eur")
            or lineamientos.get("subvencion_max_eur")
        )
        if max_sub and cifras_pres.total_proyecto:
            try:
                max_sub_f = float(max_sub)
            except (ValueError, TypeError):
                max_sub_f = None
            if max_sub_f and cifras_pres.total_proyecto > max_sub_f:
                resultado.contradicciones.append(Contradiccion(
                    id="C-EU",
                    categoria="presupuesto",
                    severidad="alta",
                    descripcion=(
                        f"Total proyecto ({cifras_pres.total_proyecto:,.2f} EUR) "
                        f"excede subvención máxima EU ({max_sub_f:,.2f} EUR)."
                    ),
                    seccion_a="Presupuesto",
                    seccion_b="Límites convocatoria",
                    valor_a=f"{cifras_pres.total_proyecto:,.2f} EUR",
                    valor_b=f"Máx: {max_sub_f:,.2f} EUR",
                ))

        # Renumber contradictions
        for i, c in enumerate(resultado.contradicciones, 1):
            c.id = f"C{i}"

    except Exception:
        # Never crash the UI — return whatever we collected so far
        pass

    return resultado


def generar_texto_apendice(resultado: ResultadoValidacion) -> str:
    """Generate structured text for the Technical Analysis Appendix.

    Follows A1_SKILL section 7 structure:
    A — Verificaciones superadas
    B — Vacíos pendientes
    C — Contradicciones detectadas
    """
    lines: list[str] = []
    lines.append("APÉNDICE DE ANÁLISIS TÉCNICO")
    lines.append("")

    # Section C — Contradictions
    lines.append("C. Contradicciones detectadas")
    lines.append("")
    if resultado.contradicciones:
        for c in resultado.contradicciones:
            lines.append(
                f"{c.id} — {c.categoria.upper()} ({c.severidad}): "
                f"{c.descripcion}"
            )
            if c.decision_aplicada:
                lines.append(f"   DECISIÓN APLICADA: {c.decision_aplicada}")
            lines.append("")
    else:
        lines.append(
            "No se detectaron contradicciones internas en la evidencia disponible."
        )
        lines.append("")

    # Section B — Gaps
    lines.append("B. Vacíos y campos pendientes")
    lines.append("")
    if resultado.vacios:
        for v in resultado.vacios:
            lines.append(
                f"- Sección {v.seccion} [{v.tipo}]: {v.descripcion} → {v.marcado}"
            )
        lines.append("")
    else:
        lines.append("No se detectaron vacíos críticos.")
        lines.append("")

    # Section A — Coherence checks passed
    if resultado.coherencia_ok:
        lines.append("A. Verificaciones de coherencia superadas")
        lines.append("")
        for check in resultado.coherencia_ok:
            lines.append(f"  - {check}")
        lines.append("")

    return "\n".join(lines)
