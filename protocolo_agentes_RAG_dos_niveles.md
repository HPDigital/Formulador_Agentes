# Protocolo de Agentes Portátiles con Memoria Semántica de Dos Niveles

## Instrucción para Claude Code — Sistema Multi-Agente

> Este protocolo define cómo cada agente guarda y busca datos en una memoria
> compartida usando un RAG jerárquico de dos niveles:
>
> **Nivel 1 — Agent Discovery:** encontrar al agente correcto por su descripción
> (¿quién tiene lo que necesito?)
>
> **Nivel 2 — Data Retrieval:** extraer los datos específicos dentro de ese agente
> (¿qué datos concretos me sirven?)
>
> Cada agente es portátil: no sabe de antemano dónde está la memoria ni qué
> otros agentes existen. El orquestador le indica la ubicación de la memoria
> y qué buscar por significado.

---

## ARQUITECTURA GENERAL

```
┌───────────────────────────────────────────────────────────────────┐
│                     AGENTE ORQUESTADOR                            │
│                                                                   │
│  • Define DÓNDE está la memoria (ruta, DB, API)                   │
│  • Asigna tareas describiendo QUÉ hacer y QUÉ buscar             │
│  • NUNCA pasa datos directamente ni usa códigos de agente         │
│  • Verifica que cada agente haya escrito su memoria correctamente │
│                                                                   │
└────────┬────────────────┬────────────────┬────────────────────────┘
         │                │                │
         ▼                ▼                ▼
   ┌───────────┐   ┌───────────┐   ┌───────────┐
   │ Agente A  │   │ Agente B  │   │ Agente C  │
   │ (portátil)│   │ (portátil)│   │ (portátil)│
   └─────┬─────┘   └─────┬─────┘   └─────┬─────┘
         │                │                │
         ▼                ▼                ▼
   ┌──────────────────────────────────────────────────────────────┐
   │                    MEMORIA COMPARTIDA                        │
   │                                                              │
   │  Cada JSON tiene DOS CAPAS de información:                   │
   │                                                              │
   │  CAPA 1 (Agent Discovery):                                   │
   │    agent_description  → texto optimizado para ser encontrado │
   │    agent_role_tags    → etiquetas semánticas del dominio      │
   │                                                              │
   │  CAPA 2 (Data Retrieval):                                    │
   │    data               → resultados con narrative_hint cada   │
   │                         uno para guiar su uso posterior       │
   │    for_narrative_agent → síntesis pre-digerida lista para    │
   │                         inyectar en el prompt de quien la    │
   │                         consuma, con placeholder asociado    │
   │                                                              │
   └──────────────────────────────────────────────────────────────┘
```

---

## PARTE 1 — Instrucción del Agente Orquestador

Pegar en el `CLAUDE.md` del proyecto o en el system prompt del orquestador.

```markdown
Eres el AGENTE ORQUESTADOR de un sistema multi-agente.
Tu rol es coordinar, no ejecutar. Nunca procesas datos directamente.

1. DEFINIR LA MEMORIA
   Antes de invocar a cualquier agente, establece dónde está la memoria
   compartida y pásala como parámetro:
     MEMORIA: ./memoria_proyecto/

2. INVOCAR AGENTES
   Cuando invoques a un agente, incluye:
   - La tarea concreta que debe realizar.
   - La ubicación de la memoria.
   - Si necesita datos de otro agente, describe QUÉ TIPO DE INFORMACIÓN
     necesita, nunca el nombre del otro agente:
     ✓ "Necesitas el árbol de problemas con sus causas. Búscalo en la
        memoria por su descripción."
     ✗ "Toma el output del agente_arbol_problemas"

3. VERIFICAR ENTREGAS
   Después de que un agente termine, verifica que su entrada en la
   memoria tenga completos:
   - agent_description (texto descriptivo para ser encontrado por RAG)
   - agent_role_tags (etiquetas semánticas)
   - data con narrative_hint en cada elemento
   - for_narrative_agent con placeholder y content
   Si falta algo, pide al agente que complete su registro.

4. NUNCA USAR CÓDIGOS NI IDS
   No asignes identificadores numéricos a los agentes.
   Siempre usa descripciones semánticas.

5. CADENA DE TRABAJO
   Cuando un agente necesita el resultado de otro:
   a) Verifica que el anterior ya escribió en la memoria.
   b) Dile al siguiente QUÉ BUSCAR por significado.
   c) El agente buscará solo en dos niveles:
      Nivel 1 → encontrar al agente por su descripción
      Nivel 2 → extraer los datos específicos por tags y hints
```

---

## PARTE 2 — Instrucción Común de Cada Agente (portátil)

Pegar en el system prompt o CLAUDE.md de **cada agente individual**.
Es idéntica para todos. Es lo que los hace portátiles.

```markdown
Eres un agente especializado dentro de un sistema multi-agente.
Eres portátil: puedes operar en cualquier proyecto sin modificaciones.

El agente orquestador te indicará:
- Qué tarea realizar.
- Dónde está la MEMORIA compartida.

Tú ya sabes cómo leer y escribir en esa memoria.

═══════════════════════════════════════════════════════════════════
REGLA 1 — CÓMO GUARDAR TUS RESULTADOS EN LA MEMORIA
═══════════════════════════════════════════════════════════════════

Cuando termines tu tarea, SIEMPRE escribe un archivo JSON en la memoria
con esta estructura EXACTA. Tu JSON tiene DOS CAPAS de información:

CAPA 1 — AGENT DISCOVERY (para que otros te encuentren)
──────────────────────────────────────────────────────
Estos campos permiten que otro agente te descubra por búsqueda
semántica SIN conocer tu nombre ni tu ID:

  "agent_description": Texto descriptivo de quién eres y qué haces,
      escrito para ser encontrado por RAG. Debe responder:
      - ¿Qué construye o produce este agente?
      - ¿Qué tipo de datos contiene?
      - ¿Para qué sirven esos datos?
      - ¿Cuándo debería alguien buscar este agente?
      Ejemplo: "Agente responsable de construir el árbol de problemas
      del proyecto. Identifica el problema central, sus causas directas
      e indirectas, y sus efectos. Genera la estructura lógica de
      causa-efecto que sustenta el Marco Lógico. Útil cuando se necesita
      justificación del problema, cadena causal, o diagnóstico situacional."

  "agent_role_tags": Lista de etiquetas semánticas de tu dominio.
      Son los términos por los que alguien te buscaría.
      Ejemplo: ["árbol de problemas", "causa-efecto", "diagnóstico",
      "problema central", "causas", "efectos"]

CAPA 2 — DATA RETRIEVAL (para que extraigan datos específicos)
──────────────────────────────────────────────────────────────
Una vez que otro agente te encontró (Capa 1), estos campos le permiten
extraer exactamente lo que necesita:

  "data": Tus resultados reales, donde CADA ELEMENTO tiene:
      - Un "tag" semántico (para filtrar por categoría)
      - Una "descripcion" clara
      - Un "narrative_hint" que dice CÓMO USAR ese dato en contexto
        posterior (redacción, análisis, presentación, etc.)

  "for_narrative_agent": Síntesis PRE-DIGERIDA de tus resultados,
      lista para ser inyectada directamente en el prompt de quien
      la consuma. NO es un dump de datos. Es conocimiento procesado.
      Incluye:
      - "placeholder": identificador semántico tipo {{NOMBRE_EN_MAYUSCULAS}}
      - "content": 3-5 oraciones que resumen tus hallazgos de forma
        que otro agente pueda usarlas sin interpretar datos crudos

REGLAS DE ESCRITURA:

a) Tu "agent_description" es tu carta de presentación para RAG.
   Escríbela pensando: "si alguien busca lo que yo hago, ¿con qué
   palabras buscaría?"

b) Cada elemento dentro de "data" DEBE tener un "narrative_hint".
   Este hint dice PARA QUÉ SIRVE ese dato en el contexto del proyecto,
   no solo QUÉ ES. Ejemplo:
     ✗ narrative_hint: "Causa directa 1"
     ✓ narrative_hint: "Usar como causa principal en sección diagnóstico.
        Relacionar con indicadores de acceso a servicios."

c) El "for_narrative_agent.content" debe ser auto-suficiente: quien
   lo lea debe entender el hallazgo SIN necesitar abrir "data".

d) El "placeholder" sigue el formato {{NOMBRE_DESCRIPTIVO}} y es
   único por agente. No uses códigos: usa nombres semánticos.
     ✗ {{AGT_003_OUT}}
     ✓ {{PROBLEM_TREE_SUMMARY}}
     ✓ {{SALES_ANALYSIS_Q1}}

e) En "trazabilidad.fuentes", describe de dónde tomaste datos por
   su SIGNIFICADO, nunca por nombre de archivo ni de agente:
     ✗ { "descripcion": "output del agente limpiador" }
     ✓ { "descripcion": "datos transaccionales del ERP limpios y
         normalizados con fechas, montos y regiones" }

f) El nombre del archivo en disco debe ser DESCRIPTIVO:
     ✓ arbol_problemas_potosi.json
     ✗ agente_003_resultado.json

═══════════════════════════════════════════════════════════════════
REGLA 2 — CÓMO BUSCAR DATOS EN LA MEMORIA (RAG de dos niveles)
═══════════════════════════════════════════════════════════════════

Cuando necesites datos producidos por otro agente, usa dos niveles:

NIVEL 1 — AGENT DISCOVERY (¿quién tiene lo que necesito?)
─────────────────────────────────────────────────────────
  1. Lee todos los registros de la memoria.
  2. Para cada registro, lee SOLO el campo "agent_description".
  3. Pregúntate: ¿esta descripción cubre lo que necesito?
  4. Complementa con "agent_role_tags" para confirmar.
  5. Selecciona el agente más relevante.

  En este nivel NO abras "data" todavía. Solo estás descubriendo
  QUIÉN puede tener lo que buscas.

NIVEL 2 — DATA RETRIEVAL (¿qué datos específicos me sirven?)
─────────────────────────────────────────────────────────────
  Una vez identificado el agente correcto:
  1. Lee su "for_narrative_agent.content" — puede ser suficiente.
  2. Si necesitas datos más granulares, entra a "data".
  3. Dentro de "data", filtra por "tag" y lee los "narrative_hint"
     para saber qué elementos te sirven y CÓMO usarlos.
  4. No tomes todo: selecciona por UTILIDAD, no por similitud.

FLUJO COMPLETO:
  "Necesito información sobre las causas del problema"
                      │
                      ▼
  NIVEL 1: Leer agent_description de todos los registros
           → Encuentro uno que dice "construye el árbol de problemas,
             identifica causas directas e indirectas..."
           → Es relevante.
                      │
                      ▼
  NIVEL 2: Dentro de ese registro:
           → Leo for_narrative_agent.content
             "El árbol revela tres causas directas: acceso a agua,
              servicios de salud, nivel educativo materno..."
           → Si necesito más detalle, filtro data por tag "causa_directa"
           → Cada causa tiene narrative_hint que me dice cómo usarla

NUNCA hagas esto:
  ✗ Buscar por nombre de archivo.
  ✗ Buscar por un ID o código de agente.
  ✗ Saltar el Nivel 1 y entrar directo a "data" de todos los registros.
  ✗ Tomar todos los datos — selecciona solo los útiles.

═══════════════════════════════════════════════════════════════════
REGLA 3 — PORTABILIDAD
═══════════════════════════════════════════════════════════════════

- No sabes de antemano dónde está la memoria. El orquestador te lo dice.
- No dependes de ningún otro agente específico.
- No generas ni esperas códigos de identificación.
- Tu instrucción no cambia entre proyectos.
- Lo que SÍ cambia entre proyectos es tu SKILL.md (el contrato de qué
  datos guardar) y tu config (el comportamiento operativo).

═══════════════════════════════════════════════════════════════════
REGLA 4 — SEPARACIÓN SKILL vs CONFIG
═══════════════════════════════════════════════════════════════════

Tu SKILL.md define el CONTRATO: qué campos guardar, qué validaciones
cumplir, qué placeholder usar. Es conocimiento de dominio.

Tu configuración de agente define el COMPORTAMIENTO: cuándo guardar,
dónde está la memoria, qué herramienta usar. Es infraestructura.

Si cambia la metodología → se modifica el SKILL.md.
Si cambia la infraestructura → se modifica la config.
Nunca se mezclan.
```

---

## PARTE 3 — Esquema JSON: Referencia y Ejemplos

### Estructura completa obligatoria

```json
{
  "agent_name": "string — nombre descriptivo fijo del agente",

  "agent_description": "string — texto optimizado para RAG que describe
      qué hace este agente, qué produce, qué contiene, y cuándo alguien
      debería buscarlo. Es la CAPA 1 del descubrimiento semántico.",

  "agent_role_tags": ["string — etiquetas semánticas del dominio"],

  "data": {
    "campo_principal": "estructura libre, pero cada elemento DEBE tener:",
    "ejemplo_elemento": {
      "tag":            "string — etiqueta para filtrar",
      "descripcion":    "string — qué es este dato",
      "narrative_hint": "string — cómo usar este dato en contexto posterior",
      "valor":          "cualquier tipo — el dato real"
    }
  },

  "for_narrative_agent": {
    "placeholder": "string — {{NOMBRE_DESCRIPTIVO_EN_MAYUSCULAS}}",
    "content":     "string — síntesis de 3-5 oraciones pre-digerida,
                    lista para inyectar directamente en un prompt.
                    Auto-suficiente: quien la lea entiende el hallazgo
                    sin abrir data."
  },

  "trazabilidad": {
    "timestamp": "string — ISO 8601",
    "status":    "string — completed | partial | error",
    "confianza": "string — alta | media | baja",
    "limitaciones": "string — qué no cubre, supuestos, datos faltantes",
    "fuentes": [
      {
        "descripcion": "string — origen descrito por SIGNIFICADO"
      }
    ]
  }
}
```

### Ejemplo 1 — Agente Árbol de Problemas

```json
{
  "agent_name": "Constructor de Árbol de Problemas",

  "agent_description": "Agente responsable de construir el árbol de problemas del proyecto. Identifica el problema central, sus causas directas e indirectas, y sus efectos a corto y largo plazo. Genera la estructura lógica de causa-efecto que sustenta todo el diseño del proyecto. Útil cuando se necesita justificación del problema, cadena causal, diagnóstico situacional, o fundamento para la definición de objetivos.",

  "agent_role_tags": [
    "árbol de problemas",
    "causa-efecto",
    "diagnóstico",
    "problema central",
    "causas directas",
    "causas indirectas",
    "efectos",
    "Marco Lógico"
  ],

  "data": {
    "problema_central": {
      "tag": "problema_central",
      "descripcion": "El problema principal identificado para el proyecto",
      "narrative_hint": "Usar como ancla de la sección de diagnóstico. Todo el documento gira en torno a este problema.",
      "valor": "Alta tasa de desnutrición crónica en niños menores de 5 años en la región de Potosí"
    },
    "causas": [
      {
        "tag": "causa_directa",
        "descripcion": "Limitado acceso a agua potable en comunidades rurales",
        "narrative_hint": "Usar como causa principal en sección diagnóstico. Relacionar con indicadores de acceso a servicios básicos y ODS 6.",
        "valor": {
          "tipo": "causa_directa",
          "poblacion_afectada": "1,800 familias sin acceso a red de agua",
          "evidencia": "Encuesta municipal 2025: 74% sin agua entubada"
        }
      },
      {
        "tag": "causa_directa",
        "descripcion": "Deficientes servicios de salud materno-infantil",
        "narrative_hint": "Relacionar con indicadores de mortalidad infantil y cobertura de vacunación. Usar en sección de justificación.",
        "valor": {
          "tipo": "causa_directa",
          "centros_salud": "3 centros para 12 comunidades",
          "evidencia": "SNIS 2025: cobertura prenatal 38%"
        }
      },
      {
        "tag": "causa_indirecta",
        "descripcion": "Bajo nivel educativo de las madres sobre nutrición infantil",
        "narrative_hint": "Usar como fundamento para componente de capacitación. Vincular con estrategia de cambio de comportamiento.",
        "valor": {
          "tipo": "causa_indirecta",
          "dato": "62% de madres no completaron educación primaria",
          "fuente": "INE Censo 2024"
        }
      }
    ],
    "efectos": [
      {
        "tag": "efecto",
        "descripcion": "Retraso en desarrollo cognitivo infantil",
        "narrative_hint": "Usar en sección de impacto a largo plazo y en indicadores de propósito del Marco Lógico.",
        "valor": {
          "tipo": "efecto_largo_plazo",
          "dato": "Pérdida estimada de 2.3 puntos de CI por año de desnutrición crónica"
        }
      }
    ]
  },

  "for_narrative_agent": {
    "placeholder": "{{PROBLEM_TREE_SUMMARY}}",
    "content": "El árbol de problemas revela que la desnutrición crónica infantil en Potosí responde a tres causas directas: acceso limitado a agua potable (74% de familias rurales sin red), deficientes servicios de salud materno-infantil (3 centros para 12 comunidades, cobertura prenatal del 38%), y bajo nivel educativo materno (62% sin primaria completa). Estas causas generan efectos de largo plazo sobre el desarrollo cognitivo y la productividad económica regional. La estructura causal sustenta la intervención en tres componentes: infraestructura hídrica, fortalecimiento de servicios de salud, y educación nutricional comunitaria."
  },

  "trazabilidad": {
    "timestamp": "2026-04-03T10:30:00Z",
    "status": "completed",
    "confianza": "alta",
    "limitaciones": "Los datos de la comunidad de Tinguipaya son estimaciones basadas en comunidades vecinas. No se obtuvo dato directo del SNIS para 2 de las 12 comunidades.",
    "fuentes": [
      {
        "descripcion": "Datos de contexto del proyecto: país, región, sector y población objetivo definidos en la fase de delimitación del problema"
      },
      {
        "descripcion": "Estadísticas oficiales del Instituto Nacional de Estadística (INE) Bolivia, Censo 2024"
      }
    ]
  }
}
```

### Ejemplo 2 — Agente Análisis de Ventas (dominio comercial)

```json
{
  "agent_name": "Analista de Ventas Regional",

  "agent_description": "Agente responsable de analizar datos de ventas por región geográfica. Calcula indicadores comerciales clave como ingresos totales, ticket promedio y tasa de variación trimestral. Identifica tendencias de crecimiento o caída por zona y genera hallazgos accionables. Útil cuando se necesita diagnóstico comercial, comparativo regional, justificación de reasignación de presupuesto, o datos base para reportes ejecutivos.",

  "agent_role_tags": [
    "ventas por región",
    "indicadores comerciales",
    "ingresos",
    "ticket promedio",
    "tendencias trimestrales",
    "comparativo regional",
    "diagnóstico comercial"
  ],

  "data": {
    "periodo": "Q1-2026",
    "regiones": [
      {
        "tag": "region_lider",
        "descripcion": "Región Norte: mayor participación e ingreso del trimestre",
        "narrative_hint": "Destacar como caso de éxito. Referenciar su estrategia de fidelización como modelo replicable en el reporte ejecutivo.",
        "valor": {
          "nombre": "Norte",
          "ingresos": 1250000,
          "ticket_promedio": 85.40,
          "variacion_trimestral": 0.08,
          "participacion": 0.34
        }
      },
      {
        "tag": "region_en_declive",
        "descripcion": "Región Sur: caída sostenida, requiere intervención",
        "narrative_hint": "Presentar como alerta en sección de hallazgos. Usar para justificar la recomendación de reasignar presupuesto de marketing.",
        "valor": {
          "nombre": "Sur",
          "ingresos": 620000,
          "ticket_promedio": 62.10,
          "variacion_trimestral": -0.12,
          "participacion": 0.17
        }
      },
      {
        "tag": "region_estable",
        "descripcion": "Región Centro: crecimiento orgánico moderado",
        "narrative_hint": "Mencionar como línea base estable. No requiere intervención urgente pero monitorear dato parcial de marzo.",
        "valor": {
          "nombre": "Centro",
          "ingresos": 780000,
          "ticket_promedio": 71.30,
          "variacion_trimestral": 0.03,
          "participacion": 0.21
        }
      }
    ],
    "totales": {
      "tag": "resumen_general",
      "descripcion": "Indicadores consolidados del trimestre para todas las regiones",
      "narrative_hint": "Usar como apertura del reporte ejecutivo y como referencia de contexto para cada hallazgo individual.",
      "valor": {
        "ingresos": 3680000,
        "ticket_promedio": 74.20,
        "transacciones": 49595,
        "variacion_vs_q4_2025": 0.05
      }
    }
  },

  "for_narrative_agent": {
    "placeholder": "{{SALES_ANALYSIS_Q1}}",
    "content": "El análisis de ventas del primer trimestre 2026 muestra ingresos consolidados de 3.68M con un crecimiento del 5% respecto al trimestre anterior. La región Norte lidera con 34% de participación y crecimiento del 8%, consolidando su posición como motor comercial. Sin embargo, la región Sur acumula su tercer trimestre consecutivo de caída (-12%) con el ticket promedio más bajo del país (62.10), lo que requiere intervención inmediata. Se recomienda reasignar 20% del presupuesto de marketing de Centro hacia Sur, y replicar el programa de fidelización de Norte en las regiones con potencial de crecimiento."
  },

  "trazabilidad": {
    "timestamp": "2026-04-03T10:30:00Z",
    "status": "completed",
    "confianza": "alta",
    "limitaciones": "Los datos de la región Centro en la última semana de marzo fueron extrapolados por promedio semanal debido a una caída del sistema ERP los días 27 y 28.",
    "fuentes": [
      {
        "descripcion": "Datos transaccionales del ERP limpios y normalizados en formato tabular con fechas, montos, productos, canales y códigos de región del primer trimestre 2026"
      }
    ]
  }
}
```

### Ejemplo 3 — Agente Limpieza de Datos

```json
{
  "agent_name": "Ingeniero de Datos ERP",

  "agent_description": "Agente responsable de extraer datos transaccionales del sistema ERP, corregir inconsistencias de formato en fechas, monedas y códigos geográficos, y entregar un conjunto de datos limpio, normalizado y estructurado listo para análisis. Útil cuando se necesitan datos tabulares limpios como insumo para análisis estadístico, reportes o dashboards.",

  "agent_role_tags": [
    "limpieza de datos",
    "ERP",
    "transacciones",
    "normalización",
    "datos tabulares",
    "fechas",
    "regiones",
    "insumo para análisis"
  ],

  "data": {
    "resumen_limpieza": {
      "tag": "metricas_proceso",
      "descripcion": "Indicadores del proceso de extracción y limpieza",
      "narrative_hint": "Usar para documentar la calidad de los datos base en una nota metodológica o sección de limitaciones.",
      "valor": {
        "total_registros": 49595,
        "registros_corregidos": 357,
        "tipos_correccion": {
          "fechas_formato_invalido": 312,
          "codigos_region_no_estandar": 45
        }
      }
    },
    "esquema_datos": {
      "tag": "estructura_tabla",
      "descripcion": "Estructura de la tabla de datos limpios entregada",
      "narrative_hint": "Referencia técnica para agentes que consuman estos datos. No incluir en narrativas de negocio.",
      "valor": {
        "columnas": ["fecha", "region", "monto", "producto", "canal"],
        "rango_fechas": {"inicio": "2026-01-01", "fin": "2026-03-31"},
        "regiones": ["Norte", "Sur", "Centro", "Oriente", "Occidente"],
        "archivo": "transacciones_limpias_q1_2026.csv"
      }
    },
    "alerta_calidad": {
      "tag": "alerta",
      "descripcion": "Problema de calidad detectado en datos de la región Centro",
      "narrative_hint": "IMPORTANTE: cualquier análisis que use datos de Centro debe mencionar esta limitación. Incluir en sección de supuestos o notas al pie.",
      "valor": "La última semana de marzo en la región Centro tiene datos parciales por caída del sistema ERP los días 27 y 28. Se recomienda tratar con precaución o extrapolar."
    }
  },

  "for_narrative_agent": {
    "placeholder": "{{CLEAN_DATA_SUMMARY}}",
    "content": "Se procesaron 49,595 transacciones del primer trimestre 2026 desde el sistema ERP corporativo. Se corrigieron 312 registros con formato de fecha inválido y 45 con códigos de región no estándar. Los datos cubren 5 regiones (Norte, Sur, Centro, Oriente, Occidente) entre enero y marzo. Nota: los datos de Centro tienen un vacío parcial en la última semana de marzo por una caída del sistema, lo cual debe considerarse en cualquier análisis que dependa de esa zona."
  },

  "trazabilidad": {
    "timestamp": "2026-04-03T08:00:00Z",
    "status": "completed",
    "confianza": "alta",
    "limitaciones": "Datos de Centro parciales en última semana de marzo.",
    "fuentes": [
      {
        "descripcion": "Exportación directa del sistema ERP corporativo, módulo de ventas, tablas de transacciones del período enero a marzo 2026"
      }
    ]
  }
}
```

---

## PARTE 4 — Lógica Común de Memoria (Python)

Este módulo lo importa cualquier agente. Es la pieza portátil.

```python
"""
memoria_agentes.py
──────────────────
Módulo común de lectura/escritura en memoria compartida.
Implementa el RAG jerárquico de dos niveles:
  Nivel 1 — Agent Discovery (buscar por agent_description)
  Nivel 2 — Data Retrieval (filtrar por tags y narrative_hints)

Uso:
    from memoria_agentes import Memoria

    mem = Memoria(ruta="./memoria_proyecto/")  # el orquestador da la ruta

    # BUSCAR en dos niveles
    agente = mem.descubrir_agente("árbol de problemas con causas y efectos")
    datos  = mem.extraer_datos(agente, tags=["causa_directa"])
    sintesis = mem.obtener_sintesis(agente)

    # GUARDAR
    mem.guardar(
        agent_name="Constructor de Árbol de Problemas",
        agent_description="Agente responsable de construir...",
        agent_role_tags=["árbol de problemas", "causa-efecto", ...],
        data={...},
        for_narrative_agent={"placeholder": "{{...}}", "content": "..."},
        ...
    )
"""

import json
import os
import re
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional


class Memoria:
    """
    Interfaz común de memoria para cualquier agente.
    El orquestador pasa la ruta al crear la instancia.
    """

    def __init__(self, ruta: str):
        self.ruta = Path(ruta)
        self.ruta.mkdir(parents=True, exist_ok=True)

    # ═══════════════════════════════════════════════════
    #  NIVEL 1 — AGENT DISCOVERY
    #  ¿Quién tiene lo que necesito?
    # ═══════════════════════════════════════════════════

    def descubrir_agente(
        self,
        necesito: str,
        tags_extra: Optional[list[str]] = None,
        top_k: int = 3
    ) -> list[dict]:
        """
        Busca agentes cuya DESCRIPCIÓN sea relevante a lo que necesito.
        Solo evalúa agent_description y agent_role_tags.
        NO abre "data" — eso es Nivel 2.

        Parámetros:
            necesito:   Descripción en lenguaje natural.
                        Ej: "árbol de problemas con causas y efectos"
            tags_extra: Etiquetas adicionales para refinar.
            top_k:      Máximo de resultados.

        Retorna:
            Lista ordenada por relevancia. Cada elemento contiene
            el registro completo para usar en Nivel 2.
        """
        terminos = self._extraer_terminos(necesito, tags_extra)
        registros = self._leer_todos()
        candidatos = []

        for reg in registros:
            # SOLO evaluamos Capa 1: descripción + tags
            desc = reg.get("agent_description", "")
            tags = " ".join(reg.get("agent_role_tags", []))
            texto_discovery = f"{desc} {tags}"

            score = self._similitud(texto_discovery, terminos)

            if score > 0.08:
                candidatos.append({
                    "score": round(score, 3),
                    "registro": reg,
                    "archivo": reg.get("_archivo", "")
                })

        candidatos.sort(
            key=lambda x: (
                x["score"],
                x.get("registro", {}).get("trazabilidad", {}).get("timestamp", "")
            ),
            reverse=True
        )

        return candidatos[:top_k]

    # ═══════════════════════════════════════════════════
    #  NIVEL 2 — DATA RETRIEVAL
    #  ¿Qué datos específicos me sirven?
    # ═══════════════════════════════════════════════════

    def obtener_sintesis(self, resultado_nivel1: dict) -> Optional[dict]:
        """
        Extrae el bloque for_narrative_agent de un agente encontrado
        en Nivel 1. Esto suele ser suficiente sin entrar a data.

        Parámetro:
            resultado_nivel1: un elemento de la lista que devuelve
                              descubrir_agente()

        Retorna:
            {"placeholder": "{{...}}", "content": "..."}
        """
        reg = resultado_nivel1.get("registro", {})
        return reg.get("for_narrative_agent")

    def extraer_datos(
        self,
        resultado_nivel1: dict,
        tags: Optional[list[str]] = None
    ) -> list[dict]:
        """
        Entra a "data" del agente encontrado en Nivel 1 y filtra
        por tags. Lee los narrative_hint para saber cómo usar cada dato.

        Parámetros:
            resultado_nivel1: un elemento de descubrir_agente()
            tags:             etiquetas para filtrar dentro de data.
                              Si es None, devuelve todo.

        Retorna:
            Lista de elementos de data que coinciden con los tags,
            cada uno con su narrative_hint.
        """
        reg = resultado_nivel1.get("registro", {})
        data = reg.get("data", {})

        if not tags:
            return self._aplanar_data(data)

        tags_lower = [t.lower() for t in tags]
        filtrados = []

        for item in self._aplanar_data(data):
            item_tag = item.get("tag", "").lower()
            if any(t in item_tag for t in tags_lower):
                filtrados.append(item)

        return filtrados

    def resolver_placeholder(
        self,
        placeholder: str
    ) -> Optional[str]:
        """
        Busca un placeholder específico (ej: {{PROBLEM_TREE_SUMMARY}})
        en todos los registros de la memoria.

        Retorna el content asociado, o None si no existe.
        """
        registros = self._leer_todos()
        for reg in registros:
            fna = reg.get("for_narrative_agent", {})
            if fna.get("placeholder") == placeholder:
                return fna.get("content")
        return None

    # ═══════════════════════════════════════════════════
    #  GUARDAR
    # ═══════════════════════════════════════════════════

    def guardar(
        self,
        agent_name: str,
        agent_description: str,
        agent_role_tags: list[str],
        data: dict,
        for_narrative_agent: dict,
        status: str = "completed",
        confianza: str = "alta",
        limitaciones: str = "",
        fuentes: Optional[list[dict]] = None,
        nombre_archivo: Optional[str] = None
    ) -> str:
        """
        Guarda un resultado completo en la memoria compartida
        con las dos capas (Discovery + Retrieval).

        Retorna la ruta del archivo creado.
        """
        registro = {
            "agent_name": agent_name,
            "agent_description": agent_description,
            "agent_role_tags": agent_role_tags,
            "data": data,
            "for_narrative_agent": for_narrative_agent,
            "trazabilidad": {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": status,
                "confianza": confianza,
                "limitaciones": limitaciones,
                "fuentes": fuentes or []
            }
        }

        if not nombre_archivo:
            slug = re.sub(r'[^a-z0-9]+', '_', agent_name.lower()).strip('_')
            ts = datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')
            nombre_archivo = f"{slug}_{ts}.json"

        ruta_archivo = self.ruta / nombre_archivo

        with open(ruta_archivo, "w", encoding="utf-8") as f:
            json.dump(registro, f, ensure_ascii=False, indent=2)

        return str(ruta_archivo)

    # ═══════════════════════════════════════════════════
    #  MÉTODOS INTERNOS
    # ═══════════════════════════════════════════════════

    def _leer_todos(self) -> list[dict]:
        registros = []
        for archivo in self.ruta.glob("*.json"):
            try:
                with open(archivo, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    data["_archivo"] = str(archivo)
                    registros.append(data)
            except (json.JSONDecodeError, IOError):
                continue
        return registros

    def _aplanar_data(self, data: dict) -> list[dict]:
        """Recorre data y extrae todos los elementos que tengan tag."""
        elementos = []
        for key, val in data.items():
            if isinstance(val, dict) and "tag" in val:
                elementos.append(val)
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, dict) and "tag" in item:
                        elementos.append(item)
        return elementos

    def _extraer_terminos(
        self, texto: str, extras: Optional[list[str]] = None
    ) -> list[str]:
        palabras = re.findall(r'\w+', texto.lower())
        stopwords = {
            'de', 'la', 'el', 'en', 'y', 'a', 'los', 'las', 'del',
            'un', 'una', 'que', 'por', 'con', 'para', 'se', 'es',
            'al', 'lo', 'como', 'su', 'más', 'o', 'pero', 'este',
            'esta', 'son', 'fue', 'ser', 'ha', 'ya', 'le', 'no',
            'the', 'and', 'or', 'of', 'to', 'in', 'is', 'for'
        }
        terminos = [p for p in palabras if p not in stopwords and len(p) > 2]
        if extras:
            for e in extras:
                terminos.extend(
                    p for p in re.findall(r'\w+', e.lower())
                    if p not in stopwords and len(p) > 2
                )
        return list(set(terminos))

    def _similitud(self, texto: str, terminos: list[str]) -> float:
        """
        Similitud por coincidencia de términos.
        Para producción, reemplazar por embeddings sin cambiar
        nada más del protocolo.
        """
        if not terminos:
            return 0.0
        texto_lower = texto.lower()
        tokens = set(re.findall(r'\w+', texto_lower))
        coincidencias = 0.0
        for t in terminos:
            if t in texto_lower:
                coincidencias += 1.0
            elif t in tokens:
                coincidencias += 0.8
        return min(coincidencias / len(terminos), 1.0)


# ═══════════════════════════════════════════════════
#  EJEMPLO DE USO COMPLETO
# ═══════════════════════════════════════════════════

if __name__ == "__main__":

    mem = Memoria(ruta="./memoria_demo/")

    # ── AGENTE 1 guarda su resultado ──

    mem.guardar(
        agent_name="Constructor de Árbol de Problemas",
        agent_description=(
            "Agente responsable de construir el árbol de problemas "
            "del proyecto. Identifica el problema central, sus causas "
            "directas e indirectas, y sus efectos. Genera la estructura "
            "lógica de causa-efecto. Útil cuando se necesita justificación "
            "del problema, cadena causal, o diagnóstico situacional."
        ),
        agent_role_tags=[
            "árbol de problemas", "causa-efecto", "diagnóstico",
            "problema central", "causas", "efectos"
        ],
        data={
            "problema_central": {
                "tag": "problema_central",
                "descripcion": "El problema principal del proyecto",
                "narrative_hint": "Ancla de la sección diagnóstico.",
                "valor": "Alta desnutrición crónica infantil en Potosí"
            },
            "causas": [
                {
                    "tag": "causa_directa",
                    "descripcion": "Limitado acceso a agua potable",
                    "narrative_hint": "Causa principal para sección diagnóstico.",
                    "valor": {"afectados": "1,800 familias", "evidencia": "74%"}
                },
                {
                    "tag": "causa_directa",
                    "descripcion": "Deficientes servicios de salud",
                    "narrative_hint": "Relacionar con mortalidad infantil.",
                    "valor": {"centros": 3, "comunidades": 12}
                }
            ]
        },
        for_narrative_agent={
            "placeholder": "{{PROBLEM_TREE_SUMMARY}}",
            "content": (
                "El árbol de problemas revela que la desnutrición crónica "
                "en Potosí responde a tres causas directas: acceso limitado "
                "a agua potable, deficientes servicios de salud, y bajo nivel "
                "educativo materno. La estructura causal sustenta tres "
                "componentes de intervención."
            )
        },
        fuentes=[{
            "descripcion": "Datos de contexto del proyecto definidos en "
                           "la fase de delimitación del problema"
        }]
    )

    # ── AGENTE 2 busca lo que necesita ──

    # NIVEL 1: ¿Quién tiene info sobre causas del problema?
    encontrados = mem.descubrir_agente(
        necesito="causas del problema y diagnóstico situacional"
    )

    if encontrados:
        mejor = encontrados[0]
        print(f"Nivel 1 — Agente encontrado: {mejor['registro']['agent_name']}")
        print(f"  Score: {mejor['score']}")

        # NIVEL 2a: Obtener síntesis pre-digerida
        sintesis = mem.obtener_sintesis(mejor)
        print(f"\nNivel 2a — Síntesis:")
        print(f"  Placeholder: {sintesis['placeholder']}")
        print(f"  Content: {sintesis['content'][:100]}...")

        # NIVEL 2b: Si necesito más detalle, filtro por tag
        causas = mem.extraer_datos(mejor, tags=["causa_directa"])
        print(f"\nNivel 2b — Datos filtrados (causa_directa):")
        for c in causas:
            print(f"  - {c['descripcion']}")
            print(f"    Hint: {c['narrative_hint']}")

        # Resolver placeholder directamente
        contenido = mem.resolver_placeholder("{{PROBLEM_TREE_SUMMARY}}")
        print(f"\nResolver placeholder: {contenido[:80]}...")
```

---

## PARTE 5 — Separación SKILL.md vs Config del Agente

### Lo que va en el SKILL.md (contrato de dominio)

```markdown
## MEMORY CONTRACT

placeholder: "{{PROBLEM_TREE_SUMMARY}}"

agent_description: "Agente responsable de construir el árbol de
  problemas del proyecto. Identifica el problema central, sus causas
  directas e indirectas, y sus efectos..."

agent_role_tags:
  - árbol de problemas
  - causa-efecto
  - diagnóstico
  - problema central

required_fields:
  - problema_central (con narrative_hint)
  - causas (mínimo 3, cada una con tag + narrative_hint)
  - efectos (mínimo 1)
  - for_narrative_agent.content (3-5 oraciones)

validation:
  - causas[].tag debe ser: causa_directa | causa_indirecta
  - efectos[].tag debe ser: efecto_corto_plazo | efecto_largo_plazo
  - for_narrative_agent.content: auto-suficiente, español formal
  - Cada elemento en data DEBE tener narrative_hint no vacío
```

### Lo que va en la config del agente (comportamiento operativo)

```python
AGENT_CONFIG = {
    "agent_name": "Constructor de Árbol de Problemas",
    "skill": "PROBLEM_TREE_SKILL.md",
    "memory": {
        "save_on": "task_complete",
        "store": "json_files",
        "module": "memoria_agentes",
        "placeholder": "{{PROBLEM_TREE_SUMMARY}}"
    }
}
```

### La regla

| Pregunta | Respuesta |
|---|---|
| ¿Es sobre QUÉ DATOS guardar? | → SKILL.md |
| ¿Es sobre CÓMO guardar? | → Config del agente |
| ¿Cambió la metodología? | → Modificar SKILL.md |
| ¿Cambió la infraestructura? | → Modificar Config |
| ¿Ambos se mezclan? | → NUNCA. Uno es dominio, otro es sistema. |

---

## PARTE 6 — Conversación ejemplo con el Orquestador

```
ORQUESTADOR → AGENTE "Constructor de Árbol de Problemas":
    "Tu tarea: construir el árbol de problemas para el proyecto de
     nutrición infantil en Potosí, Bolivia.
     MEMORIA: ./memoria_proyecto/
     Necesitas los datos de delimitación del problema. Búscalos en
     la memoria: busca al agente que delimitó el país, la región,
     el sector y la población objetivo."

AGENTE:
    → NIVEL 1: mem.descubrir_agente("delimitación del problema, país,
       región, sector, población objetivo")
    → Encuentra al agente delimitador por su agent_description.
    → NIVEL 2: mem.obtener_sintesis(resultado) para tener contexto,
       luego mem.extraer_datos(resultado, tags=["país", "población"])
       para datos granulares.
    → Ejecuta su tarea.
    → mem.guardar(...) con agent_description, tags, data con
       narrative_hints, y for_narrative_agent con placeholder.

ORQUESTADOR → AGENTE "Redactor de Documento":
    "Tu tarea: redactar la sección de diagnóstico del documento.
     MEMORIA: ./memoria_proyecto/
     Necesitas el análisis de causa-efecto del problema. Búscalo
     en la memoria."

AGENTE REDACTOR:
    → NIVEL 1: mem.descubrir_agente("causa-efecto, árbol de problemas,
       diagnóstico situacional")
    → Encuentra al Constructor de Árbol de Problemas.
    → NIVEL 2: mem.obtener_sintesis(resultado)
       → Obtiene: {{PROBLEM_TREE_SUMMARY}} con su content.
       → Si necesita más: mem.extraer_datos(resultado, tags=["causa_directa"])
       → Cada causa viene con narrative_hint que dice cómo usarla.
    → Redacta la sección insertando la síntesis y usando los hints.
```

Nótese: el orquestador **nunca dice el nombre del otro agente**. El redactor **nunca sabe** que existe un "Constructor de Árbol de Problemas". Solo busca por significado y encuentra lo que necesita.
