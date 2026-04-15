#!/usr/bin/env python3
"""CLI para el Agente A04 — Arbol de Problemas."""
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

from agent import AgentArbolProblemas
from canonical_keys import K
from data_store import DataStore
from validate import validate


def main():
    parser = argparse.ArgumentParser(description='Agente A04: Arbol de Problemas')
    parser.add_argument('--project-id', default='default', help='ID del proyecto')
    parser.add_argument('--data-dir', default='./data', help='Directorio de datos')
    parser.add_argument('--input-json', help='Archivo JSON con datos upstream adicionales')
    parser.add_argument('--import-from', help='Importar datos canonicos de otro agente (archivo JSON)')
    parser.add_argument('--export', action='store_true', help='Exportar datos canonicos')
    parser.add_argument('--interactive', action='store_true', help='Modo interactivo (muestra progreso)')
    parser.add_argument('--validate-only', action='store_true', help='Solo validar sin ejecutar')
    args = parser.parse_args()

    store = DataStore(args.data_dir)
    agent = AgentArbolProblemas(store)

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
        print(f'ADVERTENCIA: Faltan datos upstream (busqueda semantica): {missing}')
        print('Continuando con datos disponibles...\n')

    # Load additional inputs if provided
    user_inputs = {}
    if args.input_json:
        with open(args.input_json, 'r', encoding='utf-8') as f:
            user_inputs = json.load(f)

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

    # Interactive mode just shows progress
    if args.interactive:
        print('\n=== Agente A04: Arbol de Problemas ===\n')
        upstream = store.get_keys(args.project_id, agent.REQUIRES)
        print(f'Problema central: {upstream.get("DEL_014", "N/A")}')
        print(f'Pais: {upstream.get("PROY_005", "N/A")}')
        print(f'Zona: {upstream.get("DEL_005", "N/A")}')
        print('\nGenerando arbol de problemas con IA...\n')

    # Execute
    result = agent.execute(args.project_id, user_inputs)

    # Save results — guarda si canonical_data presente (puede tener warnings o errores parciales)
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

        if result.get('warnings'):
            print(f'A04 guardado con {len(result["warnings"])} warnings:')
            for w in result['warnings']:
                print(f'  - {w}')

    # Log execution
    store.log_execution(
        args.project_id, agent.AGENT_ID, result['success'],
        len(result['canonical_data']), result.get('tokens_used', 0),
        result.get('latency_ms', 0), result.get('errors', []),
        result.get('warnings', [])
    )

    # Interactive mode: show tree
    if args.interactive and result['success']:
        cd = result['canonical_data']
        print('ARBOL DE PROBLEMAS GENERADO:')
        print(f'\n  PROBLEMA CENTRAL: {cd.get("PROB_PC", "")}')
        print('\n  CAUSAS DIRECTAS:')
        for i in range(1, 6):
            print(f'    CD{i}: {cd.get(f"PROB_CD_0{i}", "")}')
        print('\n  CAUSAS ESTRUCTURALES:')
        for i in range(1, 6):
            print(f'    CE{i}: {cd.get(f"PROB_CE_0{i}", "")}')
        print('\n  CONSECUENCIAS DIRECTAS:')
        for i in range(1, 6):
            print(f'    CSD{i}: {cd.get(f"PROB_CSD_0{i}", "")}')
        print('\n  CONSECUENCIAS INDIRECTAS:')
        for i in range(1, 6):
            print(f'    CSI{i}: {cd.get(f"PROB_CSI_0{i}", "")}')
        print()

    # Output result
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
