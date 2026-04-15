"""Prompts para Fase 4 — Marco Teorico y Presupuesto de Acciones."""

PROMPT_ANTECEDENTES = """\
Eres experto en metodologia de investigacion y busqueda bibliografica academica.
Genera ecuaciones de busqueda para construir el corpus bibliografico del proyecto.

=== DATOS DEL PROYECTO ===
Variable Dependiente (VD): {vd_nombre}
Variables Independientes (VIs): {vis}
Pais de referencia: {pais}
Region/Contexto: {region}
Problema ampliado: {problema_ampliado}

=== REGLAS ===
1. Genera 3 ecuaciones por VI mas 2 ecuaciones generales para la VD
2. Usa operadores booleanos: AND, OR, NOT
3. Incluye terminos en espanol e ingles
4. Sugiere bases de datos relevantes (Scopus, WoS, Dialnet, LILACS, Google Scholar)
5. Incluye filtros de fecha (ultimos 10 anios) y tipo de documento

Devuelve SOLO JSON:
{{
  "ecuaciones_vd": [
    {{
      "base_datos": "Scopus",
      "ecuacion": "...",
      "idioma": "ingles",
      "filtros": "2015-2025, journal articles"
    }}
  ],
  "ecuaciones_por_vi": [
    {{
      "vi": "nombre de la VI",
      "ecuaciones": [
        {{
          "base_datos": "...",
          "ecuacion": "...",
          "idioma": "...",
          "filtros": "..."
        }}
      ]
    }}
  ],
  "descriptores_clave": ["termino1", "termino2"],
  "estrategia_resumen": "Descripcion breve de la estrategia de busqueda"
}}"""


PROMPT_INDICADORES = """\
Eres experto en formulacion de proyectos con estandares UE y Marco Logico.
Genera indicadores de ejecucion para cada accion asociada a las Variables Independientes.

=== DATOS DEL PROYECTO ===
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Variable Dependiente: {vd_nombre}
Variables Independientes (acciones): {vis}

=== REGLAS ===
1. Por cada VI genera 2-3 indicadores de ejecucion (proceso) y 1-2 de resultado
2. Indicadores deben ser SMART: especificos, medibles, alcanzables, relevantes, temporales
3. Incluir linea base ("Se levantara T0"), meta y fuente de verificacion
4. Indicadores de ejecucion: miden actividades realizadas
5. Indicadores de resultado: miden cambios logrados en la VI

Devuelve SOLO JSON:
{{
  "indicadores_por_vi": [
    {{
      "vi_nombre": "nombre de la VI",
      "vi_id": "VI1",
      "indicadores_ejecucion": [
        {{
          "id": "IE1.1",
          "descripcion": "...",
          "unidad_medida": "...",
          "linea_base": "Se levantara T0",
          "meta": "...",
          "fuente_verificacion": "...",
          "frecuencia_medicion": "trimestral"
        }}
      ],
      "indicadores_resultado": [
        {{
          "id": "IR1.1",
          "descripcion": "...",
          "unidad_medida": "...",
          "linea_base": "Se levantara T0",
          "meta": "...",
          "fuente_verificacion": "...",
          "frecuencia_medicion": "semestral"
        }}
      ]
    }}
  ],
  "indicador_impacto_vd": {{
    "descripcion": "...",
    "unidad_medida": "...",
    "meta_final": "...",
    "fuente_verificacion": "..."
  }}
}}"""


PROMPT_SUSTENTO = """\
Eres experto en formulacion de proyectos con enfoque academico y tecnico.
Genera el sustento tecnico-teorico para cada accion del proyecto.

=== DATOS DEL PROYECTO ===
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Variable Dependiente: {vd_nombre}
Variables Independientes (acciones): {vis}
Indicadores generados: {indicadores}

=== REGLAS ===
1. Por cada VI genera justificacion en 8 secciones
2. Tono tecnico-academico, tercera persona
3. Cada seccion de 40-80 palabras
4. Basarse en evidencia empirica y teorica

Devuelve SOLO JSON:
{{
  "sustento_por_vi": [
    {{
      "vi_nombre": "nombre de la VI",
      "vi_id": "VI1",
      "secciones": {{
        "fundamento_teorico": "...",
        "evidencia_empirica": "...",
        "pertinencia_local": "...",
        "mecanismo_causal": "...",
        "poblacion_objetivo": "...",
        "resultados_esperados": "...",
        "riesgos_limitaciones": "...",
        "referencias_clave": ["Autor (año)", "Autor (año)"]
      }}
    }}
  ],
  "sustento_integral": "Parrafo general que integra todas las acciones (80-120 palabras)"
}}"""


PROMPT_COSTOS_ACCIONES = """\
Eres especialista en presupuestacion de proyectos de desarrollo social.
Genera el desglose de costos unitarios para cada accion del proyecto.

=== DATOS DEL PROYECTO ===
Variables Independientes (acciones): {vis}
Sustento tecnico: {sustento}
Pais de ejecucion: {pais}
Moneda: {moneda}
Duracion del proyecto: {duracion_meses} meses

=== REGLAS ===
1. Por cada VI desglosa costos por categoria: RRHH, equipamiento, materiales, servicios, otros
2. Incluir cantidad, unidad, precio unitario y total
3. Precios referenciales acordes al mercado local
4. Considerar costos directos e indirectos (10% overhead)
5. Incluir imprevistos (5%)

Devuelve SOLO JSON:
{{
  "costos_por_accion": [
    {{
      "vi_nombre": "nombre de la VI",
      "vi_id": "VI1",
      "partidas": [
        {{
          "categoria": "RRHH",
          "descripcion": "...",
          "cantidad": 1,
          "unidad": "mes/persona",
          "precio_unitario": 0.0,
          "subtotal": 0.0
        }}
      ],
      "subtotal_accion": 0.0,
      "overhead_10pct": 0.0,
      "total_accion": 0.0
    }}
  ],
  "resumen_presupuestal": {{
    "subtotal_acciones": 0.0,
    "overhead_total": 0.0,
    "imprevistos_5pct": 0.0,
    "total_proyecto": 0.0,
    "moneda": "{moneda}"
  }}
}}"""
