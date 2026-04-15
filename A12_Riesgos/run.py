#!/usr/bin/env python3
"""CLI para el Agente A12 — Riesgos."""
import argparse
import json
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from agent import AgentRiesgos
from data_store import DataStore


def main():
    parser = argparse.ArgumentParser(description='Agente A12: Analisis de Riesgos')
    parser.add_argument('--project-id', default='default', help='ID del proyecto')
    parser.add_argument('--data-dir', default='./data', help='Directorio de datos')
    parser.add_argument('--input-json', help='Archivo JSON con inputs del usuario')
    parser.add_argument('--import-from', help='Importar datos canonicos de otro agente (archivo JSON)')
    parser.add_argument('--export', action='store_true', help='Exportar datos canonicos')
    parser.add_argument('--interactive', action='store_true', help='Modo interactivo')
    parser.add_argument('--validate-only', action='store_true', help='Solo validar sin ejecutar')
    parser.add_argument('--generate-matrix', action='store_true',
                        help='Generar imagen de la matriz de riesgos (requiere matplotlib)')
    args = parser.parse_args()

    store = DataStore(args.data_dir)
    agent = AgentRiesgos(store)

    # Import upstream data if provided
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

    # Check readiness
    if not agent.is_ready(args.project_id):
        missing = agent.get_missing_requirements(args.project_id)
        print(f'ADVERTENCIA: Faltan datos upstream: {missing}')
        print('Use --import-from o --interactive para proporcionarlos.')
        print('Continuando sin datos upstream...\n')

    # Get user inputs
    if args.input_json:
        with open(args.input_json, 'r', encoding='utf-8') as f:
            user_inputs = json.load(f)
    elif args.interactive:
        user_inputs = {}
        questions = agent.get_questions()
        print('\n=== Agente A12: Analisis de Riesgos ===\n')
        for q in questions:
            required = ' (REQUERIDO)' if q['required'] else ' (opcional)'
            if q.get('help_text'):
                print(f"  {q['help_text']}")
            if q['field_type'] == 'textarea':
                print(f"{q['label']}{required}:")
                print('  (Escriba el texto. Termine con una linea vacia)')
                lines = []
                while True:
                    line = input()
                    if line == '':
                        break
                    lines.append(line)
                val = '\n'.join(lines)
            elif q['field_type'] == 'number':
                val = input(f"{q['label']}{required}: ").strip()
            else:
                val = input(f"{q['label']}{required}: ").strip()
            if val:
                user_inputs[q['field_key']] = val
        print()
    else:
        user_inputs = {}

    # Validate only mode
    if args.validate_only:
        canonical = store.get_all_canonical(args.project_id)
        errors = agent.validate(canonical)
        if errors:
            print('ERRORES DE VALIDACION:')
            for e in errors:
                print(f'  - {e}')
            sys.exit(1)
        else:
            print('Validacion OK')
            return

    # Execute
    print('Ejecutando analisis de riesgos (7 pasos)...')
    print('Esto puede tomar 1-2 minutos.\n')
    result = agent.execute(args.project_id, user_inputs)

    # Save results
    if result['success']:
        agent.save_results(args.project_id, result)

        # Escribir memoria RAG de 2 niveles
        memory_entry = agent.build_memory_entry(args.project_id, result)
        store.write_agent_memory(args.project_id, memory_entry, agent.MEMORY_FILENAME)

        print(f"Analisis completado. {len(result['canonical_data'])} claves guardadas.")

        # Show summary
        canonical = result['canonical_data']
        from canonical_keys import K
        ier_data = canonical.get(K.RISK_EXPOSURE_INDEX, {})
        register = canonical.get(K.RISK_REGISTER, [])
        emv = canonical.get(K.RISK_EMV_ANALYSIS, {})

        print(f"\n{'='*60}")
        print(f"  RESUMEN DEL ANALISIS DE RIESGOS")
        print(f"{'='*60}")
        print(f"  Riesgos identificados: {len(register)}")
        if ier_data:
            print(f"  IER: {ier_data.get('ier', 'N/D')}%")
            print(f"  Nivel: {ier_data.get('interpretacion', 'N/D')}")
        zonas = emv.get('distribucion_zonas', {})
        if zonas:
            print(f"\n  Distribucion:")
            print(f"    Critica: {zonas.get('Critica', 0)}")
            print(f"    Alta:    {zonas.get('Alta', 0)}")
            print(f"    Media:   {zonas.get('Media', 0)}")
            print(f"    Baja:    {zonas.get('Baja', 0)}")
        if emv.get('contingencia_total'):
            print(f"\n  Contingencia sugerida: EUR {emv['contingencia_total']:,.2f}")
            if emv.get('pct_contingencia'):
                print(f"  % del presupuesto: {emv['pct_contingencia']}%")
        print(f"{'='*60}")

        # Generate matrix image if requested
        if args.generate_matrix and register:
            _generate_matrix_image(args.project_id, register, args.data_dir)

    else:
        print('ERROR en el analisis:')
        for e in result.get('errors', []):
            print(f'  - {e}')

    if result.get('warnings'):
        print('\nADVERTENCIAS:')
        for w in result['warnings']:
            print(f'  - {w}')

    # Log execution
    store.log_execution(
        args.project_id, agent.AGENT_ID, result['success'],
        len(result.get('canonical_data', {})),
        result.get('tokens_used', 0),
        result.get('latency_ms', 0),
        result.get('errors', []),
        result.get('warnings', [])
    )

    sys.exit(0 if result['success'] else 1)


def _generate_matrix_image(project_id: str, register: list, data_dir: str):
    """Genera la imagen de la matriz usando el script externo."""
    import tempfile
    scripts_dir = Path(__file__).resolve().parent / 'scripts'
    script = scripts_dir / 'generar_matriz_visual.py'

    if not script.exists():
        print('Script de matriz no encontrado.')
        return

    # Write register to temp file
    riesgos_for_script = [
        {
            'id': r.get('id', ''),
            'probabilidad': r.get('probabilidad', 1),
            'impacto': r.get('impacto', 1),
        }
        for r in register
    ]

    output_dir = Path(data_dir) / f'project_{project_id}'
    output_dir.mkdir(parents=True, exist_ok=True)

    tmp_input = output_dir / 'riesgos_temp.json'
    with open(tmp_input, 'w', encoding='utf-8') as f:
        json.dump(riesgos_for_script, f)

    # Try SVG first (no matplotlib needed)
    output_svg = output_dir / 'matriz_riesgos.svg'
    try:
        import subprocess
        subprocess.run(
            [sys.executable, str(script),
             '--input', str(tmp_input),
             '--output', str(output_svg),
             '--format', 'svg'],
            check=True, capture_output=True
        )
        print(f'\n  Matriz SVG: {output_svg}')
    except Exception as e:
        print(f'\n  Error generando matriz: {e}')
    finally:
        tmp_input.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
