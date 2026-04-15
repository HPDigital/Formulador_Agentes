#!/usr/bin/env python3
"""
calcular_emv.py — Cálculo de EMV, Contingencia e Índice de Exposición al Riesgo
Parte del skill "riesgos"

Uso:
    python calcular_emv.py --input riesgos.json --budget 500000
    python calcular_emv.py --input riesgos.json  # Sin presupuesto: solo IER

Input JSON esperado:
[
  {
    "id": "R-001",
    "descripcion": "...",
    "probabilidad": 4,
    "impacto": 3,
    "impacto_costo_eur": 25000,
    "categoria": "Económico-financiero"
  },
  ...
]
"""

import json
import argparse
import sys
from pathlib import Path


def cargar_riesgos(ruta: str) -> list[dict]:
    with open(ruta, "r", encoding="utf-8") as f:
        return json.load(f)


def calcular_severidad(p: int, i: int) -> int:
    return p * i


def zona_riesgo(severidad: int) -> str:
    if severidad >= 15:
        return "Crítica"
    elif severidad >= 10:
        return "Alta"
    elif severidad >= 5:
        return "Media"
    else:
        return "Baja"


def calcular_emv(prob_valor: int, impacto_costo: float) -> float:
    """EMV = probabilidad(%) × impacto_costo"""
    prob_map = {1: 0.05, 2: 0.20, 3: 0.40, 4: 0.60, 5: 0.85}
    prob_pct = prob_map.get(prob_valor, 0.40)
    return prob_pct * impacto_costo


def calcular_ier(riesgos: list[dict]) -> float:
    """Índice de Exposición al Riesgo = Σ(Severidad) / (N × 25) × 100"""
    if not riesgos:
        return 0.0
    suma_sev = sum(calcular_severidad(r["probabilidad"], r["impacto"]) for r in riesgos)
    n = len(riesgos)
    return (suma_sev / (n * 25)) * 100


def interpretar_ier(ier: float) -> str:
    if ier < 20:
        return "BAJO — El proyecto presenta un nivel de riesgo manejable."
    elif ier < 40:
        return "MODERADO — Se requiere gestión activa de los riesgos principales."
    elif ier < 60:
        return "ALTO — Se recomienda reforzar medidas de mitigación antes de iniciar."
    else:
        return "MUY ALTO — Revisar viabilidad del proyecto o rediseñar componentes críticos."


def main():
    parser = argparse.ArgumentParser(description="Calcular EMV y exposición al riesgo")
    parser.add_argument("--input", required=True, help="Ruta al JSON de riesgos")
    parser.add_argument("--budget", type=float, default=None, help="Presupuesto total en EUR")
    parser.add_argument("--output", default=None, help="Ruta para guardar resultados JSON")
    args = parser.parse_args()

    riesgos = cargar_riesgos(args.input)

    print(f"\n{'='*70}")
    print(f" ANÁLISIS CUANTITATIVO DE RIESGOS")
    print(f"{'='*70}")
    print(f" Riesgos analizados: {len(riesgos)}")

    # Calcular IER
    ier = calcular_ier(riesgos)
    print(f"\n ÍNDICE DE EXPOSICIÓN AL RIESGO (IER): {ier:.1f}%")
    print(f" Interpretación: {interpretar_ier(ier)}")

    # Distribución por zona
    zonas = {"Crítica": 0, "Alta": 0, "Media": 0, "Baja": 0}
    for r in riesgos:
        sev = calcular_severidad(r["probabilidad"], r["impacto"])
        zonas[zona_riesgo(sev)] += 1

    print(f"\n DISTRIBUCIÓN POR ZONA:")
    print(f"   🔴 Crítica: {zonas['Crítica']}")
    print(f"   🟠 Alta:    {zonas['Alta']}")
    print(f"   🟡 Media:   {zonas['Media']}")
    print(f"   🟢 Baja:    {zonas['Baja']}")

    # EMV si hay datos de costo
    riesgos_con_costo = [r for r in riesgos if r.get("impacto_costo_eur")]
    resultados_emv = []

    if riesgos_con_costo:
        print(f"\n{'─'*70}")
        print(f" VALOR MONETARIO ESPERADO (EMV)")
        print(f"{'─'*70}")
        print(f" {'ID':<8} {'Severidad':>9} {'Costo Impacto':>14} {'EMV':>12}")
        print(f" {'─'*8} {'─'*9} {'─'*14} {'─'*12}")

        total_emv = 0
        for r in riesgos_con_costo:
            sev = calcular_severidad(r["probabilidad"], r["impacto"])
            emv = calcular_emv(r["probabilidad"], r["impacto_costo_eur"])
            total_emv += emv
            resultados_emv.append({
                "id": r["id"],
                "severidad": sev,
                "impacto_costo": r["impacto_costo_eur"],
                "emv": round(emv, 2)
            })
            print(f" {r['id']:<8} {sev:>9} {r['impacto_costo_eur']:>14,.2f} {emv:>12,.2f}")

        print(f" {'─'*8} {'─'*9} {'─'*14} {'─'*12}")
        print(f" {'TOTAL':<8} {'':>9} {'':>14} {total_emv:>12,.2f}")

        print(f"\n RESERVA DE CONTINGENCIA SUGERIDA: €{total_emv:,.2f}")

        if args.budget:
            pct = (total_emv / args.budget) * 100
            print(f" Porcentaje del presupuesto: {pct:.1f}%")
            if pct > 15:
                print(f" ⚠️  La contingencia supera el 15% — considerar reducir exposición")
            elif pct < 5:
                print(f" ℹ️  Contingencia baja — verificar que los costos de impacto sean realistas")
    else:
        print(f"\n ℹ️  Sin datos de costo de impacto — solo se calculó el IER.")

    # Guardar resultados
    output_data = {
        "n_riesgos": len(riesgos),
        "ier": round(ier, 1),
        "ier_interpretacion": interpretar_ier(ier),
        "distribucion_zonas": zonas,
        "emv_detalle": resultados_emv,
        "contingencia_total": round(sum(r["emv"] for r in resultados_emv), 2) if resultados_emv else None,
        "presupuesto": args.budget,
        "pct_contingencia": round((sum(r["emv"] for r in resultados_emv) / args.budget) * 100, 1)
            if resultados_emv and args.budget else None
    }

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        print(f"\n Resultados guardados en: {args.output}")

    print(f"\n{'='*70}\n")
    return output_data


if __name__ == "__main__":
    main()
