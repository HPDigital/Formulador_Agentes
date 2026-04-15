#!/usr/bin/env python3
"""
generar_matriz_visual.py — Genera la matriz 5×5 de probabilidad-impacto como imagen PNG/SVG
Parte del skill "riesgos"

Uso:
    python generar_matriz_visual.py --input riesgos.json --output matriz_riesgos.png
    python generar_matriz_visual.py --input riesgos.json --output matriz_riesgos.svg --format svg

Input JSON: mismo formato que calcular_emv.py
"""

import json
import argparse
import sys

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


# Colores por severidad
COLORES = {
    "critica": "#E74C3C",
    "alta": "#F39C12",
    "media": "#F1C40F",
    "baja": "#27AE60"
}


def zona_color(p: int, i: int) -> str:
    sev = p * i
    if sev >= 15:
        return COLORES["critica"]
    elif sev >= 10:
        return COLORES["alta"]
    elif sev >= 5:
        return COLORES["media"]
    else:
        return COLORES["baja"]


def zona_nombre(sev: int) -> str:
    if sev >= 15: return "Crítica"
    elif sev >= 10: return "Alta"
    elif sev >= 5: return "Media"
    else: return "Baja"


def generar_matriz_png(riesgos: list[dict], output_path: str, titulo: str = ""):
    if not HAS_MATPLOTLIB:
        print("ERROR: matplotlib no disponible. Instalar con: pip install matplotlib")
        sys.exit(1)

    fig, ax = plt.subplots(1, 1, figsize=(10, 8))

    # Dibujar celdas coloreadas
    for p in range(1, 6):
        for i in range(1, 6):
            color = zona_color(p, i)
            rect = mpatches.FancyBboxPatch(
                (i - 0.5, p - 0.5), 1, 1,
                boxstyle="round,pad=0.02",
                facecolor=color, edgecolor='white', linewidth=2, alpha=0.3
            )
            ax.add_patch(rect)
            # Número de severidad
            ax.text(i, p - 0.35, str(p * i),
                    ha='center', va='center', fontsize=9, color='#555', fontweight='light')

    # Posicionar riesgos
    posiciones = {}  # (p, i) -> [ids]
    for r in riesgos:
        key = (r["probabilidad"], r["impacto"])
        if key not in posiciones:
            posiciones[key] = []
        posiciones[key].append(r["id"])

    for (p, i), ids in posiciones.items():
        label = "\n".join(ids[:4])  # Máximo 4 IDs visibles por celda
        if len(ids) > 4:
            label += f"\n+{len(ids)-4}"
        ax.text(i, p + 0.1, label,
                ha='center', va='center', fontsize=8, fontweight='bold',
                color='#2C3E50',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                          edgecolor=zona_color(p, i), alpha=0.9))

    # Ejes
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(0.5, 5.5)
    ax.set_xticks(range(1, 6))
    ax.set_yticks(range(1, 6))
    ax.set_xticklabels(['1\nMuy Bajo', '2\nBajo', '3\nMedio', '4\nAlto', '5\nMuy Alto'],
                        fontsize=9)
    ax.set_yticklabels(['1\nMuy\nImprobable', '2\nImprobable', '3\nPosible',
                        '4\nProbable', '5\nCasi\nSeguro'], fontsize=9)
    ax.set_xlabel('IMPACTO', fontsize=12, fontweight='bold', labelpad=10)
    ax.set_ylabel('PROBABILIDAD', fontsize=12, fontweight='bold', labelpad=10)

    titulo_final = titulo if titulo else "Matriz de Probabilidad × Impacto"
    ax.set_title(titulo_final, fontsize=14, fontweight='bold', pad=15)

    # Leyenda
    leyenda = [
        mpatches.Patch(color=COLORES["critica"], alpha=0.5, label='Crítica (15-25)'),
        mpatches.Patch(color=COLORES["alta"], alpha=0.5, label='Alta (10-14)'),
        mpatches.Patch(color=COLORES["media"], alpha=0.5, label='Media (5-9)'),
        mpatches.Patch(color=COLORES["baja"], alpha=0.5, label='Baja (1-4)')
    ]
    ax.legend(handles=leyenda, loc='upper left', fontsize=9, framealpha=0.9)

    ax.set_aspect('equal')
    ax.grid(True, alpha=0.2)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"Matriz guardada en: {output_path}")


def generar_matriz_svg(riesgos: list[dict], output_path: str, titulo: str = ""):
    """Genera SVG sin dependencias externas."""
    width, height = 700, 600
    margin_left, margin_bottom, margin_top = 100, 60, 50
    cell_w = (width - margin_left - 40) / 5
    cell_h = (height - margin_bottom - margin_top) / 5

    etiquetas_x = ['Muy Bajo', 'Bajo', 'Medio', 'Alto', 'Muy Alto']
    etiquetas_y = ['Muy Improbable', 'Improbable', 'Posible', 'Probable', 'Casi Seguro']

    posiciones = {}
    for r in riesgos:
        key = (r["probabilidad"], r["impacto"])
        posiciones.setdefault(key, []).append(r["id"])

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
        '<style>',
        '  text { font-family: Arial, sans-serif; }',
        '  .title { font-size: 16px; font-weight: bold; fill: #2C3E50; }',
        '  .axis-label { font-size: 12px; font-weight: bold; fill: #2C3E50; }',
        '  .tick-label { font-size: 9px; fill: #555; }',
        '  .cell-sev { font-size: 8px; fill: #999; }',
        '  .risk-id { font-size: 8px; font-weight: bold; fill: #2C3E50; }',
        '</style>',
    ]

    # Título
    titulo_final = titulo or "Matriz de Probabilidad × Impacto"
    svg_parts.append(
        f'<text x="{width/2}" y="30" text-anchor="middle" class="title">{titulo_final}</text>'
    )

    # Celdas
    for pi in range(5):  # probabilidad (filas, de abajo a arriba)
        for ii in range(5):  # impacto (columnas)
            p_val = pi + 1
            i_val = ii + 1
            sev = p_val * i_val
            color = zona_color(p_val, i_val)

            x = margin_left + ii * cell_w
            y = margin_top + (4 - pi) * cell_h  # invertir Y

            svg_parts.append(
                f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" '
                f'fill="{color}" opacity="0.25" stroke="white" stroke-width="2" rx="4"/>'
            )
            # Severidad en esquina
            svg_parts.append(
                f'<text x="{x+cell_w-8}" y="{y+14}" text-anchor="end" class="cell-sev">{sev}</text>'
            )

            # Riesgos en la celda
            key = (p_val, i_val)
            if key in posiciones:
                ids = posiciones[key]
                label = ", ".join(ids[:3])
                if len(ids) > 3:
                    label += f" +{len(ids)-3}"
                svg_parts.append(
                    f'<text x="{x+cell_w/2}" y="{y+cell_h/2+4}" '
                    f'text-anchor="middle" class="risk-id">{label}</text>'
                )

    # Etiquetas X
    svg_parts.append(
        f'<text x="{margin_left + 2.5*cell_w}" y="{height-5}" '
        f'text-anchor="middle" class="axis-label">IMPACTO</text>'
    )
    for ii, label in enumerate(etiquetas_x):
        x = margin_left + ii * cell_w + cell_w / 2
        y = margin_top + 5 * cell_h + 15
        svg_parts.append(
            f'<text x="{x}" y="{y}" text-anchor="middle" class="tick-label">{ii+1} - {label}</text>'
        )

    # Etiquetas Y
    svg_parts.append(
        f'<text x="15" y="{margin_top + 2.5*cell_h}" text-anchor="middle" '
        f'class="axis-label" transform="rotate(-90, 15, {margin_top + 2.5*cell_h})">'
        f'PROBABILIDAD</text>'
    )
    for pi, label in enumerate(etiquetas_y):
        y = margin_top + (4 - pi) * cell_h + cell_h / 2 + 4
        svg_parts.append(
            f'<text x="{margin_left-8}" y="{y}" text-anchor="end" class="tick-label">'
            f'{pi+1} - {label}</text>'
        )

    svg_parts.append('</svg>')
    svg_content = '\n'.join(svg_parts)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)
    print(f"Matriz SVG guardada en: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Generar matriz visual de riesgos")
    parser.add_argument("--input", required=True, help="Ruta al JSON de riesgos")
    parser.add_argument("--output", required=True, help="Ruta de salida (PNG o SVG)")
    parser.add_argument("--format", choices=["png", "svg"], default="png",
                        help="Formato de salida")
    parser.add_argument("--titulo", default="", help="Título personalizado")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        riesgos = json.load(f)

    if args.format == "svg" or args.output.endswith(".svg"):
        generar_matriz_svg(riesgos, args.output, args.titulo)
    else:
        generar_matriz_png(riesgos, args.output, args.titulo)


if __name__ == "__main__":
    main()
