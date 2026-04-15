"""Claves canonicas del Agente A13 — Redactor."""


class K:
    ALL_KEYS = []  # Redactor produces document, not canonical data
    REQUIRES = []
    # This agent reads ALL upstream canonical data
    READS_ALL = True

    REQUIRES_SEMANTIC = []  # A13 lee TODA la memoria central (READS_ALL=True)

    METADATA = {}  # A13 no produce datos canonicos, produce documento
