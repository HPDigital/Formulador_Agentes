"""Utilidades de normalizacion de precios, moneda e inflacion."""

from datetime import datetime, date

# Tipos de cambio referenciales (actualizables)
EXCHANGE_RATES = {
    'EUR': 1.0,
    'USD': 0.92,
    'BOB': 0.13,
    'PEN': 0.24,
    'COP': 0.00022,
    'GTQ': 0.12,
    'HNL': 0.037,
    'MXN': 0.053,
    'BRL': 0.18,
    'ARS': 0.001,
    'CLP': 0.001,
    'PYG': 0.00013,
    'UYU': 0.023,
}


def normalize_to_eur(amount: float, currency: str,
                     custom_rate: float | None = None) -> float:
    """Convierte un monto a EUR usando tipo de cambio."""
    if currency.upper() == 'EUR':
        return round(amount, 2)
    if custom_rate and custom_rate > 0:
        return round(amount * custom_rate, 2)
    rate = EXCHANGE_RATES.get(currency.upper(), None)
    if rate is None:
        return round(amount, 2)  # sin conversion, warning en validacion
    return round(amount * rate, 2)


def adjust_inflation(amount: float, from_date: str,
                     annual_rate: float = 0.03) -> float:
    """Ajusta un monto por inflacion desde una fecha."""
    try:
        ref = datetime.strptime(from_date[:10], '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return round(amount, 2)
    today = date.today()
    years = (today - ref).days / 365.25
    if years <= 0:
        return round(amount, 2)
    return round(amount * ((1 + annual_rate) ** years), 2)


def consolidate_prices(prices: list[dict]) -> dict:
    """Consolida multiples registros de precio en un PU recomendado.

    Metodo de consolidacion (del PRD):
    - 3+ fuentes confiables: mediana
    - 2 fuentes: promedio ponderado por confiabilidad
    - 1 fuente: valor directo, marcar riesgo
    - 0 fuentes: no consolidable
    """
    if not prices:
        return {'pu': 0, 'confiabilidad': 0, 'metodo': 'sin_fuentes', 'n_fuentes': 0}

    valid = [p for p in prices if p.get('precio', 0) > 0]
    if not valid:
        return {'pu': 0, 'confiabilidad': 0, 'metodo': 'sin_fuentes_validas', 'n_fuentes': 0}

    n = len(valid)
    if n >= 3:
        sorted_prices = sorted(p['precio'] for p in valid)
        mid = n // 2
        if n % 2 == 0:
            pu = (sorted_prices[mid - 1] + sorted_prices[mid]) / 2
        else:
            pu = sorted_prices[mid]
        avg_conf = sum(p.get('confiabilidad', 0.5) for p in valid) / n
        return {
            'pu': round(pu, 2),
            'confiabilidad': round(avg_conf, 2),
            'metodo': 'mediana',
            'n_fuentes': n,
        }
    elif n == 2:
        c1 = valid[0].get('confiabilidad', 0.5)
        c2 = valid[1].get('confiabilidad', 0.5)
        total_c = c1 + c2
        if total_c > 0:
            pu = (valid[0]['precio'] * c1 + valid[1]['precio'] * c2) / total_c
        else:
            pu = (valid[0]['precio'] + valid[1]['precio']) / 2
        return {
            'pu': round(pu, 2),
            'confiabilidad': round((c1 + c2) / 2, 2),
            'metodo': 'promedio_ponderado',
            'n_fuentes': 2,
        }
    else:
        return {
            'pu': round(valid[0]['precio'], 2),
            'confiabilidad': round(valid[0].get('confiabilidad', 0.5), 2),
            'metodo': 'fuente_unica',
            'n_fuentes': 1,
        }
