"""Capa transversal compartida entre agentes.

Provee post-procesamiento de output LLM, validación semántica,
y mejoras al RAG de 2 capas. No reemplaza data_store.py de cada agente.

PORTABILIDAD: Cada agente importa shared/ con try/except.
Si shared/ no existe (agente copiado solo), el agente funciona
con su comportamiento original intacto.
"""
import sys
import io


def configure_encoding():
    """Configura stdout/stderr como UTF-8 en Windows.

    Resuelve UnicodeEncodeError con caracteres como → (U+2192)
    en consolas cp1252.
    """
    if hasattr(sys.stdout, 'buffer'):
        current = getattr(sys.stdout, 'encoding', '') or ''
        if 'utf' not in current.lower():
            sys.stdout = io.TextIOWrapper(
                sys.stdout.buffer, encoding='utf-8', errors='replace'
            )
    if hasattr(sys.stderr, 'buffer'):
        current = getattr(sys.stderr, 'encoding', '') or ''
        if 'utf' not in current.lower():
            sys.stderr = io.TextIOWrapper(
                sys.stderr.buffer, encoding='utf-8', errors='replace'
            )


def safe_print(text):
    """Print que nunca falla por encoding."""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', errors='replace').decode('ascii'))
