"""Tests de verificacion para la migracion v2 — memoria central enriquecida.

Ejecutar desde la raiz del proyecto:
    python test_v2_migration.py
"""
import sys
import os
import json
import importlib
import tempfile
import shutil

AGENTS = [
    'A01_datos_proyecto',
    'A02_datos_ong',
    'A03_delimitacion',
    'A04_arbol_problemas',
    'A05_arbol_objetivos',
    'A05b_estrategia_seleccionada',
    'A05c_objetivos_resultados_acciones',
    'A06_matriz_actores',
    'A07_operacionalizacion',
    'A08_marco_teorico',
    'A09_marco_logico',
    'A10_presupuesto',
    'A11_justificaciones',
    'A13_redactor',
    'A14_matriz_consistencia',
]

passed = 0
failed = 0
errors = []


def check(condition, msg):
    global passed, failed
    if condition:
        passed += 1
    else:
        failed += 1
        errors.append(msg)
        print(f'  FAIL: {msg}')


print('=' * 60)
print('TEST 1: Verificar que TODOS los agentes tienen METADATA y REQUIRES_SEMANTIC')
print('=' * 60)

for agent_dir in AGENTS:
    if agent_dir in sys.path:
        sys.path.remove(agent_dir)
    sys.path.insert(0, agent_dir)

    # Limpiar modulo previo
    if 'canonical_keys' in sys.modules:
        del sys.modules['canonical_keys']

    try:
        from canonical_keys import K

        has_metadata = hasattr(K, 'METADATA')
        has_req_sem = hasattr(K, 'REQUIRES_SEMANTIC')

        check(has_metadata, f'{agent_dir}: falta METADATA')
        check(has_req_sem, f'{agent_dir}: falta REQUIRES_SEMANTIC')

        if has_metadata:
            # Verificar que METADATA tiene descripcion para cada clave en ALL_KEYS
            for key in K.ALL_KEYS:
                check(key in K.METADATA, f'{agent_dir}: {key} no tiene METADATA')
                if key in K.METADATA:
                    meta = K.METADATA[key]
                    check('descripcion' in meta, f'{agent_dir}: {key} sin descripcion')
                    check('tipo' in meta, f'{agent_dir}: {key} sin tipo')
                    check('inmutable' in meta, f'{agent_dir}: {key} sin inmutable')
                    if 'descripcion' in meta:
                        check(
                            len(meta['descripcion']) > 10,
                            f'{agent_dir}: {key} descripcion muy corta ({len(meta["descripcion"])} chars)'
                        )

            print(f'  OK {agent_dir}: {len(K.ALL_KEYS)} claves con METADATA, '
                  f'{len(K.REQUIRES_SEMANTIC)} REQUIRES_SEMANTIC')
        else:
            print(f'  SKIP {agent_dir}: sin METADATA')

    except Exception as e:
        check(False, f'{agent_dir}: error importando canonical_keys: {e}')
    finally:
        sys.path.pop(0)
        if 'canonical_keys' in sys.modules:
            del sys.modules['canonical_keys']


print()
print('=' * 60)
print('TEST 2: Verificar que NO queda REQUIRES viejo sin REQUIRES_SEMANTIC')
print('=' * 60)

for agent_dir in AGENTS:
    ck_path = os.path.join(agent_dir, 'canonical_keys.py')
    if not os.path.exists(ck_path):
        check(False, f'{agent_dir}: no existe canonical_keys.py')
        continue

    with open(ck_path, 'r', encoding='utf-8') as f:
        content = f.read()

    has_req_sem = 'REQUIRES_SEMANTIC' in content
    check(has_req_sem, f'{agent_dir}: no tiene REQUIRES_SEMANTIC en el archivo')
    if has_req_sem:
        print(f'  OK {agent_dir}: tiene REQUIRES_SEMANTIC')


print()
print('=' * 60)
print('TEST 3: Verificar data_store.py universal (nuevos metodos)')
print('=' * 60)

sys.path.insert(0, 'A01_datos_proyecto')
if 'data_store' in sys.modules:
    del sys.modules['data_store']

try:
    from data_store import DataStore

    # Crear directorio temporal para tests
    tmpdir = tempfile.mkdtemp()
    store = DataStore(data_dir=tmpdir)

    # Test 3.1: set_enriched funciona
    ok = store.set_enriched(
        'test', 'PROB_PC', 'Inseguridad alimentaria en Vila Vila',
        descripcion='Problema central del proyecto formulado como estado negativo observable',
        tipo='texto_corto', agente_origen='A04', inmutable=True
    )
    check(ok, 'set_enriched deberia retornar True')

    # Test 3.2: get_valor extrae solo el valor
    val = store.get_valor('test', 'PROB_PC')
    check(val == 'Inseguridad alimentaria en Vila Vila', f'get_valor retorno: {val}')

    # Test 3.3: get_entry retorna dict completo
    entry = store.get_entry('test', 'PROB_PC')
    check(isinstance(entry, dict), 'get_entry deberia retornar dict')
    check(entry.get('descripcion') == 'Problema central del proyecto formulado como estado negativo observable',
          'get_entry descripcion incorrecta')

    # Test 3.4: inmutable no se sobreescribe
    ok2 = store.set_enriched(
        'test', 'PROB_PC', 'Otro valor diferente',
        descripcion='X', tipo='texto_corto', agente_origen='A04', inmutable=True
    )
    check(not ok2, 'set_enriched deberia retornar False para inmutable')
    val2 = store.get_valor('test', 'PROB_PC')
    check(val2 == 'Inseguridad alimentaria en Vila Vila', 'valor inmutable se sobreescribio')

    # Test 3.5: get_all_canonical retorna solo valores (retrocompatible)
    all_data = store.get_all_canonical('test')
    check(isinstance(all_data.get('PROB_PC'), str), 'get_all_canonical deberia retornar string, no dict')

    # Test 3.6: search_by_text
    results = store.search_by_text('test', 'problema central')
    check(len(results) > 0, 'search_by_text no encontro resultados')
    if results:
        check(results[0]['clave'] == 'PROB_PC', f'search_by_text resultado: {results[0]["clave"]}')

    # Test 3.7: search_by_text con otro query
    results2 = store.search_by_text('test', 'inseguridad alimentaria')
    check(len(results2) > 0, 'search_by_text no encontro por valor')

    # Test 3.8: retrocompatibilidad formato viejo
    store.save_canonical('test_old', {'PROY_001': 'Un proyecto viejo'}, agent_id='test')
    val_old = store.get_valor('test_old', 'PROY_001')
    check(val_old == 'Un proyecto viejo', 'retrocompatibilidad formato viejo fallo')

    # Test 3.9: resolve_semantic
    requires = [
        {
            'necesita': 'Problema central del proyecto',
            'descripcion': 'Enunciado del problema central como estado negativo',
            'tipo': 'texto_corto',
            'obligatorio': True,
            'codigo_preferido': 'PROB_PC',
        },
    ]
    resolved, missing = store.resolve_semantic('test', requires)
    check('PROB_PC' in resolved, f'resolve_semantic no resolvio PROB_PC: {resolved}')
    check(len(missing) == 0, f'resolve_semantic reporto faltantes: {missing}')

    # Test 3.10: resolve_semantic sin codigo_preferido (busqueda semantica pura)
    requires2 = [
        {
            'necesita': 'Problema central del proyecto',
            'descripcion': 'problema central formulado como estado negativo observable',
            'tipo': 'texto_corto',
            'obligatorio': True,
        },
    ]
    resolved2, missing2 = store.resolve_semantic('test', requires2)
    check(len(resolved2) > 0, 'resolve_semantic puro no encontro nada')
    check(len(missing2) == 0, f'resolve_semantic puro reporto faltantes: {missing2}')

    # Test 3.11: save_enriched_batch
    metadata = {
        'KEY_A': {'descripcion': 'Test key A', 'tipo': 'texto_corto', 'inmutable': True},
        'KEY_B': {'descripcion': 'Test key B', 'tipo': 'numero', 'inmutable': False},
    }
    saved = store.save_enriched_batch(
        'test_batch', {'KEY_A': 'valor A', 'KEY_B': 42},
        metadata, 'TEST_AGENT'
    )
    check(saved == 2, f'save_enriched_batch guardo {saved} en vez de 2')
    check(store.get_valor('test_batch', 'KEY_A') == 'valor A', 'batch KEY_A incorrecto')
    check(store.get_valor('test_batch', 'KEY_B') == 42, 'batch KEY_B incorrecto')

    print('  OK: Todos los metodos del data_store.py v2 funcionan')

    # Limpiar
    shutil.rmtree(tmpdir, ignore_errors=True)

except Exception as e:
    import traceback
    check(False, f'Error en test de data_store: {e}')
    traceback.print_exc()
finally:
    sys.path.pop(0)
    if 'data_store' in sys.modules:
        del sys.modules['data_store']


print()
print('=' * 60)
print('TEST 4: Verificar que agent.py tiene save_results y _resolve_inputs')
print('=' * 60)

for agent_dir in AGENTS:
    agent_path = os.path.join(agent_dir, 'agent.py')
    if not os.path.exists(agent_path):
        check(False, f'{agent_dir}: no existe agent.py')
        continue

    with open(agent_path, 'r', encoding='utf-8') as f:
        content = f.read()

    has_save = 'def save_results' in content
    has_resolve = 'def _resolve_inputs' in content

    check(has_save, f'{agent_dir}: falta save_results()')
    check(has_resolve, f'{agent_dir}: falta _resolve_inputs()')

    if has_save and has_resolve:
        print(f'  OK {agent_dir}: tiene save_results + _resolve_inputs')
    else:
        missing = []
        if not has_save:
            missing.append('save_results')
        if not has_resolve:
            missing.append('_resolve_inputs')
        print(f'  WARN {agent_dir}: falta {", ".join(missing)}')


print()
print('=' * 60)
print(f'RESULTADO FINAL: {passed} passed, {failed} failed')
print('=' * 60)

if errors:
    print('\nErrores:')
    for e in errors:
        print(f'  - {e}')

sys.exit(0 if failed == 0 else 1)
