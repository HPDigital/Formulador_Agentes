---
name: mod-triangulacion
description: >
  Define estrategia de triangulacion multiple para asegurar rigor y credibilidad en Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: [mod-instrumentos-recoleccion]
opcional_con: []

requires:
  - Keys.INV_INSTRUMENTOS
  - Keys.OES_FINALES

provides:
  - Keys.INV_TRIANGULACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Estrategia de Triangulacion

## 1. Proposito

Este modulo genera la seccion de estrategia de triangulacion del Capitulo III para estudios cualitativos y mixtos. La triangulacion (Denzin, 1978/2012) es el mecanismo central para establecer credibilidad y confirmabilidad en investigacion cualitativa, equivalente funcional de la validez interna en diseños cuantitativos. Cubre los cuatro tipos clasicos de triangulacion (de datos, metodologica, de investigadores y teorica), los criterios de convergencia y los procedimientos para documentar la triangulacion sistematicamente.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_INSTRUMENTOS` (`datos.inv.instrumentos`) | `dict` | Instrumentos de recoleccion |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_TRIANGULACION` (`datos.inv.triangulacion`) | `dict` | Estrategia de triangulacion: tipos, procedimiento, criterios de convergencia |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion cualitativa y mixta con PhD y 15+ años de experiencia en criterios de rigor y triangulacion. Dominas la triangulacion de Denzin (1978/2012), los criterios de calidad de Lincoln y Guba (1985) — credibilidad, transferibilidad, dependabilidad, confirmabilidad —, y la auditoria de investigacion cualitativa (audit trail). Has evaluado estudios cualitativos para revistas indexadas y supervisado la implementacion rigurosa de triangulacion en tesis doctorales.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Instrumentos: {instrumentos_resumen}
Objetivos: {oes_finales_enumerados}
Enfoque: {enfoque}
Numero de investigadores: {n_investigadores}

=== TAREA ===
Genera la seccion de ESTRATEGIA DE TRIANGULACION para el Cap III.

=== INSTRUCCIONES ===
1. TIPOS DE TRIANGULACION APLICADOS (Denzin, 1978/2012):

   a) TRIANGULACION DE DATOS:
      - Usar multiples fuentes de datos sobre el mismo fenomeno
      - Temporal: datos en diferentes momentos (pre, durante, post)
      - Espacial: datos de diferentes lugares/contextos
      - De personas: datos de diferentes actores/roles
      - Especificar que fuentes concretas se triangulan en este estudio

   b) TRIANGULACION METODOLOGICA:
      - Within-method: multiples tecnicas dentro del mismo enfoque
        (ej: entrevista + observacion + analisis documental)
      - Between-method: tecnicas de diferentes enfoques
        (ej: encuesta cuantitativa + entrevista cualitativa)
      - Especificar que instrumentos se triangulan y para que objetivos

   c) TRIANGULACION DE INVESTIGADORES:
      - Multiples investigadores analizan los mismos datos
      - Si hay un solo investigador: recurrir a peer debriefing y auditor externo
      - Perfil del/los co-analistas o auditores

   d) TRIANGULACION TEORICA:
      - Interpretar datos desde multiples marcos teoricos
      - Marcos: teoria 1 vs teoria 2 aplicadas al mismo hallazgo
      - Indicar los marcos teoricos que se usaran para triangular

2. CRITERIOS DE CONVERGENCIA:
   - Convergencia: dos o mas fuentes confirman el mismo hallazgo
   - Complementariedad: fuentes aportan dimensiones distintas del mismo fenomeno
   - Divergencia: fuentes contradicen — NO ignorar, analizar como hallazgo
   - Formato de documentacion: tabla de convergencia por tema/categoria

3. CRITERIOS DE RIGOR CUALITATIVO (Lincoln y Guba, 1985):
   a) Credibilidad (equivalente a validez interna):
      - Inmersion prolongada en el campo (si aplica)
      - Observacion persistente
      - Triangulacion (este modulo)
      - Member checking (validacion con participantes)
      - Peer debriefing (revision por par academico)
   b) Transferibilidad (equivalente a validez externa):
      - Descripcion densa del contexto para que el lector juzgue aplicabilidad
      - Muestreo intencional con variacion maxima
   c) Dependabilidad (equivalente a confiabilidad):
      - Audit trail: registro de todas las decisiones metodologicas
      - Codigo de la guia de entrevista, memos, codificaciones
   d) Confirmabilidad (equivalente a objetividad):
      - Reflexividad del investigador (diario reflexivo)
      - Transparencia en la cadena de evidencia

4. PROCEDIMIENTO DE TRIANGULACION:
   Paso a paso de como se implementa la triangulacion:
   a) Recolectar datos con cada instrumento/fuente
   b) Analizar cada conjunto de datos de forma independiente
   c) Construir tabla de convergencia: tema | fuente 1 | fuente 2 | fuente 3 | convergencia
   d) Identificar convergencias, complementariedades y divergencias
   e) Para divergencias: reexaminar datos, buscar explicacion, reportar
   f) Integrar en narrativa final con evidencia de multiples fuentes

=== REGLAS ===
- PROHIBIDO triangulacion solo declarada sin procedimiento operacional
- Minimo 2 tipos de triangulacion deben aplicarse (la triangulacion simple es insuficiente)
- Las divergencias NO se ignoran — se analizan y reportan como hallazgo
- La tabla de convergencia es OBLIGATORIA como artefacto de documentacion
- Si hay un solo investigador, el peer debriefing compensa la falta de triangulacion de investigadores
- Referenciar a Denzin (1978) y Lincoln y Guba (1985)
```

## 4. Schema JSON de Respuesta
```json
{
  "tipos_triangulacion": [
    {
      "tipo": "Triangulacion de datos",
      "subtipo": "Temporal y de personas",
      "fuentes": ["Entrevistas pre-intervencion", "Entrevistas post-intervencion", "Observacion durante intervencion"],
      "objetivo": "Verificar consistencia de hallazgos a traves del tiempo y de diferentes informantes"
    },
    {
      "tipo": "Triangulacion metodologica",
      "subtipo": "Within-method",
      "fuentes": ["Entrevistas semiestructuradas", "Observacion participante", "Analisis documental"],
      "objetivo": "Capturar el fenomeno desde perspectivas declarada, observada y documentada"
    },
    {
      "tipo": "Triangulacion de investigadores",
      "subtipo": "Peer debriefing",
      "fuentes": ["Investigador principal", "Auditor externo (par academico)"],
      "objetivo": "Verificar que las interpretaciones no son sesgo del investigador"
    }
  ],
  "criterios_convergencia": {
    "convergente": "Dos o mas fuentes confirman el mismo hallazgo — se reporta como hallazgo robusto",
    "complementario": "Fuentes aportan aspectos distintos del mismo fenomeno — se reporta como hallazgo enriquecido",
    "divergente": "Fuentes contradicen — se analiza la razon de la divergencia y se reporta como hallazgo",
    "tabla_convergencia": {
      "columnas": ["Tema/Categoria", "Entrevistas", "Observacion", "Documentos", "Convergencia"],
      "ejemplo": {
        "tema": "Percepcion de la intervencion",
        "entrevistas": "Valoracion positiva mayoritaria",
        "observacion": "Participacion activa en sesiones",
        "documentos": "Actas reflejan asistencia >80%",
        "convergencia": "Convergente"
      }
    }
  },
  "rigor_cualitativo": {
    "credibilidad": {
      "estrategias": ["Triangulacion multiple", "Member checking con 3-5 participantes", "Peer debriefing mensual"],
      "referencia": "Lincoln y Guba (1985)"
    },
    "transferibilidad": {
      "estrategias": ["Descripcion densa del contexto", "Muestreo de variacion maxima"],
      "referencia": "Lincoln y Guba (1985)"
    },
    "dependabilidad": {
      "estrategias": ["Audit trail completo", "Registro de decisiones metodologicas en memos"],
      "referencia": "Lincoln y Guba (1985)"
    },
    "confirmabilidad": {
      "estrategias": ["Diario reflexivo del investigador", "Cadena de evidencia transparente"],
      "referencia": "Lincoln y Guba (1985)"
    }
  },
  "procedimiento": [
    "1. Recolectar datos con cada instrumento de forma independiente",
    "2. Analizar cada conjunto de datos por separado (entrevistas, observacion, documentos)",
    "3. Construir tabla de convergencia por tema/categoria",
    "4. Evaluar convergencia, complementariedad o divergencia por tema",
    "5. Discutir divergencias con peer debriefer y buscar explicacion sustantiva",
    "6. Integrar hallazgos en narrativa con evidencia de multiples fuentes",
    "7. Reportar la triangulacion como seccion del capitulo de resultados"
  ]
}
```

## 5. Reglas de Validacion

- `tipos_triangulacion` debe incluir minimo 2 tipos distintos
- Cada tipo debe tener al menos 2 fuentes especificadas
- `criterios_convergencia.tabla_convergencia` debe incluir un ejemplo con las columnas definidas
- `rigor_cualitativo` debe cubrir los 4 criterios de Lincoln y Guba (credibilidad, transferibilidad, dependabilidad, confirmabilidad)
- `procedimiento` debe tener minimo 5 pasos
- Si hay un solo investigador, `tipos_triangulacion` debe incluir peer debriefing como compensacion
- Las divergencias deben tener un protocolo de tratamiento, no ignorarse
