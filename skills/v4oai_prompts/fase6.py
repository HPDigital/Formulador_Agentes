"""Prompts para Fase 6 — Operacionalizacion de Variables."""

PROMPT_OPERACIONALIZACION_VARIABLES = """\
Eres experto en metodologia de la investigacion y diseno de instrumentos.
Construye la MATRIZ DE OPERACIONALIZACION DE VARIABLES completa del proyecto.

=== DATOS DEL PROYECTO ===
Variable Dependiente: {vd_nombre}
Definicion de la VD: {vd_definicion}
Variables Independientes: {vis}
Indicadores del proyecto: {indicadores}
Marco Logico: {logframe_resumen}

=== ESTRUCTURA DE LA MATRIZ ===
Para cada variable (VD + cada VI):
- Variable -> Dimension -> Sub-dimension (si aplica) -> Indicador -> Indice/Item
- Escala de medicion (nominal, ordinal, de intervalo, de razon)
- Metodo de recoleccion (encuesta, observacion, analisis documental, entrevista)
- Instrumento especifico (cuestionario, ficha, guia, test)
- Fuente de datos (primaria/secundaria, quien provee)

=== REGLAS ===
1. VD con minimo 3 dimensiones, cada una con 2-4 indicadores
2. Cada VI con minimo 2 dimensiones, cada una con 2-3 indicadores
3. Preferir escalas cuantitativas (de razon o intervalo) cuando sea posible
4. Indicadores coherentes con los OVV del Marco Logico
5. Instrumentos disenable y aplicable en el contexto del proyecto

Devuelve SOLO JSON:
{{
  "matriz_operacionalizacion": [
    {{
      "variable": "Nombre de la variable",
      "tipo": "dependiente",
      "codigo": "VD",
      "definicion_conceptual": "...",
      "definicion_operacional": "...",
      "dimensiones": [
        {{
          "nombre": "Nombre de la dimension",
          "sub_dimensiones": [
            {{
              "nombre": "...",
              "indicadores": [
                {{
                  "descripcion": "...",
                  "escala": "razon",
                  "unidad_medida": "...",
                  "metodo_recoleccion": "encuesta",
                  "instrumento": "cuestionario estructurado",
                  "fuente": "primaria - beneficiarios",
                  "momento": "T0 y T1"
                }}
              ]
            }}
          ]
        }}
      ]
    }}
  ],
  "instrumentos_requeridos": [
    {{
      "nombre": "...",
      "tipo": "cuestionario",
      "variables_que_mide": ["VD", "VI1"],
      "n_items_estimado": 0,
      "escala_predominante": "Likert 5 puntos"
    }}
  ],
  "plan_recoleccion": {{
    "momento_t0": "descripcion de la linea base",
    "momento_t1": "descripcion de la medicion intermedia",
    "momento_t2": "descripcion de la medicion final",
    "consideraciones_eticas": ["consideracion 1", "consideracion 2"]
  }}
}}"""
