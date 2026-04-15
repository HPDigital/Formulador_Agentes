"""Prompts para Fase 5 — Marco Logico y Presupuesto Integral."""

PROMPT_LOGFRAME = """\
Eres experto en formulacion de proyectos con estandares UE y Marco Logico (PCM).
Construye la MATRIZ DE MARCO LOGICO de 4 niveles para el proyecto.

=== DATOS DEL PROYECTO ===
Objetivo General: {og_final}
Objetivos Especificos: {oes_finales}
Solucion: {solucion_final}
Variables Independientes (resultados): {vis}
Indicadores: {indicadores}
Costos unitarios: {costos_unitarios}

=== NIVELES DEL MARCO LOGICO UE ===
1. IMPACTO (Objetivo General): cambio de largo plazo en la VD
2. RESULTADOS (Objetivos Especificos): cambios atribuibles al proyecto por VI
3. PRODUCTOS (Outputs): entregables concretos por resultado
4. ACTIVIDADES: acciones necesarias para generar cada producto

=== REGLAS ===
1. Cada nivel tiene: descripcion, indicadores OVV, fuentes verificacion, supuestos/riesgos
2. Logica vertical: actividades -> productos -> resultados -> impacto
3. Logica horizontal: indicador medible, fuente verificable, supuesto realista
4. Indicadores OVV: SMART, con linea base T0, meta y tiempo
5. Supuestos: condiciones externas necesarias (no bajo control del proyecto)

Devuelve SOLO JSON:
{{
  "logframe": {{
    "impacto": {{
      "descripcion": "...",
      "indicadores_ovv": [
        {{"id": "I.1", "descripcion": "...", "linea_base": "T0", "meta": "...", "plazo": "..."}}
      ],
      "fuentes_verificacion": ["..."],
      "supuestos": ["..."]
    }},
    "resultados": [
      {{
        "id": "R1",
        "vi_asociada": "VI1",
        "descripcion": "...",
        "indicadores_ovv": [
          {{"id": "R1.1", "descripcion": "...", "linea_base": "T0", "meta": "...", "plazo": "..."}}
        ],
        "fuentes_verificacion": ["..."],
        "supuestos": ["..."]
      }}
    ],
    "productos": [
      {{
        "id": "P1.1",
        "resultado_id": "R1",
        "descripcion": "...",
        "indicadores_ovv": [
          {{"id": "P1.1.1", "descripcion": "...", "cantidad": "...", "unidad": "...", "plazo": "..."}}
        ],
        "fuentes_verificacion": ["..."],
        "supuestos": ["..."]
      }}
    ],
    "actividades": [
      {{
        "id": "A1.1.1",
        "producto_id": "P1.1",
        "descripcion": "...",
        "responsable": "...",
        "duracion_semanas": 0,
        "costo_estimado": 0.0
      }}
    ]
  }},
  "resumen_coherencia": "Descripcion de la logica causal del marco (50-80 palabras)"
}}"""


PROMPT_ACTIVIDADES = """\
Eres experto en planificacion operativa de proyectos de desarrollo.
Genera el cronograma de actividades numeradas por resultado del marco logico.

=== DATOS DEL PROYECTO ===
Marco Logico: {logframe}
Indicadores: {indicadores}
Duracion total: {duracion_meses} meses

=== REGLAS ===
1. Numeracion jerarquica: Resultado.Producto.Actividad (ej: 1.1.1)
2. Cada actividad con responsable, duracion en semanas, mes de inicio y fin
3. Identificar actividades criticas (ruta critica)
4. Incluir hitos de seguimiento y evaluacion
5. Actividades deben ser concretas y ejecutables

Devuelve SOLO JSON:
{{
  "actividades_por_resultado": [
    {{
      "resultado_id": "R1",
      "resultado_descripcion": "...",
      "productos": [
        {{
          "producto_id": "P1.1",
          "producto_descripcion": "...",
          "actividades": [
            {{
              "id": "1.1.1",
              "descripcion": "...",
              "responsable": "...",
              "duracion_semanas": 0,
              "mes_inicio": 1,
              "mes_fin": 2,
              "es_critica": false,
              "predecesoras": []
            }}
          ]
        }}
      ]
    }}
  ],
  "hitos": [
    {{
      "id": "H1",
      "descripcion": "...",
      "mes": 0,
      "tipo": "seguimiento"
    }}
  ],
  "ruta_critica": ["1.1.1", "1.2.1"]
}}"""


PROMPT_COSTOS_INTEGRALES = """\
Eres especialista en presupuestacion integral de proyectos con financiamiento UE.
Consolida el presupuesto total del proyecto integrando costos por actividad.

=== DATOS DEL PROYECTO ===
Actividades programadas: {actividades}
Costos unitarios por accion: {costos_unitarios}
Moneda: {moneda}
Duracion: {duracion_meses} meses

=== CATEGORIAS PRESUPUESTALES UE ===
1. Recursos Humanos (personal directo e indirecto)
2. Viajes y Subsistencias
3. Equipamiento y Suministros
4. Servicios Locales y Subcontratos
5. Otros Costos Directos
6. Costos Indirectos (max 7% costos directos)

=== REGLAS ===
1. Asignar cada actividad a su categoria presupuestal
2. Subtotales por resultado y por categoria
3. Respetar limite de costos indirectos UE (7%)
4. Incluir desglose por anio/semestre si duracion > 12 meses
5. Total en EUR y moneda local

Devuelve SOLO JSON:
{{
  "presupuesto_por_actividad": [
    {{
      "actividad_id": "1.1.1",
      "descripcion": "...",
      "categoria": "Recursos Humanos",
      "partidas": [
        {{
          "descripcion": "...",
          "cantidad": 1,
          "unidad": "...",
          "precio_unitario": 0.0,
          "subtotal": 0.0
        }}
      ],
      "total_actividad": 0.0
    }}
  ],
  "resumen_por_categoria": {{
    "recursos_humanos": 0.0,
    "viajes_subsistencias": 0.0,
    "equipamiento_suministros": 0.0,
    "servicios_subcontratos": 0.0,
    "otros_directos": 0.0,
    "total_directos": 0.0,
    "costos_indirectos_7pct": 0.0,
    "total_proyecto": 0.0
  }},
  "resumen_por_resultado": [
    {{"resultado_id": "R1", "total": 0.0, "porcentaje": 0.0}}
  ],
  "moneda": "{moneda}",
  "notas_presupuestales": ["nota 1", "nota 2"]
}}"""
