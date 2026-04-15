"""Orquestador del pipeline BudgetLogic v2.

Coordina las 4 etapas secuenciales con HITL (Human-In-The-Loop)
en cada transicion. Gestiona contratos JSON, validacion Pydantic
y trazabilidad completa.

NO usa LLM directamente.
"""
import json
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

logger = logging.getLogger(__name__)


class Orchestrator:
    """Orquestador del pipeline de presupuestacion en 4 etapas."""

    STAGES = ['etapa1', 'etapa2', 'etapa3', 'etapa4']

    def __init__(self, store, ai_service=None):
        self.store = store
        self.ai = ai_service
        self.trace = []

    def run_pipeline(self, project_id: str,
                     start_stage: int = 1,
                     auto_approve: bool = False) -> dict:
        """Ejecuta el pipeline completo o desde una etapa especifica.

        Args:
            project_id: ID del proyecto
            start_stage: Etapa inicial (1-4)
            auto_approve: Si True, no espera aprobacion HITL

        Returns:
            dict con resultado del pipeline completo
        """
        start_time = time.time()
        result = {
            'success': False,
            'stage_completed': 0,
            'errors': [],
            'warnings': [],
            'tokens_used': 0,
            'acciones': [],
            'recursos': [],
            'items_costeados': [],
            'financial_data': {},
            'validation_issues': [],
        }

        # Cargar contexto del proyecto
        project_context = self._load_project_context(project_id)
        review_dir = self._review_dir(project_id)

        # ── ETAPA 1: Extraccion de acciones ──
        if start_stage <= 1:
            self._log_trace('etapa1', 'start')
            stage1 = self._run_stage1(project_id, project_context)
            result['tokens_used'] += stage1.get('tokens_used', 0)

            if not stage1.get('success'):
                result['errors'].extend(stage1.get('errors', []))
                result['errors'].append('Pipeline detenido en Etapa 1')
                return self._finalize(result, start_time)

            acciones = stage1['acciones']
            result['acciones'] = acciones
            result['warnings'].extend(stage1.get('warnings', []))

            # HITL-1: Guardar para revision
            self._save_review(review_dir, 'etapa1', acciones)
            self._log_trace('etapa1', 'hitl_waiting')

            if not auto_approve:
                if not self._is_approved(review_dir, 'etapa1'):
                    result['stage_completed'] = 1
                    result['success'] = True
                    print('\n=== HITL-1: Acciones listas para revision ===')
                    print(f'Archivo: {review_dir / "etapa1.json"}')
                    print('Revise, edite si necesario, luego ejecute:')
                    print(f'  python run.py --project-id {project_id} --approve etapa1')
                    return self._finalize(result, start_time)
                else:
                    acciones = self._load_review(review_dir, 'etapa1')
                    result['acciones'] = acciones
            self._log_trace('etapa1', 'complete')
        else:
            # Cargar desde review
            acciones = self._load_review(review_dir, 'etapa1')
            if not acciones:
                result['errors'].append('No hay acciones aprobadas de Etapa 1')
                return self._finalize(result, start_time)
            result['acciones'] = acciones

        # Validar contrato Etapa 1
        validation_ok, val_errors = self._validate_stage1(acciones)
        if not validation_ok:
            result['warnings'].extend(val_errors)

        # ── ETAPA 2: Recursos por accion ──
        if start_stage <= 2:
            self._log_trace('etapa2', 'start')
            stage2 = self._run_stage2(project_id, acciones, project_context)
            result['tokens_used'] += stage2.get('tokens_used', 0)

            if not stage2.get('success'):
                result['errors'].extend(stage2.get('errors', []))
                result['errors'].append('Pipeline detenido en Etapa 2')
                return self._finalize(result, start_time)

            recursos = stage2['recursos']
            result['recursos'] = recursos
            result['warnings'].extend(stage2.get('warnings', []))

            # HITL-2
            self._save_review(review_dir, 'etapa2', recursos)
            self._log_trace('etapa2', 'hitl_waiting')

            if not auto_approve:
                if not self._is_approved(review_dir, 'etapa2'):
                    result['stage_completed'] = 2
                    result['success'] = True
                    print('\n=== HITL-2: Recursos listos para revision ===')
                    print(f'Archivo: {review_dir / "etapa2.json"}')
                    print('Revise, edite si necesario, luego ejecute:')
                    print(f'  python run.py --project-id {project_id} --approve etapa2')
                    return self._finalize(result, start_time)
                else:
                    recursos = self._load_review(review_dir, 'etapa2')
                    result['recursos'] = recursos
            self._log_trace('etapa2', 'complete')
        else:
            recursos = self._load_review(review_dir, 'etapa2')
            if not recursos:
                result['errors'].append('No hay recursos aprobados de Etapa 2')
                return self._finalize(result, start_time)
            result['recursos'] = recursos

        # ── ETAPA 3: Precios unitarios ──
        if start_stage <= 3:
            self._log_trace('etapa3', 'start')
            stage3 = self._run_stage3(project_id, recursos, project_context)
            result['tokens_used'] += stage3.get('tokens_used', 0)

            if not stage3.get('success'):
                result['errors'].extend(stage3.get('errors', []))
                result['errors'].append('Pipeline detenido en Etapa 3')
                return self._finalize(result, start_time)

            items_costeados = stage3['items_costeados']
            result['items_costeados'] = items_costeados
            result['warnings'].extend(stage3.get('warnings', []))

            # HITL-3
            self._save_review(review_dir, 'etapa3', items_costeados)
            self._log_trace('etapa3', 'hitl_waiting')

            if not auto_approve:
                if not self._is_approved(review_dir, 'etapa3'):
                    result['stage_completed'] = 3
                    result['success'] = True
                    print('\n=== HITL-3: Precios listos para revision ===')
                    print(f'Archivo: {review_dir / "etapa3.json"}')
                    print('Revise, edite si necesario, luego ejecute:')
                    print(f'  python run.py --project-id {project_id} --approve etapa3')
                    return self._finalize(result, start_time)
                else:
                    items_costeados = self._load_review(review_dir, 'etapa3')
                    result['items_costeados'] = items_costeados
            self._log_trace('etapa3', 'complete')
        else:
            items_costeados = self._load_review(review_dir, 'etapa3')
            if not items_costeados:
                result['errors'].append('No hay items costeados aprobados de Etapa 3')
                return self._finalize(result, start_time)
            result['items_costeados'] = items_costeados

        # ── ETAPA 4: Modelado financiero + Excel ──
        self._log_trace('etapa4', 'start')
        stage4 = self._run_stage4(acciones, items_costeados, project_context)

        financial_data = stage4
        result['financial_data'] = financial_data

        # Validacion completa
        from services.validation_engine import generate_full_validation
        validation_issues = generate_full_validation(
            acciones, recursos, items_costeados,
            duracion_proyecto=int(project_context.get('PROY_004') or 18),
            pais=project_context.get('DEL_001', ''),
        )
        result['validation_issues'] = validation_issues

        # HITL-4
        self._save_review(review_dir, 'etapa4', {
            'totales': financial_data.get('totales', {}),
            'resumen': financial_data.get('resumen', {}),
            'n_validation_issues': len(validation_issues),
            'errors': [i for i in validation_issues if i['tipo'] == 'error'],
        })
        self._log_trace('etapa4', 'hitl_waiting')

        if not auto_approve:
            if not self._is_approved(review_dir, 'etapa4'):
                result['stage_completed'] = 4
                result['success'] = True
                print('\n=== HITL-4: Presupuesto listo para revision final ===')
                print(f'Archivo: {review_dir / "etapa4.json"}')
                print('Revise, luego ejecute:')
                print(f'  python run.py --project-id {project_id} --approve etapa4')
                print(f'  python run.py --project-id {project_id} --export')
                return self._finalize(result, start_time)

        self._log_trace('etapa4', 'complete')
        result['stage_completed'] = 4
        result['success'] = True
        return self._finalize(result, start_time)

    def generate_excel(self, project_id: str) -> str:
        """Genera el Excel final desde datos aprobados."""
        review_dir = self._review_dir(project_id)
        project_context = self._load_project_context(project_id)

        acciones = self._load_review(review_dir, 'etapa1')
        recursos = self._load_review(review_dir, 'etapa2')
        items_costeados = self._load_review(review_dir, 'etapa3')

        if not acciones or not items_costeados:
            raise ValueError('Faltan datos aprobados. Ejecute el pipeline primero.')

        # Regenerar modelado financiero
        stage4 = self._run_stage4(acciones, items_costeados, project_context)

        # Validacion
        from services.validation_engine import generate_full_validation
        validation_issues = generate_full_validation(
            acciones, recursos or [], items_costeados,
            duracion_proyecto=int(project_context.get('PROY_004') or 18),
        )

        # Generar Excel
        from services.excel_generator import create_workbook, save_workbook
        wb = create_workbook(
            financial_data=stage4,
            acciones=acciones,
            recursos=recursos or [],
            items_costeados=items_costeados,
            validation_issues=validation_issues,
            project_context=project_context,
        )

        output_dir = self.store._project_dir(project_id) / 'output'
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_proyecto = project_context.get('PROY_001', project_id)[:30]
        filename = f'presupuesto_{nombre_proyecto}_{timestamp}.xlsx'
        filepath = output_dir / filename

        save_workbook(wb, filepath)
        return str(filepath)

    # ── Etapas internas ──

    def _run_stage1(self, project_id, context):
        from agents.agent_action_extractor import ActionExtractorAgent
        agent = ActionExtractorAgent(self.ai, self.store)
        return agent.execute(project_id, context)

    def _run_stage2(self, project_id, acciones, context):
        from agents.agent_resource_engineer import ResourceEngineerAgent
        agent = ResourceEngineerAgent(self.ai, self.store)
        return agent.execute(project_id, acciones, context)

    def _run_stage3(self, project_id, recursos, context):
        from agents.agent_price_researcher import PriceResearcherAgent
        agent = PriceResearcherAgent(self.ai, self.store)
        return agent.execute(project_id, recursos, context)

    def _run_stage4(self, acciones, items_costeados, context):
        from agents.agent_financial_modeler import FinancialModelerAgent
        agent = FinancialModelerAgent()
        return agent.execute(acciones, items_costeados, context)

    # ── Contexto del proyecto ──

    def _load_project_context(self, project_id: str) -> dict:
        """Carga todo el contexto del proyecto desde el DataStore."""
        return self.store.get_all_canonical(project_id)

    # ── HITL: Human-In-The-Loop ──

    def _review_dir(self, project_id: str) -> Path:
        d = self.store._project_dir(project_id) / 'review'
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _save_review(self, review_dir: Path, stage: str, data):
        path = review_dir / f'{stage}.json'
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        logger.info('Review guardado: %s', path)

    def _load_review(self, review_dir: Path, stage: str):
        path = review_dir / f'{stage}.json'
        if not path.exists():
            return None
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _is_approved(self, review_dir: Path, stage: str) -> bool:
        """Verifica si una etapa fue aprobada."""
        approval_file = review_dir / f'{stage}.approved'
        return approval_file.exists()

    def approve_stage(self, project_id: str, stage: str):
        """Marca una etapa como aprobada."""
        review_dir = self._review_dir(project_id)
        approval_file = review_dir / f'{stage}.approved'
        approval_file.write_text(datetime.now().isoformat())
        print(f'Etapa {stage} aprobada.')

    def show_review(self, project_id: str, stage: str):
        """Muestra los datos de una etapa para revision."""
        review_dir = self._review_dir(project_id)
        data = self._load_review(review_dir, stage)
        if data is None:
            print(f'No hay datos de {stage} para revisar.')
            return
        print(json.dumps(data, ensure_ascii=False, indent=2, default=str))

    # ── Validacion de contratos ──

    def _validate_stage1(self, acciones: list) -> tuple[bool, list[str]]:
        """Valida contrato de salida Etapa 1."""
        errors = []
        if not acciones:
            errors.append('Etapa 1: No hay acciones')
            return False, errors

        for a in acciones:
            if not a.get('accion_id') and not a.get('id'):
                errors.append('Accion sin accion_id')
            if not a.get('re_id'):
                errors.append(f"Accion {a.get('accion_id', '?')} sin re_id")
            if not a.get('oe_id'):
                errors.append(f"Accion {a.get('accion_id', '?')} sin oe_id")

        return len(errors) == 0, errors

    # ── Trazabilidad ──

    def _log_trace(self, stage: str, event: str):
        self.trace.append({
            'stage': stage,
            'event': event,
            'timestamp': datetime.now().isoformat(),
        })

    def _finalize(self, result: dict, start_time: float) -> dict:
        result['latency_ms'] = int((time.time() - start_time) * 1000)
        result['trace'] = self.trace
        return result
