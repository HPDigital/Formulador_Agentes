#!/usr/bin/env python3
"""CLI para el Agente A05b — Estrategia Seleccionada."""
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

from agent import AgentEstrategiaSeleccionada
from canonical_keys import K
from data_store import DataStore
from validate import validate


def main():
    parser = argparse.ArgumentParser(description='Agente A05b: Estrategia Seleccionada')
    parser.add_argument('--project-id', default='default')
    parser.add_argument('--data-dir', default='./data')
    parser.add_argument('--input-json', help='JSON con inputs')
    parser.add_argument('--import-from', help='Importar datos canonicos')
    parser.add_argument('--export', action='store_true')
    parser.add_argument('--interactive', action='store_true')
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()

    store = DataStore(args.data_dir)
    agent = AgentEstrategiaSeleccionada(store)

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
        print(json.dumps(store.export_project(args.project_id), ensure_ascii=False, indent=2))
        return

    # Validate only mode
    if args.validate_only:
        canonical = store.get_all_canonical(args.project_id)
        report = validate(canonical)
        if report['blocking_errors']:
            print('ERRORES BLOQUEANTES:')
            for e in report['blocking_errors']:
                print(f'  - {e}')
        if report['warnings']:
            print('WARNINGS:')
            for w in report['warnings']:
                print(f'  - {w}')
        if report['passed']:
            print('VALIDACIONES OK:')
            for p in report['passed']:
                print(f'  + {p}')
        sys.exit(1 if report['blocking_errors'] else 0)

    # Check readiness
    if not agent.is_ready(args.project_id):
        missing = agent.get_missing_requirements(args.project_id)
        print(f'ADVERTENCIA: Faltan datos upstream (busqueda semantica): {missing}')
        print('Continuando con datos disponibles...\n')

    # Interactive mode
    if args.interactive:
        print('\n=== Agente A05b: Estrategia Seleccionada ===\n')
        upstream = store.get_keys(args.project_id, agent.REQUIRES)
        print(f'Objetivo central: {upstream.get("OBJ_001", "N/A")[:80]}...')
        md_count = sum(1 for i in range(1, 6) if upstream.get(f'OBJ_MD_0{i}'))
        print(f'Medios directos disponibles: {md_count}')
        print('\nAnalizando estrategias con IA...\n')

    # Execute
    result = agent.execute(args.project_id)

    # Save results
    if result.get('canonical_data'):
        store.save_enriched_batch(
            args.project_id, result['canonical_data'],
            K.METADATA, agent.AGENT_ID, allowed_keys=agent.PRODUCES,
        )
        if not result['success']:
            print(f'ADVERTENCIA: Datos guardados con errores de validacion:')
            for e in result.get('errors', []):
                print(f'  ! {e}')

        # Escribir memoria RAG de 2 niveles (incluso con errores parciales)
        if hasattr(agent, 'build_memory_entry'):
            memory_entry = agent.build_memory_entry(args.project_id, result)
            store.write_agent_memory(args.project_id, memory_entry, agent.MEMORY_FILENAME)

        if result.get('warnings'):
            print(f'A05b guardado con {len(result["warnings"])} warnings:')
            for w in result['warnings']:
                print(f'  - {w}')

    # Log execution
    store.log_execution(
        args.project_id, agent.AGENT_ID, result['success'],
        len(result.get('canonical_data', {})), result.get('tokens_used', 0),
        result.get('latency_ms', 0), result.get('errors', []),
        result.get('warnings', []),
    )

    # Interactive summary
    if args.interactive and result['success']:
        cd = result['canonical_data']
        print('\nESTRATEGIA SELECCIONADA:')
        print(f'  Nombre: {cd.get("EST_SELECCIONADA_NOMBRE", "")}')
        print(f'  ID: {cd.get("EST_SELECCIONADA_ID", "")}')
        print(f'  Resumen: {cd.get("EST_SELECCIONADA_RESUMEN", "")}')
        if cd.get('EST_LOGICA_OG'):
            print(f'\n  OG: {cd["EST_LOGICA_OG"]}')
        if cd.get('EST_LOGICA_OE'):
            print(f'  OE: {cd["EST_LOGICA_OE"]}')
        print()

    # Output result
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
