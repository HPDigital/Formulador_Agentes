#!/usr/bin/env python3
"""CLI para el Agente A11 — BudgetLogic v2.

Pipeline de presupuestacion en 4 etapas con HITL.
"""
import argparse
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Agregar directorio del agente al path para imports relativos
sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent import AgentPresupuesto
from canonical_keys import K
from data_store import DataStore


def main():
    parser = argparse.ArgumentParser(
        description='Agente A11: BudgetLogic v2 — Presupuestacion basada en Marco Logico',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Ejemplos:
  # Pipeline completo (para en cada HITL)
  python run.py --project-id X --generate

  # Ejecutar solo una etapa
  python run.py --project-id X --stage 2

  # Revisar datos de una etapa
  python run.py --project-id X --review etapa1

  # Aprobar etapa y continuar
  python run.py --project-id X --approve etapa1

  # Generar Excel final
  python run.py --project-id X --export

  # Solo validar consistencia
  python run.py --project-id X --validate

  # Importar datos upstream
  python run.py --project-id X --import-from ../A09_matriz_actores/data/project_X/canonical.json

  # Pipeline sin HITL (auto-approve)
  python run.py --project-id X --generate --auto-approve
""")

    parser.add_argument('--project-id', default='default', help='ID del proyecto')
    parser.add_argument('--data-dir', default='./data', help='Directorio de datos')

    # Modos de operacion
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--generate', action='store_true',
                       help='Ejecutar pipeline completo (para en cada HITL)')
    group.add_argument('--stage', type=int, choices=[1, 2, 3, 4],
                       help='Ejecutar desde una etapa especifica')
    group.add_argument('--review', type=str,
                       choices=['etapa1', 'etapa2', 'etapa3', 'etapa4'],
                       help='Mostrar datos de una etapa para revision')
    group.add_argument('--approve', type=str,
                       choices=['etapa1', 'etapa2', 'etapa3', 'etapa4'],
                       help='Aprobar una etapa y continuar')
    group.add_argument('--export', action='store_true',
                       help='Generar Excel final')
    group.add_argument('--validate', action='store_true',
                       help='Solo validar consistencia')
    group.add_argument('--validate-only', action='store_true',
                       help='Solo validar (alias)')
    group.add_argument('--interactive', action='store_true',
                       help='Modo interactivo (alias de --generate --auto-approve)')

    parser.add_argument('--import-from',
                        help='Importar datos canonicos de otro agente')
    parser.add_argument('--auto-approve', action='store_true',
                        help='No esperar aprobacion HITL')
    parser.add_argument('--input-json',
                        help='Archivo JSON con inputs del usuario')

    args = parser.parse_args()
    store = DataStore(args.data_dir)

    # ── Import upstream ──
    if args.import_from:
        with open(args.import_from, 'r', encoding='utf-8') as f:
            imported = json.load(f)
        if 'canonical' in imported:
            imported = imported['canonical']
        count = store.import_canonical(args.project_id, imported)
        print(f'Importados {count} datos canonicos')
        if not any([args.generate, args.stage, args.export,
                    args.interactive, args.validate, args.validate_only]):
            return

    # ── Review mode ──
    if args.review:
        from orchestrator import Orchestrator
        orch = Orchestrator(store)
        orch.show_review(args.project_id, args.review)
        return

    # ── Approve mode ──
    if args.approve:
        from orchestrator import Orchestrator
        orch = Orchestrator(store)
        orch.approve_stage(args.project_id, args.approve)

        # Continuar pipeline desde la siguiente etapa
        stage_num = int(args.approve[-1])
        if stage_num < 4:
            next_stage = stage_num + 1
            print(f'\nContinuando pipeline desde etapa {next_stage}...')
            _run_pipeline(store, args.project_id, next_stage, args.auto_approve)
        elif stage_num == 4:
            print('\nTodas las etapas aprobadas. Puede generar el Excel:')
            print(f'  python run.py --project-id {args.project_id} --export')
        return

    # ── Export mode (Excel) ──
    if args.export:
        from orchestrator import Orchestrator
        ai = _get_ai_service()
        orch = Orchestrator(store, ai)
        try:
            filepath = orch.generate_excel(args.project_id)
            print(f'\nExcel generado: {filepath}')
        except ValueError as e:
            print(f'Error: {e}', file=sys.stderr)
            sys.exit(1)
        return

    # ── Validate mode ──
    if args.validate or args.validate_only:
        canonical = store.get_all_canonical(args.project_id)
        agent = AgentPresupuesto(store)
        errors = agent.validate(canonical)
        if errors:
            print('ERRORES DE VALIDACION:')
            for e in errors:
                print(f'  - {e}')
            sys.exit(1)
        else:
            print('Validacion OK')
        return

    # ── Generate / Interactive / Stage mode ──
    if args.generate or args.interactive or args.stage:
        start_stage = args.stage or 1
        auto = args.auto_approve or args.interactive
        _run_pipeline(store, args.project_id, start_stage, auto)
        return

    # Default: mostrar help
    parser.print_help()


def _run_pipeline(store, project_id, start_stage, auto_approve):
    """Ejecuta el pipeline de presupuestacion."""
    ai = _get_ai_service()

    from orchestrator import Orchestrator
    orch = Orchestrator(store, ai)

    print(f'\n=== BudgetLogic v2 — Pipeline de Presupuestacion ===')
    print(f'Proyecto: {project_id}')
    print(f'Etapa inicial: {start_stage}')
    print(f'Auto-approve: {"SI" if auto_approve else "NO (HITL activo)"}')
    print()

    result = orch.run_pipeline(
        project_id,
        start_stage=start_stage,
        auto_approve=auto_approve,
    )

    # Guardar canonical si completo
    if result.get('success') and result.get('stage_completed', 0) == 4:
        agent = AgentPresupuesto(store, ai)
        canonical_data = agent._pipeline_to_canonical(result)
        store.save_enriched_batch(
            project_id, canonical_data, K.METADATA,
            agent.AGENT_ID, allowed_keys=agent.PRODUCES
        )

        # Memoria RAG
        agent_result = {'success': True, 'canonical_data': canonical_data,
                        'warnings': result.get('warnings', []),
                        'resumen': agent._build_resumen(canonical_data, result)}
        memory = agent.build_memory_entry(project_id, agent_result)
        store.write_agent_memory(project_id, memory, agent.MEMORY_FILENAME)

        print('\n=== Pipeline completado ===')
        print(f'Tokens usados: {result.get("tokens_used", 0)}')
        print(f'Latencia: {result.get("latency_ms", 0)} ms')

        # Auto-export Excel si pipeline completo
        if auto_approve:
            try:
                filepath = orch.generate_excel(project_id)
                print(f'Excel generado: {filepath}')
            except Exception as e:
                print(f'Error generando Excel: {e}')
    else:
        stage = result.get('stage_completed', 0)
        print(f'\nPipeline pausado en etapa {stage}.')
        if result.get('errors'):
            print('Errores:')
            for e in result['errors']:
                print(f'  - {e}')

    # Log
    store.log_execution(
        project_id, 'A11',
        result.get('success', False),
        len(result.get('acciones', [])) + len(result.get('recursos', [])),
        result.get('tokens_used', 0),
        result.get('latency_ms', 0),
        result.get('errors', []),
        result.get('warnings', []),
    )


def _get_ai_service():
    """Obtiene el servicio de IA configurado."""
    from ai_service import get_ai_service
    return get_ai_service()


if __name__ == '__main__':
    main()
