"""
Punto de entrada CLI para el Agente Buscador de Convocatorias.

Uso:
    python run.py                          # Modo interactivo
    python run.py --input-json input.json  # Desde archivo JSON
    python run.py --export                 # Exportar última búsqueda
"""

import argparse
import asyncio
import json
import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("buscador")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Agente Buscador de Convocatorias Internacionales"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        default=True,
        help="Modo interactivo (por defecto)",
    )
    parser.add_argument(
        "--input-json",
        type=str,
        help="Archivo JSON con datos de entrada del usuario",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="Exportar resultados de la última búsqueda",
    )
    parser.add_argument(
        "--max-entidades",
        type=int,
        default=None,
        help="Limitar número de entidades a escanear (para testing)",
    )
    return parser.parse_args()


def _print_messages(result: dict):
    """Imprime los mensajes del agente."""
    for msg in result.get("messages", []):
        content = msg.content if hasattr(msg, "content") else str(msg)
        if content:
            print(content)
            print()


async def run_interactive(max_entidades: int | None = None):
    """Ejecuta el agente en modo interactivo completo."""
    from agent import build_agent_graph, AgentState

    agent = build_agent_graph()

    initial_state: AgentState = {
        "messages": [],
        "input_usuario": None,
        "clasificacion": None,
        "temas_confirmados": False,
        "convocatorias_encontradas": [],
        "convocatoria_seleccionada": None,
        "datos_completos": None,
        "entidades_escaneadas": 0,
        "entidades_con_error": [],
        "fase_actual": "inicio",
    }

    print("=" * 60)
    print("  AGENTE BUSCADOR DE CONVOCATORIAS INTERNACIONALES")
    print("  Formulador V4")
    print("=" * 60)
    print()
    print("Describe el problema social, ambiental o económico")
    print("que deseas resolver con un proyecto de cooperación.")
    print("Incluye: qué problema, a quién afecta, dónde ocurre,")
    print("país, tipo de organización y presupuesto estimado.")
    print()

    user_input = input("> ")
    if not user_input.strip():
        print("Error: Debes describir un problema.")
        sys.exit(1)

    initial_state["messages"] = [
        {"role": "user", "content": user_input}
    ]

    print("\nProcesando... Esto puede tomar unos minutos.\n")

    result = await agent.ainvoke(initial_state)
    _print_messages(result)

    # Loop interactivo para fases que requieren input del usuario
    while True:
        fase = result.get("fase_actual", "fin")

        if fase == "recopilar_info":
            # El agente necesita más información
            user_input = input("> ")
            if not user_input.strip():
                continue
            result["messages"].append({"role": "user", "content": user_input})
            result = await agent.ainvoke(result)
            _print_messages(result)

        elif fase == "confirmar_temas":
            # El usuario debe confirmar las temáticas
            print()
            respuesta = input("Tu respuesta (sí/ajustar): ").strip().lower()
            if respuesta in ("sí", "si", "s", "ok", "yes", "y", ""):
                result["temas_confirmados"] = True
                print("\nEscaneando entidades financiadoras... Esto puede tomar varios minutos.\n")
                result = await agent.ainvoke(result)
                _print_messages(result)
            else:
                # Usuario quiere ajustar — volver a clasificar
                result["messages"].append({"role": "user", "content": respuesta})
                result["clasificacion"] = None
                result["temas_confirmados"] = False
                result["fase_actual"] = "clasificar_temas"
                result = await agent.ainvoke(result)
                _print_messages(result)

        elif fase == "esperar_seleccion":
            # El usuario selecciona una convocatoria
            convocatorias = result.get("convocatorias_encontradas", [])
            if not convocatorias:
                break

            print()
            seleccion = input("Tu selección: ").strip().lower()

            if seleccion == "ninguna":
                print("\nBúsqueda finalizada sin selección.")
                break

            if seleccion == "auto" or seleccion == "":
                idx = 0
            else:
                try:
                    idx = int(seleccion) - 1
                    if idx < 0 or idx >= len(convocatorias):
                        print(f"Número inválido. Seleccionando la #1.")
                        idx = 0
                except ValueError:
                    print("Entrada no válida. Seleccionando la de mayor coincidencia.")
                    idx = 0

            selected = convocatorias[idx]
            result["convocatoria_seleccionada"] = selected
            print(f"\nSeleccionada: {selected.titulo}")
            print(f"Entidad: {selected.entidad}")
            print(f"Coincidencia: {selected.score_total * 100:.0f}%")
            print("\nExtrayendo datos completos y descargando documentos...\n")

            result = await agent.ainvoke(result)
            _print_messages(result)

            # Post-extracción: opciones finales
            fase_final = result.get("fase_actual", "fin")
            if fase_final == "fin":
                print()
                siguiente = input("Tu elección: ").strip().lower()
                if siguiente == "buscar":
                    # Reiniciar búsqueda
                    await run_interactive(max_entidades)
                    return
                elif siguiente == "formular":
                    print("\nIniciando pipeline de formulación...")
                    print("(Conectar con agentes A02-A17 de Formulador V4)")
                break

        elif fase in ("terminar", "fin"):
            break

        else:
            break

    print("\n=== Búsqueda finalizada ===")


async def run_from_json(input_path: str):
    """Ejecuta el agente desde un archivo JSON de entrada."""
    from agent import build_agent_graph
    from schemas import InputUsuario

    if not os.path.exists(input_path):
        print(f"Error: Archivo no encontrado: {input_path}")
        sys.exit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    input_usuario = InputUsuario.model_validate(data)
    print(f"Datos cargados: {input_usuario.descripcion_problema[:80]}...")
    print(f"País: {input_usuario.pais}")
    print(f"Organización: {input_usuario.tipo_organizacion.value}")
    print()

    agent = build_agent_graph()

    initial_state = {
        "messages": [{"role": "user", "content": json.dumps(data, ensure_ascii=False)}],
        "input_usuario": input_usuario,
        "clasificacion": None,
        "temas_confirmados": False,
        "convocatorias_encontradas": [],
        "convocatoria_seleccionada": None,
        "datos_completos": None,
        "entidades_escaneadas": 0,
        "entidades_con_error": [],
        "fase_actual": "clasificar_temas",
    }

    result = await agent.ainvoke(initial_state)
    _print_messages(result)


def run_export():
    """Exporta los resultados de la última búsqueda."""
    docs_dir = os.path.join(os.path.dirname(__file__), "data", "convocatorias")
    if not os.path.exists(docs_dir):
        print("No hay datos de búsquedas anteriores.")
        sys.exit(1)

    # Buscar recursivamente archivos JSON
    json_files = []
    for root, _dirs, files in os.walk(docs_dir):
        for f in files:
            if f.endswith(".json"):
                json_files.append(os.path.join(root, f))

    if not json_files:
        print("No hay datos de búsquedas anteriores.")
        sys.exit(1)

    json_files.sort(key=os.path.getmtime, reverse=True)
    latest = json_files[0]

    with open(latest, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"\n[Exportado desde: {latest}]")


def main():
    args = parse_args()

    if args.export:
        run_export()
    elif args.input_json:
        asyncio.run(run_from_json(args.input_json))
    else:
        asyncio.run(run_interactive(max_entidades=args.max_entidades))


if __name__ == "__main__":
    main()
