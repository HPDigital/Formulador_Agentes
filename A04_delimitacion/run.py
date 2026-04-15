#!/usr/bin/env python3
"""CLI para el Agente A03 — Delimitacion."""
import argparse
import json
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# --- Encoding seguro (portable: funciona sin shared/) ---
try:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from shared import configure_encoding
    configure_encoding()
except ImportError:
    pass  # Agente portable: funciona sin shared/

load_dotenv()

from agent import AgentDelimitacion
from canonical_keys import K
from data_store import DataStore


def main():
    parser = argparse.ArgumentParser(description='Agente A03: Delimitacion')
    parser.add_argument('--project-id', default='default', help='ID del proyecto')
    parser.add_argument('--data-dir', default='./data', help='Directorio de datos')
    parser.add_argument('--input-json', help='Archivo JSON con inputs del usuario')
    parser.add_argument('--import-from', help='Importar datos canonicos de otro agente (archivo JSON)')
    parser.add_argument('--export', action='store_true', help='Exportar datos canonicos')
    parser.add_argument('--interactive', action='store_true', help='Modo interactivo')
    parser.add_argument('--validate-only', action='store_true', help='Solo validar sin ejecutar')
    args = parser.parse_args()

    store = DataStore(args.data_dir)
    agent = AgentDelimitacion(store)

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
        print('Use --import-from para importar datos de A01 primero.')
        print('Continuando sin datos upstream...\n')

    # Get user inputs
    if args.input_json:
        with open(args.input_json, 'r', encoding='utf-8') as f:
            user_inputs = json.load(f)
    elif args.interactive:
        user_inputs = {}
        questions = agent.get_questions()
        print('\n=== Agente A03: Delimitacion ===\n')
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
    result = agent.execute(args.project_id, user_inputs)

    # Save results
    if result.get('canonical_data'):
        store.save_enriched_batch(args.project_id, result['canonical_data'],
                              K.METADATA, agent.AGENT_ID, allowed_keys=agent.PRODUCES)
        if not result['success']:
            print(f'ADVERTENCIA: Datos guardados con errores de validacion:')
            for e in result.get('errors', []):
                print(f'  ! {e}')

        # Escribir memoria RAG de 2 niveles (incluso con errores parciales)
        if hasattr(agent, 'build_memory_entry'):
            memory_entry = agent.build_memory_entry(args.project_id, result)
            store.write_agent_memory(args.project_id, memory_entry, agent.MEMORY_FILENAME)

    # Log execution
    store.log_execution(
        args.project_id, agent.AGENT_ID, result['success'],
        len(result['canonical_data']), result.get('tokens_used', 0),
        result.get('latency_ms', 0), result.get('errors', []),
        result.get('warnings', [])
    )

    # Output result
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
