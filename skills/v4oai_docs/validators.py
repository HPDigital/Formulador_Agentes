"""Sistema de validaciones anti-soluciones y de estructura."""

from __future__ import annotations

from dataclasses import dataclass

PALABRAS_SOLUCION = [
    # Verbos de intervencion
    "implementar", "construir", "capacitar", "dotar", "instalar",
    "crear", "establecer", "desarrollar", "mejorar", "fortalecer",
    # Frases tipicas de solucion disfrazada
    "falta de", "ausencia de", "carencia de", "inexistencia de",
    "no hay", "no existe", "no tienen", "no cuentan con",
]

ITEMS_REQUERIDOS = {
    "causas_directas": 5,
    "causas_estructurales": 5,
    "consecuencias_directas": 5,
    "consecuencias_sistemicas": 5,
}


@dataclass
class ValidationResult:
    valid: bool
    severity: str  # "none", "warning", "error"
    messages: list[str]


def validar_no_soluciones(texto: str) -> ValidationResult:
    """Detecta palabras/frases prohibidas que indican soluciones disfrazadas."""
    texto_lower = texto.lower()
    encontradas = [p for p in PALABRAS_SOLUCION if p in texto_lower]

    if not encontradas:
        return ValidationResult(valid=True, severity="none", messages=[])

    msgs = [f'Se detecto posible solucion: "{p}"' for p in encontradas]

    if len(encontradas) >= 3:
        return ValidationResult(valid=False, severity="error", messages=msgs)

    return ValidationResult(valid=True, severity="warning", messages=msgs)


def validar_longitud_minima(texto: str, minimo: int) -> ValidationResult:
    """Valida que el texto tenga al menos N caracteres."""
    if len(texto.strip()) < minimo:
        return ValidationResult(
            valid=False,
            severity="error",
            messages=[f"Minimo {minimo} caracteres requeridos (actual: {len(texto.strip())})"],
        )
    return ValidationResult(valid=True, severity="none", messages=[])


def validar_campos_completos(items: list[str], bloque: str) -> ValidationResult:
    """Valida que todos los items esten completos (no vacios)."""
    requeridos = ITEMS_REQUERIDOS.get(bloque, 5)
    vacios = sum(1 for item in items[:requeridos] if not item.strip())
    if vacios > 0:
        return ValidationResult(
            valid=False,
            severity="error",
            messages=[f"Campos vacios: {vacios} de {requeridos}"],
        )
    return ValidationResult(valid=True, severity="none", messages=[])


# --- Phase 2 validators ---

VERBOS_ACTIVIDAD = [
    "implementar", "realizar", "construir", "ejecutar",
    "elaborar", "disenar", "organizar", "gestionar",
    "coordinar", "administrar", "instalar", "adquirir",
]


def validar_oes_son_resultados(oes: list[str]) -> ValidationResult:
    """Detecta OEs que empiezan con verbos de actividad (deben ser resultados)."""
    alertas = []
    for oe in oes:
        if not oe.strip():
            continue
        primera_palabra = oe.strip().split()[0].lower().rstrip("r")
        for verbo in VERBOS_ACTIVIDAD:
            raiz = verbo.rstrip("r")
            if primera_palabra.startswith(raiz):
                alertas.append(f'OE comienza con verbo de actividad: "{verbo}" -> "{oe[:40]}..."')
                break
    if alertas:
        return ValidationResult(valid=False, severity="warning", messages=alertas)
    return ValidationResult(valid=True, severity="none", messages=[])


def validar_oes_cantidad(oes: list[str]) -> ValidationResult:
    """Valida que haya entre 3 y 5 OEs no vacios."""
    no_vacios = [oe for oe in oes if oe.strip()]
    cantidad = len(no_vacios)
    if cantidad < 3:
        return ValidationResult(
            valid=False, severity="error",
            messages=[f"Se requieren minimo 3 OEs (actual: {cantidad})"])
    if cantidad > 5:
        return ValidationResult(
            valid=False, severity="error",
            messages=[f"Se permiten maximo 5 OEs (actual: {cantidad})"])
    return ValidationResult(valid=True, severity="none", messages=[])


def validar_variable_completa(nombre: str, definicion: str) -> ValidationResult:
    """Valida que nombre y definicion de variable no esten vacios."""
    msgs = []
    if not nombre.strip():
        msgs.append("El nombre de la variable es obligatorio")
    if not definicion.strip():
        msgs.append("La definicion de la variable es obligatoria")
    if msgs:
        return ValidationResult(valid=False, severity="error", messages=msgs)
    return ValidationResult(valid=True, severity="none", messages=[])
