#!/usr/bin/env python3
"""CLI para el Agente A07 — Operacionalizacion de Variables."""
import argparse
import json
import sys
import os
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from agent import AgentOperacionalizacion
from canonical_keys import K
from data_store import DataStore


def main():
    parser = argparse.ArgumentParser(description='Agente A07: Operacionalizacion de Variables')
    parser.add_argument('--project-id', default='default')
    parser.add_argument('--data-dir', default='./data')
    parser.add_argument('--input-json', help='JSON con inputs')
    parser.add_argument('--import-from', help='Importar datos canonicos')
    parser.add_argument('--export', action='store_true')
    parser.add_argument('--interactive', action='store_true')
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()

    store = DataStore(args.data_dir)
    agent = AgentOperacionalizacion(store)

    if args.import_from:
        with open(args.import_from, 'r', encoding='utf-8') as f:
            imported = json.load(f)
        if 'canonical' in imported:
            imported = imported['canonical']
        store.import_canonical(args.project_id, imported)
        print(f'Importados {len(imported)} datos canonicos')

    if args.export:
        print(json.dumps(store.export_project(args.project_id), ensure_ascii=False, indent=2))
        return

    if args.input_json:
        with open(args.input_json, 'r', encoding='utf-8') as f:
            user_inputs = json.load(f)
    elif args.interactive:
        user_inputs = {}
        questions = agent.get_questions()
        if questions:
            print(f'\n=== Agente A07: Operacionalizacion de Variables ===\n')
            for q in questions:
                req = ' (REQUERIDO)' if q['required'] else ' (opcional)'
                if q.get('help_text'):
                    print(f"  {q['help_text']}")
                val = input(f"{q['label']}{req}: ").strip()
                if val:
                    user_inputs[q['field_key']] = val
        else:
            print('Este agente no requiere input del usuario.')
    else:
        user_inputs = {}

    if args.validate_only:
        canonical = store.get_all_canonical(args.project_id)
        errors = agent.validate(canonical)
        if errors:
            for e in errors:
                print(f'  ERROR: {e}')
            sys.exit(1)
        print('Validacion OK')
        return

    # Check readiness
    if not agent.is_ready(args.project_id):
        missing = agent.get_missing_requirements(args.project_id)
        print(f'ERROR: Faltan datos upstream: {missing}')
        print('Use --import-from para importar datos de agentes anteriores')
        sys.exit(1)

    result = agent.execute(args.project_id, user_inputs)

    if result['success']:
        store.save_enriched_batch(
            args.project_id, result['canonical_data'],
            K.METADATA, agent.AGENT_ID, allowed_keys=agent.PRODUCES
        )

        # Escribir memoria RAG de 2 niveles
        memory_entry = agent.build_memory_entry(args.project_id, result)
        store.write_agent_memory(args.project_id, memory_entry, agent.MEMORY_FILENAME)

    store.log_execution(
        args.project_id, agent.AGENT_ID, result['success'],
        len(result['canonical_data']), result.get('tokens_used', 0),
        result.get('latency_ms', 0), result.get('errors', []),
        result.get('warnings', [])
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
