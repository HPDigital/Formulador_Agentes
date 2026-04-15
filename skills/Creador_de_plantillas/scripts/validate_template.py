#!/usr/bin/env python3
"""
validate_template.py
Valida una plantilla DOCX contra los estandares del skill Creador_de_plantillas.
Detecta los 6 anti-patrones criticos.

Uso:
    python validate_template.py plantilla.docx [--verbose]
"""

import sys
import json
from pathlib import Path
from collections import Counter

try:
    from docx import Document
except ImportError:
    print("ERROR: pip install python-docx")
    sys.exit(1)


def validate_template(docx_path, verbose=False):
    doc = Document(docx_path)
    results = {
        "archivo": docx_path,
        "total_parrafos": len(doc.paragraphs),
        "total_tablas": len(doc.tables),
        "fallas": [],
        "advertencias": [],
        "metricas": {}
    }

    # Anti-patron 1: Tablas de volcado (>50 filas)
    tablas_volcado = []
    for i, t in enumerate(doc.tables):
        if len(t.rows) > 50:
            tablas_volcado.append({
                "tabla": i + 1,
                "filas": len(t.rows),
                "columnas": len(t.columns),
                "header": [c.text[:30] for c in t.rows[0].cells]
            })
    if tablas_volcado:
        results["fallas"].append({
            "tipo": "TABLA_VOLCADO",
            "gravedad": "CRITICA",
            "detalle": f"{len(tablas_volcado)} tabla(s) con >50 filas (probable dump de memoria)",
            "tablas": tablas_volcado
        })

    # Anti-patron 2: RAG copy-paste
    rag2_blocks = []
    rag1_blocks = []
    for p in doc.paragraphs:
        if 'RAG_ETAPA_2' in p.text or 'BUSCAR_EN_MEMORIA' in p.text:
            rag2_blocks.append(p.text.strip())
        if 'RAG_ETAPA_1' in p.text:
            rag1_blocks.append(p.text.strip())

    if rag2_blocks:
        unique_rag2 = set(rag2_blocks)
        ratio = len(unique_rag2) / len(rag2_blocks)
        results["metricas"]["rag2_total"] = len(rag2_blocks)
        results["metricas"]["rag2_unicos"] = len(unique_rag2)
        results["metricas"]["rag2_ratio_unicidad"] = round(ratio, 2)

        if ratio < 0.7:
            counter = Counter(rag2_blocks)
            most_common = counter.most_common(3)
            results["fallas"].append({
                "tipo": "RAG_COPY_PASTE",
                "gravedad": "CRITICA",
                "detalle": f"Solo {ratio:.0%} de bloques RAG son unicos ({len(unique_rag2)}/{len(rag2_blocks)})",
                "mas_repetidos": [{"texto": t[:100], "repeticiones": c} for t, c in most_common]
            })
    else:
        results["advertencias"].append({
            "tipo": "SIN_RAG",
            "detalle": "No se encontraron bloques RAG_ETAPA_2 ni BUSCAR_EN_MEMORIA"
        })

    # Anti-patron 3: Sin RAG de 2 etapas
    if rag2_blocks and not rag1_blocks:
        results["advertencias"].append({
            "tipo": "SIN_RAG_2_ETAPAS",
            "detalle": f"Hay {len(rag2_blocks)} bloques de busqueda pero sin RAG_ETAPA_1_FILTRO"
        })
    results["metricas"]["rag1_total"] = len(rag1_blocks)

    # Anti-patron 4: Headings corruptos
    headings_corruptos = []
    for p in doc.paragraphs:
        if p.style and 'Heading' in str(p.style.style_id):
            if len(p.text) > 200:
                headings_corruptos.append({
                    "estilo": str(p.style.style_id),
                    "texto": p.text[:100] + "..."
                })
    if headings_corruptos:
        results["fallas"].append({
            "tipo": "HEADING_CORRUPTO",
            "gravedad": "ALTA",
            "detalle": f"{len(headings_corruptos)} heading(s) con texto >200 caracteres",
            "headings": headings_corruptos[:5]
        })

    # Anti-patron 5: Tablas sin variedad de columnas
    if doc.tables:
        col_counts = Counter(len(t.columns) for t in doc.tables)
        results["metricas"]["distribucion_columnas"] = dict(col_counts)
        if len(col_counts) == 1 and len(doc.tables) > 3:
            results["advertencias"].append({
                "tipo": "TABLAS_SIN_VARIEDAD",
                "detalle": f"Todas las {len(doc.tables)} tablas tienen {list(col_counts.keys())[0]} columnas"
            })
        max_rows = max(len(t.rows) for t in doc.tables)
        results["metricas"]["max_filas_tabla"] = max_rows

    # Anti-patron 6: Instrucciones genericas
    generic_instructions = 0
    for p in doc.paragraphs:
        if 'INSTRUCCION_REDACCION' in p.text:
            if 'utilizando los datos de la memoria central' in p.text and \
               'Mantener lenguaje tecnico PCM' in p.text:
                generic_instructions += 1
    if generic_instructions > 3:
        results["fallas"].append({
            "tipo": "INSTRUCCION_GENERICA",
            "gravedad": "MEDIA",
            "detalle": f"{generic_instructions} secciones con instruccion generica copy-paste"
        })

    # Resumen
    results["resumen"] = {
        "fallas_criticas": sum(1 for f in results["fallas"] if f.get("gravedad") == "CRITICA"),
        "fallas_altas": sum(1 for f in results["fallas"] if f.get("gravedad") == "ALTA"),
        "fallas_medias": sum(1 for f in results["fallas"] if f.get("gravedad") == "MEDIA"),
        "advertencias": len(results["advertencias"]),
        "aprobado": len(results["fallas"]) == 0
    }
    return results


def print_results(results, verbose=False):
    print(f"\n{'='*60}")
    print(f"  VALIDACION DE PLANTILLA: {results['archivo']}")
    print(f"{'='*60}")
    print(f"  Parrafos: {results['total_parrafos']}")
    print(f"  Tablas: {results['total_tablas']}")
    if results["metricas"]:
        print(f"\n  Metricas:")
        for k, v in results["metricas"].items():
            print(f"    {k}: {v}")
    if results["fallas"]:
        print(f"\n  {'!'*40}")
        print(f"  FALLAS ENCONTRADAS: {len(results['fallas'])}")
        print(f"  {'!'*40}")
        for f in results["fallas"]:
            print(f"\n  [{f['gravedad']}] {f['tipo']}")
            print(f"     {f['detalle']}")
            if verbose and "tablas" in f:
                for t in f["tablas"]:
                    print(f"     -> Tabla {t['tabla']}: {t['filas']}x{t['columnas']} headers={t['header']}")
    if results["advertencias"]:
        print(f"\n  Advertencias: {len(results['advertencias'])}")
        for a in results["advertencias"]:
            print(f"  WARN {a['tipo']}: {a['detalle']}")
    r = results["resumen"]
    status = "APROBADA" if r["aprobado"] else "NO APROBADA"
    print(f"\n  Resultado: {status}")
    print(f"  Fallas criticas: {r['fallas_criticas']}, altas: {r['fallas_altas']}, medias: {r['fallas_medias']}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python validate_template.py plantilla.docx [--verbose]")
        sys.exit(1)
    docx_path = sys.argv[1]
    verbose = "--verbose" in sys.argv
    if not Path(docx_path).exists():
        print(f"ERROR: Archivo no encontrado: {docx_path}")
        sys.exit(1)
    results = validate_template(docx_path, verbose)
    print_results(results, verbose)
    report_path = Path(docx_path).stem + "_validacion.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Reporte JSON guardado en: {report_path}")
