"""Prompts para Fase 3 — Matriz de Consistencia.

NOTA CRITICA: El output de esta celda es parseado automaticamente por el sistema
de extraccion canonica (memory/services.py). Los headings markdown DEBEN coincidir
exactamente con los patrones del extractor para que PP_GRAL, PP_OEn, H_GRAL, H_OEn
se almacenen como datos inmutables.
"""

PROMPT_MATRIZ_CONSISTENCIA = """\
Actua como metodologo experto en investigacion cientifica aplicada y evaluacion de impacto.
Construye una MATRIZ DE CONSISTENCIA completa para la investigacion descrita.

=== DATOS DEL CASO ===
CONTEXTO:
  Donde: {donde}
  Quien/Que: {quien_que}

PROBLEMA:
  Central: {problema}
  Ampliado: {problema_ampliado}

OPERACIONALIZACION:
  VDP: {vdp}
  Unidad de medida: {unidad_medida}
  Unidad de analisis: {unidad_analisis}
  Fenomeno observable: {fenomeno_observable}

ARBOL DEL PROBLEMA:
  Causas directas: {causas_directas}
  Causas estructurales: {causas_estructurales}
  Consecuencias directas: {consecuencias_directas}
  Consecuencias sistemicas: {consecuencias_sistemicas}

SOLUCION: {solucion_final}
OBJETIVO GENERAL: {og_final}
OBJETIVOS ESPECIFICOS:
{oes_finales}
VARIABLES INDEPENDIENTES:
{vis}

=== REGLAS ===
1. Codigos de variable: VD, VI1-VIn, VM1-VMn, VC1-VCn
2. Nombres descriptivos completos en todos los textos narrativos
3. Pregunta de investigacion = transformacion interrogativa del OG (misma metrica, direccion, medios, contexto)
4. VD operacionalizada: que se mide + como + unidad
5. Cada OE mapeado a >=1 variable con >=1 indicador medible
6. No inventar linea base: "Se levantara linea base (T0)"
7. Indicadores preferentemente cuantitativos
8. OG y OEs en la matriz deben ser COPIA TEXTUAL de los datos de entrada (regla C18)

{condiciones_eu}

=== FORMATO DE SALIDA (OBLIGATORIO — usar estos headings EXACTOS) ===

Devuelve en formato MARKDOWN con los siguientes headings exactos.
El sistema de extraccion canonica depende de estos headings para almacenar
PP_GRAL, PP_OEn, H_GRAL, H_OEn como datos inmutables del proyecto.

## Matriz de Consistencia

### Pregunta de investigacion principal

¿[Transformacion interrogativa directa del OG]?

### Subpreguntas de investigacion

1. ¿[Subpregunta derivada del OE1]?
2. ¿[Subpregunta derivada del OE2]?
3. ¿[Subpregunta derivada del OE3]?

### Objetivo General

[COPIA TEXTUAL del OG de entrada]

### Objetivos Especificos

- OE1: [COPIA TEXTUAL del OE1]
- OE2: [COPIA TEXTUAL del OE2]
- OE3: [COPIA TEXTUAL del OE3]

### Hipotesis general

Se espera que [prediccion sobre VD con metrica cuantitativa y umbral especifico].

### Hipotesis especificas

- H2: [Hipotesis para VI1/OE1 con metrica cuantitativa]
- H3: [Hipotesis para VI2/OE2 con metrica cuantitativa]
- H4: [Hipotesis para VI3/OE3 con metrica cuantitativa]

### Esquema de variables

| Codigo | Tipo | Nombre | Definicion operacional | Unidad |
|--------|------|--------|----------------------|--------|
| VD | Dependiente | ... | que se mide + como | ... |
| VI1 | Independiente | ... | definicion | ... |
| VM1 | Mediadora | ... | definicion | ... |
| VC1 | Control | ... | definicion | ... |

### Matriz de medicion

| Componente | Variable | Indicadores | Unidad | Tecnica/Instrumento | Fuente | Momento | Observaciones |
|---|---|---|---|---|---|---|---|
| Problema/OG | VD: ... | indicador SMART | ... | ... | ... | T0, T1, T2 | ... |
| OE1 | VI1: ... | indicador SMART | ... | ... | ... | T0, T1 | ... |

### Validacion de consistencia

**Checks cumplidos:**
- [check 1]

**Riesgos detectados:**
- [riesgo 1]"""
