"""Data Store — almacenamiento JSON independiente para datos canonicos.

Cada agente usa su propia copia. Los datos se persisten en archivos JSON.
Esto reemplaza el ORM de Django para hacer cada agente 100% autonomo.

v2.0 — Formato enriquecido con contexto semantico para busqueda RAG.
Retrocompatible con formato v1 (valores directos sin metadata).
"""
import json
import os
import logging
from pathlib import Path
from typing import Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class DataStore:
    """Almacen de datos canonicos basado en archivos JSON.

    Estructura del directorio de datos:
        data_dir/
            project_{id}/
                canonical.json    — datos canonicos de todos los agentes
                history.json      — historial de ejecuciones
                metadata.json     — metadatos del proyecto
    """

    def __init__(self, data_dir: str = './data'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _project_dir(self, project_id: str) -> Path:
        d = self.data_dir / f'project_{project_id}'
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _canonical_path(self, project_id: str) -> Path:
        return self._project_dir(project_id) / 'canonical.json'

    def _history_path(self, project_id: str) -> Path:
        return self._project_dir(project_id) / 'history.json'

    def _load(self, project_id: str) -> dict:
        """Carga el archivo canonical.json completo."""
        path = self._canonical_path(project_id)
        if not path.exists():
            return {}
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save(self, project_id: str, data: dict):
        """Guarda el archivo canonical.json completo."""
        with open(self._canonical_path(project_id), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def _is_present(value: Any) -> bool:
        """Determina si un valor debe considerarse presente para dependencias."""
        if value is None:
            return False
        if isinstance(value, str):
            return value.strip() != ''
        if isinstance(value, (list, dict, tuple, set)):
            return len(value) > 0
        return True

    @staticmethod
    def _extract_valor(entry: Any) -> Any:
        """Extrae el valor de una entrada (formato nuevo o viejo)."""
        if isinstance(entry, dict) and 'valor' in entry:
            return entry['valor']
        return entry

    # ══════════════════════════════════════════════════════════════
    # LECTURA — retrocompatible con formato v1 y v2
    # ══════════════════════════════════════════════════════════════

    def get_all_canonical(self, project_id: str) -> dict[str, Any]:
        """Retrocompatible: devuelve {clave: valor} sin metadata.

        Los agentes que aun usan el formato viejo obtienen solo valores.
        """
        data = self._load(project_id)
        result = {}
        for key, entry in data.items():
            result[key] = self._extract_valor(entry)
        return result

    def get_canonical(self, project_id: str, key: str) -> Any:
        """Lee un dato canonico especifico (solo el valor)."""
        data = self._load(project_id)
        entry = data.get(key)
        if entry is None:
            return None
        return self._extract_valor(entry)

    def get_valor(self, project_id: str, key: str) -> Any:
        """Obtiene SOLO el valor de un dato. Retrocompatible con formato viejo.

        Si el dato esta en formato viejo (string directo), lo devuelve tal cual.
        Si esta en formato nuevo (dict con 'valor'), extrae solo el valor.
        """
        return self.get_canonical(project_id, key)

    def get_entry(self, project_id: str, key: str) -> Optional[dict]:
        """Obtiene el dato COMPLETO (valor + descripcion + tipo + etc).

        Retorna el dict completo para que el RAG pueda usar la descripcion.
        Si el dato esta en formato viejo, lo envuelve en un dict compatible.
        """
        data = self._load(project_id)
        entry = data.get(key)
        if entry is None:
            return None
        if isinstance(entry, dict) and 'valor' in entry:
            return entry
        # Formato viejo: envolver para compatibilidad
        return {
            'valor': entry,
            'descripcion': '',
            'tipo': 'desconocido',
            'agente_origen': '',
            'inmutable': False,
        }

    def get_keys(self, project_id: str, keys: list[str]) -> dict[str, Any]:
        """Lee multiples datos canonicos (solo valores)."""
        data = self._load(project_id)
        result = {}
        for k in keys:
            if k in data:
                result[k] = self._extract_valor(data[k])
        return result

    def has_keys(self, project_id: str, keys: list[str]) -> bool:
        """Verifica si existen todas las claves requeridas."""
        data = self.get_all_canonical(project_id)
        return all(k in data and self._is_present(data[k]) for k in keys)

    def get_missing_keys(self, project_id: str, keys: list[str]) -> list[str]:
        """Retorna las claves que faltan."""
        data = self.get_all_canonical(project_id)
        return [k for k in keys if k not in data or not self._is_present(data[k])]

    # ══════════════════════════════════════════════════════════════
    # ESCRITURA — formato enriquecido v2
    # ══════════════════════════════════════════════════════════════

    def set_enriched(self, project_id: str, key: str, value: Any,
                     descripcion: str, tipo: str, agente_origen: str,
                     inmutable: bool = True,
                     alias: Optional[list[str]] = None) -> bool:
        """Guarda un dato canonico con su contexto semantico.

        El formato en disco sera SIEMPRE:
        {
            "CLAVE": {
                "valor": <el dato>,
                "descripcion": <que es este dato en lenguaje natural>,
                "tipo": <dato_directo|texto_corto|texto_largo|lista_textos|
                         tabla_json|numero|porcentaje|moneda|fecha|booleano>,
                "agente_origen": <ID del agente que lo creo>,
                "inmutable": <true si no puede cambiar despues>,
                "alias": ["sinonimo1", "sinonimo2"]  (para busqueda semantica)
            }
        }
        """
        data = self._load(project_id)

        # Regla C19: si ya existe y es inmutable, no sobreescribir
        existing = data.get(key)
        if isinstance(existing, dict) and existing.get('inmutable', False):
            # Permitir reescritura idempotente (mismo valor)
            if existing.get('valor') == value:
                return True
            logger.warning('Clave %s es inmutable, no se sobreescribe', key)
            return False

        entry = {
            'valor': value,
            'descripcion': descripcion,
            'tipo': tipo,
            'agente_origen': agente_origen,
            'inmutable': inmutable,
        }
        if alias:
            entry['alias'] = alias
        data[key] = entry
        self._save(project_id, data)
        return True

    def save_canonical(self, project_id: str, data: dict[str, Any],
                       agent_id: str = '', allowed_keys: Optional[list[str]] = None) -> int:
        """Guarda datos canonicos (formato v1 — retrocompatible).

        NOTA: Preferir set_enriched() para nuevas escrituras.
        Este metodo se mantiene para retrocompatibilidad durante la migracion.
        """
        current = self._load(project_id)
        saved = 0

        for key, value in data.items():
            if allowed_keys and key not in allowed_keys:
                logger.warning('Agente %s intento escribir clave %s no permitida',
                               agent_id, key)
                continue

            existing = current.get(key)
            # Respetar inmutabilidad del formato enriquecido
            if isinstance(existing, dict) and existing.get('inmutable', False):
                if existing.get('valor') != value:
                    logger.warning(
                        'Agente %s intento sobrescribir clave inmutable %s',
                        agent_id, key
                    )
                    continue

            # Si ya existe en formato viejo, verificar igualdad
            if key in current and not isinstance(current[key], dict):
                if current[key] == value:
                    saved += 1
                    continue
                logger.warning(
                    'Agente %s intento sobrescribir clave %s; se conserva el valor existente',
                    agent_id, key
                )
                continue

            current[key] = value
            saved += 1

        self._save(project_id, current)
        logger.info('Agente %s guardo %d claves para proyecto %s',
                     agent_id, saved, project_id)
        return saved

    def save_enriched_batch(self, project_id: str, canonical_data: dict[str, Any],
                            metadata: dict, agent_id: str,
                            allowed_keys: Optional[list[str]] = None) -> int:
        """Guarda multiples datos en formato enriquecido usando METADATA del agente.

        Args:
            project_id: ID del proyecto
            canonical_data: Dict {clave: valor} con los datos a guardar
            metadata: Dict METADATA del canonical_keys.py del agente
            agent_id: ID del agente que escribe
            allowed_keys: Si se proporciona, solo guarda estas claves
        """
        saved = 0
        for key, value in canonical_data.items():
            if allowed_keys and key not in allowed_keys:
                logger.warning('Agente %s intento escribir clave %s no permitida',
                               agent_id, key)
                continue
            meta = metadata.get(key, {})
            ok = self.set_enriched(
                project_id,
                key,
                value,
                descripcion=meta.get('descripcion', ''),
                tipo=meta.get('tipo', 'texto_corto'),
                agente_origen=agent_id,
                inmutable=meta.get('inmutable', True),
                alias=meta.get('alias'),
            )
            if ok:
                saved += 1
        logger.info('Agente %s guardo %d claves enriquecidas para proyecto %s',
                     agent_id, saved, project_id)
        return saved

    def delete_keys(self, project_id: str, keys: list[str]) -> int:
        """Elimina claves canonicas."""
        current = self._load(project_id)
        deleted = 0
        for key in keys:
            if key in current:
                del current[key]
                deleted += 1
        self._save(project_id, current)
        return deleted

    # ══════════════════════════════════════════════════════════════
    # BUSQUEDA SEMANTICA — para RAG y resolucion de inputs
    # ══════════════════════════════════════════════════════════════

    def search_by_text(self, project_id: str, query: str) -> list[dict]:
        """Busca datos en memoria central por texto en descripcion, alias y valor.

        Busca en: descripcion (peso 2), alias (peso 3), valor (peso 1), clave (peso 1).
        Los alias permiten que un agente downstream encuentre datos usando
        terminologia diferente (ej: "budget" encuentra PROY_003 cuya descripcion
        dice "presupuesto" pero cuyo alias incluye "budget").

        Retorna: lista de dicts {clave, valor, descripcion, tipo, score}
                 ordenada por relevancia descendente.
        """
        data = self._load(project_id)
        results = []
        query_words = query.lower().split()

        for key, entry in data.items():
            if not isinstance(entry, dict) or 'valor' not in entry:
                continue

            desc = entry.get('descripcion', '').lower()
            valor_str = str(entry.get('valor', '')).lower()
            key_lower = key.lower()

            # Construir texto de alias (unir todos los alias en un string)
            alias_list = entry.get('alias', [])
            alias_text = ' '.join(a.lower() for a in alias_list) if alias_list else ''

            # Contar cuantas palabras del query aparecen en cada campo
            score = 0
            for word in query_words:
                if len(word) < 3:
                    continue  # ignorar palabras muy cortas
                if word in desc:
                    score += 2  # peso doble para match en descripcion
                if alias_text and word in alias_text:
                    score += 3  # peso triple para match en alias (sinonimos)
                if word in valor_str:
                    score += 1
                if word in key_lower:
                    score += 1

            if score > 0:
                results.append({
                    'clave': key,
                    'valor': entry['valor'],
                    'descripcion': entry.get('descripcion', ''),
                    'tipo': entry.get('tipo', ''),
                    'score': score,
                })

        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def resolve_semantic(self, project_id: str, requires_semantic: list[dict], min_score: int = 2) -> tuple:
        """Resuelve los inputs de un agente usando busqueda semantica.

        Para cada item en requires_semantic:
        1. Intenta busqueda directa por codigo_preferido (si existe) -> rapido
        2. Si no encuentra, busca por descripcion usando search_by_text -> semantico
        3. Si no encuentra y es obligatorio -> lo marca como faltante

        Retorna: (resolved_dict, missing_list)
        """
        resolved = {}
        missing = []

        for req in requires_semantic:
            found = False

            # Intento 1: codigo preferido (atajo rapido)
            if 'codigo_preferido' in req:
                codes = req['codigo_preferido']
                if isinstance(codes, str):
                    codes = [codes]
                for code in codes:
                    valor = self.get_valor(project_id, code)
                    if valor is not None:
                        resolved[code] = valor
                        found = True

            # Intento 2: busqueda semantica por descripcion
            if not found:
                search_query = req['necesita'] + ' ' + req.get('descripcion', '')
                results = self.search_by_text(project_id, search_query)
                if results and results[0]['score'] >= min_score:
                    best = results[0]
                    resolved[best['clave']] = best['valor']
                    found = True
                    logger.info(
                        "Input '%s' resuelto por busqueda semantica: "
                        "%s (score=%d)",
                        req['necesita'], best['clave'], best['score']
                    )

            if not found and req.get('obligatorio', False):
                missing.append(req['necesita'])

        return resolved, missing

    # ══════════════════════════════════════════════════════════════
    # HISTORIAL
    # ══════════════════════════════════════════════════════════════

    def log_execution(self, project_id: str, agent_id: str,
                      success: bool, keys_saved: int,
                      tokens_used: int = 0, latency_ms: int = 0,
                      errors: list[str] = None, warnings: list[str] = None):
        """Registra una ejecucion en el historial."""
        path = self._history_path(project_id)
        history = []
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                history = json.load(f)

        history.append({
            'agent_id': agent_id,
            'timestamp': datetime.now().isoformat(),
            'success': success,
            'keys_saved': keys_saved,
            'tokens_used': tokens_used,
            'latency_ms': latency_ms,
            'errors': errors or [],
            'warnings': warnings or [],
        })

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    # ══════════════════════════════════════════════════════════════
    # UTILIDADES
    # ══════════════════════════════════════════════════════════════

    def list_projects(self) -> list[str]:
        """Lista todos los proyectos."""
        projects = []
        for d in self.data_dir.iterdir():
            if d.is_dir() and d.name.startswith('project_'):
                projects.append(d.name.replace('project_', ''))
        return sorted(projects)

    def export_project(self, project_id: str) -> dict:
        """Exporta todos los datos de un proyecto."""
        return {
            'project_id': project_id,
            'canonical': self.get_all_canonical(project_id),
            'exported_at': datetime.now().isoformat(),
        }

    def import_canonical(self, project_id: str, data: dict[str, Any]) -> int:
        """Importa datos canonicos de otro proyecto/agente."""
        current = self._load(project_id)
        imported = 0
        for key, value in data.items():
            existing = current.get(key)
            if isinstance(existing, dict) and existing.get('inmutable', False):
                if existing.get('valor') != value:
                    logger.warning(
                        'Import intento sobrescribir clave inmutable %s',
                        key
                    )
                    continue
            current[key] = value
            imported += 1
        self._save(project_id, current)
        return imported

    # ══════════════════════════════════════════════════════════════
    # RAG DE DOS NIVELES — Protocolo de Memoria Semantica
    # ══════════════════════════════════════════════════════════════

    def _memory_dir(self, project_id: str) -> Path:
        """Directorio de memoria compartida del proyecto."""
        d = self._project_dir(project_id) / 'memoria'
        d.mkdir(parents=True, exist_ok=True)
        return d

    def write_agent_memory(self, project_id: str, memory_entry: dict,
                           filename: str) -> str:
        """Escribe la entrada de memoria del agente en formato RAG 2 niveles.

        El memory_entry debe tener la estructura del protocolo:
        {
            "agent_name": str,
            "agent_description": str,  # Capa 1 — Agent Discovery
            "agent_role_tags": [str],   # Capa 1
            "data": {...},              # Capa 2 — Data Retrieval
            "for_narrative_agent": {    # Capa 2
                "placeholder": str,
                "content": str
            },
            "trazabilidad": {...}
        }

        Args:
            project_id: ID del proyecto
            memory_entry: Dict con estructura RAG 2 niveles
            filename: Nombre descriptivo del archivo (ej: 'arbol_problemas')

        Returns:
            Ruta del archivo guardado
        """
        mem_dir = self._memory_dir(project_id)
        safe_name = filename if filename.endswith('.json') else f'{filename}.json'
        path = mem_dir / safe_name
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(memory_entry, f, ensure_ascii=False, indent=2)
        logger.info('Memoria RAG escrita: %s', path)
        return str(path)

    def discover_agents(self, project_id: str, query: str) -> list[dict]:
        """NIVEL 1 — Agent Discovery: encuentra agentes por descripcion.

        Lee agent_description y agent_role_tags de todos los registros
        en memoria y devuelve los mas relevantes para el query.

        Args:
            project_id: ID del proyecto
            query: Texto describiendo que informacion se busca

        Returns:
            Lista de {filename, agent_name, agent_description,
                      agent_role_tags, score} ordenada por relevancia
        """
        mem_dir = self._memory_dir(project_id)
        if not mem_dir.exists():
            return []

        results = []
        query_words = [w.lower() for w in query.split() if len(w) >= 3]

        for json_file in mem_dir.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    entry = json.load(f)
            except (json.JSONDecodeError, IOError):
                continue

            desc = entry.get('agent_description', '').lower()
            tags = ' '.join(entry.get('agent_role_tags', [])).lower()
            name = entry.get('agent_name', '').lower()

            score = 0
            for word in query_words:
                if word in desc:
                    score += 2
                if word in tags:
                    score += 3  # tags tienen peso alto
                if word in name:
                    score += 1

            if score > 0:
                results.append({
                    'filename': json_file.name,
                    'agent_name': entry.get('agent_name', ''),
                    'agent_description': entry.get('agent_description', ''),
                    'agent_role_tags': entry.get('agent_role_tags', []),
                    'score': score,
                })

        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def retrieve_data(self, project_id: str, filename: str,
                      tag_filter: Optional[str] = None) -> dict:
        """NIVEL 2 — Data Retrieval: extrae datos de un agente encontrado.

        Una vez identificado el agente (Nivel 1), extrae sus datos.
        Primero intenta for_narrative_agent.content (resumen pre-digerido).
        Si se necesita mas detalle, filtra data por tag.

        Args:
            project_id: ID del proyecto
            filename: Nombre del archivo del agente (de discover_agents)
            tag_filter: Si se proporciona, filtra elementos de data por tag

        Returns:
            {narrative_summary, placeholder, data_items}
        """
        mem_dir = self._memory_dir(project_id)
        path = mem_dir / filename

        if not path.exists():
            return {'narrative_summary': '', 'placeholder': '', 'data_items': []}

        with open(path, 'r', encoding='utf-8') as f:
            entry = json.load(f)

        narrative = entry.get('for_narrative_agent', {})
        result = {
            'narrative_summary': narrative.get('content', ''),
            'placeholder': narrative.get('placeholder', ''),
            'data_items': [],
        }

        # Extraer data items, opcionalmente filtrados por tag
        data = entry.get('data', {})
        for key, value in data.items():
            if isinstance(value, dict) and 'tag' in value:
                if tag_filter and value.get('tag') != tag_filter:
                    continue
                result['data_items'].append(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict) and 'tag' in item:
                        if tag_filter and item.get('tag') != tag_filter:
                            continue
                        result['data_items'].append(item)

        return result

    def search_memory_semantic(self, project_id: str, query: str,
                               tag_filter: Optional[str] = None) -> dict:
        """Busqueda completa en 2 niveles: descubre agente + extrae datos.

        Atajo que combina discover_agents + retrieve_data en una sola llamada.
        Retorna el resultado del agente mas relevante.

        Args:
            project_id: ID del proyecto
            query: Texto describiendo que informacion se busca
            tag_filter: Filtrar datos por tag dentro del agente encontrado

        Returns:
            {agent_name, narrative_summary, placeholder, data_items, score}
            o dict vacio si no encuentra nada
        """
        agents = self.discover_agents(project_id, query)
        if not agents:
            return {}

        best = agents[0]
        data = self.retrieve_data(project_id, best['filename'], tag_filter)

        return {
            'agent_name': best['agent_name'],
            'score': best['score'],
            **data,
        }
