#!/usr/bin/env python3
"""CLI para el Agente A13 — Redactor de documento Word desde plantilla."""
import argparse
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

# --- Encoding seguro (resuelto internamente) ---
import io
if hasattr(sys.stdout, 'buffer'):
    _enc = getattr(sys.stdout, 'encoding', '') or ''
    if 'utf' not in _enc.lower():
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

load_dotenv()

from agent import AgentRedactor
from data_store import DataStore


def main():
    parser = argparse.ArgumentParser(description='Agente A13: Redactor (plantilla .docx)')
    parser.add_argument('--project-id', default='default', help='ID del proyecto')
    parser.add_argument('--data-dir', default='./data', help='Directorio de datos')
    parser.add_argument('--import-from', help='Importar datos canonicos de otro agente')
    parser.add_argument('--template', required=False,
                        help='Ruta a la plantilla .docx (obligatorio para generar)')
    parser.add_argument('--output', required=False,
                        help='Ruta del documento .docx de salida')
    parser.add_argument('--sections-filter', default='',
                        help='Filtrar secciones por palabras clave (separadas por coma)')
    parser.add_argument('--format-instructions', default='',
                        help='Instrucciones de formato de la convocatoria (ej: "Arial 10, margenes 2cm, espacio simple, max 3.5 paginas")')
    parser.add_argument('--excel-marco-logico', default='',
                        help='Ruta a plantilla Excel A.2 Marco Logico (.xlsx)')
    parser.add_argument('--excel-presupuesto', default='',
                        help='Ruta a plantilla Excel A.3 Presupuesto (.xlsx)')
    parser.add_argument('--excel-output-dir', default='',
                        help='Directorio de salida para archivos Excel')
    parser.add_argument('--export', action='store_true', help='Exportar datos canonicos')
    parser.add_argument('--interactive', action='store_true', help='Modo interactivo')
    args = parser.parse_args()

    store = DataStore(args.data_dir)
    agent = AgentRedactor(store)

    # Import upstream data
    if args.import_from:
        with open(args.import_from, 'r', encoding='utf-8') as f:
            imported = json.load(f)
        if 'canonical' in imported:
            imported = imported['canonical']
        store.import_canonical(args.project_id, imported)
        print(f'Importados {len(imported)} datos canonicos')

    # Export mode
    if args.export:
        data = store.export_project(args.project_id)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    # === Excel mode: Marco Lógico y/o Presupuesto ===
    if args.excel_marco_logico or args.excel_presupuesto:
        from excel_writer import generate_excel
        canonical = store.get_all_canonical(args.project_id)
        out_dir = args.excel_output_dir or str(Path('./data') / f'project_{args.project_id}')
        Path(out_dir).mkdir(parents=True, exist_ok=True)

        if args.excel_marco_logico:
            out_ml = str(Path(out_dir) / 'A2_Marco_Logico_llenado.xlsx')
            print(f'\n=== Llenando A.2 Marco Logico ===')
            print(f'Plantilla: {args.excel_marco_logico}')
            result_ml = generate_excel(args.excel_marco_logico, out_ml, canonical, 'marco_logico')
            if result_ml['success']:
                print(f'Guardado: {out_ml}')
            else:
                print(f'ERROR: {result_ml["errors"]}')
            for w in result_ml.get('warnings', []):
                print(f'  ! {w}')

        if args.excel_presupuesto:
            out_pr = str(Path(out_dir) / 'A3_Presupuesto_llenado.xlsx')
            print(f'\n=== Llenando A.3 Presupuesto ===')
            print(f'Plantilla: {args.excel_presupuesto}')
            result_pr = generate_excel(args.excel_presupuesto, out_pr, canonical, 'presupuesto')
            if result_pr['success']:
                print(f'Guardado: {out_pr}')
            else:
                print(f'ERROR: {result_pr["errors"]}')
            for w in result_pr.get('warnings', []):
                print(f'  ! {w}')

        if not args.template:
            return  # Solo Excel, sin .docx

    # Determine template path
    template_path = args.template
    if not template_path and args.interactive:
        template_path = input('Ruta a la plantilla .docx: ').strip()

    if not template_path:
        print('ERROR: Se requiere --template <ruta.docx> o --excel-marco-logico/--excel-presupuesto')
        sys.exit(1)

    if not Path(template_path).exists():
        print(f'ERROR: Plantilla no encontrada: {template_path}')
        sys.exit(1)

    # Determine output path
    output_path = args.output
    if not output_path:
        output_dir = Path('./data') / f'project_{args.project_id}'
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = str(output_dir / f'documento_{args.project_id}.docx')

    # Build user inputs
    user_inputs = {
        'template_path': template_path,
        'output_path': output_path,
        'sections_filter': args.sections_filter,
        'format_instructions': args.format_instructions,
    }

    # Execute
    print(f'\n=== Agente A13: Redactor ===')
    print(f'Plantilla: {template_path}')
    print(f'Salida: {output_path}')
    if args.sections_filter:
        print(f'Filtro: {args.sections_filter}')
    print(f'Procesando...\n')

    result = agent.execute(args.project_id, user_inputs)

    # Log execution
    store.log_execution(
        args.project_id, agent.AGENT_ID, result['success'],
        0, result.get('tokens_used', 0),
        result.get('latency_ms', 0),
        result.get('errors', []),
        result.get('warnings', [])
    )

    # Report
    doc_info = result.get('document', {})
    generated = doc_info.get('sections_generated', [])
    skipped = doc_info.get('sections_skipped', [])

    print(f'\n{"="*60}')
    print(f'  RESULTADO')
    print(f'{"="*60}')
    print(f'  Secciones generadas: {len(generated)} de {doc_info.get("total_placeholders", 0)}')
    print(f'  Tokens usados: {result.get("tokens_used", 0):,}')
    print(f'  Tiempo: {result.get("latency_ms", 0) / 1000:.1f}s')

    if generated:
        print(f'\n  Generadas:')
        for s in generated:
            print(f'    + {s}')

    if skipped:
        print(f'\n  Sin datos (saltadas):')
        for s in skipped:
            print(f'    - {s}')

    if result.get('warnings'):
        print(f'\n  Advertencias:')
        for w in result['warnings']:
            print(f'    ! {w}')

    if result['success']:
        print(f'\n  Documento guardado en: {doc_info.get("output_path", output_path)}')
    else:
        print(f'\n  ERROR: No se generaron secciones')
        for e in result.get('errors', []):
            print(f'    {e}')

    print(f'{"="*60}\n')
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
