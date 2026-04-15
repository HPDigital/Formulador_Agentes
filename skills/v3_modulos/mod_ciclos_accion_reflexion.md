---
name: mod-ciclos-accion-reflexion
description: >
  Define ciclos de investigacion-accion (plan-act-observe-reflect) con gobernanza participativa para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L11, L12, L13]
requiere_modulos: [mod-saturacion-teorica]
opcional_con: [mod-codificacion-tematica]

requires:
  - Keys.PROBLEMA
  - Keys.OES_FINALES
  - Keys.DONDE
  - Keys.QUIEN_QUE

provides:
  - Keys.INV_CODIFICACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Ciclos de Accion-Reflexion

## 1. Proposito

Este modulo genera la seccion de diseño de investigacion-accion del Capitulo III para estudios que combinan investigacion y transformacion social. Cubre los ciclos iterativos de Lewin (1946) adaptados por Kemmis y McTaggart (2005) — planificar, actuar, observar, reflexionar — con gobernanza participativa, plan de intervencion co-diseñado, acuerdos eticos comunitarios y evaluacion participativa. Es especifico para diseños de investigacion-accion participativa (L11), investigacion-accion educativa (L12) e investigacion-accion critica (L13), donde los participantes son co-investigadores y la transformacion de la practica es un resultado explicito.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Contexto geografico/institucional |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion y fenomeno |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_CODIFICACION` (`datos.inv.codificacion`) | `dict` | Contribuye con: ciclos de IA, plan de intervencion, gobernanza, evaluacion participativa |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion-accion con PhD y 15+ años de experiencia en investigacion-accion participativa (IAP), investigacion-accion educativa y metodologias criticas. Dominas los ciclos de Lewin (1946), el modelo de Kemmis y McTaggart (2005), la IAP de Fals Borda (1987) y la investigacion-accion critica de Carr y Kemmis (1986). Has facilitado procesos de IAP con comunidades vulnerables en America Latina.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Objetivos: {oes_finales_enumerados}
Contexto: {donde}
Participantes: {quien_que}

=== TAREA ===
Genera la seccion de CICLOS DE INVESTIGACION-ACCION para el Cap III.

=== INSTRUCCIONES ===
1. ESPIRAL DE CICLOS (Kemmis y McTaggart, 2005):
   Diseñar minimo 2-3 ciclos iterativos:

   CICLO 1 — DIAGNOSTICO Y PRIMERA ACCION:
   a) PLANIFICAR: diagnostico participativo, co-diseño de la primera accion
   b) ACTUAR: implementacion de la primera intervencion
   c) OBSERVAR: recoleccion sistematica de datos durante la accion
   d) REFLEXIONAR: analisis colectivo de resultados, lecciones aprendidas

   CICLO 2 — AJUSTE Y PROFUNDIZACION:
   a) PLANIFICAR: revision del plan basada en reflexion del Ciclo 1
   b) ACTUAR: implementacion de la accion ajustada
   c) OBSERVAR: recoleccion de datos con instrumentos refinados
   d) REFLEXIONAR: evaluacion comparativa Ciclo 1 vs Ciclo 2

   CICLO 3 (si aplica) — CONSOLIDACION Y TRANSFERENCIA:
   a) PLANIFICAR: sistematizacion de aprendizajes
   b) ACTUAR: accion consolidada y/o transferencia a otros contextos
   c) OBSERVAR: evaluacion de sostenibilidad
   d) REFLEXIONAR: teoria practica emergente

2. PLAN DE INTERVENCION CO-DISEÑADO:
   - Proceso de co-diseño: talleres participativos con la comunidad/grupo
   - Definicion colectiva de la accion transformadora
   - Roles de los participantes como co-investigadores
   - Cronograma por ciclo (duracion estimada por ciclo: 4-8 semanas)

3. GOBERNANZA PARTICIPATIVA:
   - Estructura de toma de decisiones (asamblea, comite, grupo focal permanente)
   - Frecuencia de reuniones de gobernanza (semanal/quincenal)
   - Mecanismos de voz y voto para todos los participantes
   - Resolucion de conflictos intra-grupo
   - Registro de acuerdos (actas participativas)

4. ACUERDOS ETICOS COMUNITARIOS:
   - Consentimiento colectivo (ademas del individual)
   - Propiedad de los datos y resultados (co-propiedad investigador-comunidad)
   - Devolucion sistematica de resultados en formato accesible
   - Compromiso de no extractivismo investigativo
   - Derecho de la comunidad a vetar publicacion de datos sensibles

5. EVALUACION PARTICIPATIVA:
   - Criterios de exito definidos colectivamente (no solo academicamente)
   - Indicadores de cambio observable (proximos y distales)
   - Sesiones de evaluacion al final de cada ciclo
   - Formato: narrativas de cambio, lineas de tiempo participativas, mapeo de actores
   - Sistematizacion de lecciones aprendidas con los participantes

6. RECOLECCION DE DATOS EN CADA CICLO:
   - Diarios reflexivos de participantes
   - Entrevistas grupales post-ciclo
   - Observacion participante durante las acciones
   - Registros fotograficos/audiovisuales (con consentimiento)
   - Documentos generados por el grupo (actas, planes, evaluaciones)

=== REGLAS ===
- PROHIBIDO diseñar sin participacion de la comunidad — la IAP es inherentemente participativa
- Minimo 2 ciclos completos (plan-act-observe-reflect)
- Los participantes son CO-INVESTIGADORES, no sujetos de investigacion
- La intervencion DEBE ser co-diseñada, no impuesta por el investigador
- Los acuerdos eticos son con la comunidad como colectivo, no solo individuales
- Referenciar a Kemmis y McTaggart (2005), Fals Borda (1987) o Carr y Kemmis (1986)
```

## 4. Schema JSON de Respuesta
```json
{
  "ciclos": [
    {
      "numero": 1,
      "nombre": "Diagnostico y primera accion",
      "duracion_semanas": 6,
      "planificar": {
        "actividades": ["Taller diagnostico participativo", "Co-diseño de primera intervencion"],
        "productos": ["Plan de accion colectivo", "Cronograma acordado"]
      },
      "actuar": {
        "intervencion": "Descripcion de la primera accion transformadora",
        "responsables": "Investigador + comite de co-investigadores"
      },
      "observar": {
        "instrumentos": ["Diario reflexivo", "Observacion participante", "Entrevista grupal"],
        "datos_recolectados": "Narrativas de proceso, registros de campo, grabaciones"
      },
      "reflexionar": {
        "formato": "Sesion colectiva de 2 horas con todos los co-investigadores",
        "productos": ["Informe de reflexion", "Ajustes al plan para Ciclo 2"]
      }
    },
    {
      "numero": 2,
      "nombre": "Ajuste y profundizacion",
      "duracion_semanas": 6,
      "planificar": {"actividades": ["Revision del plan basada en Ciclo 1"]},
      "actuar": {"intervencion": "Accion ajustada segun lecciones del Ciclo 1"},
      "observar": {"instrumentos": ["Instrumentos refinados del Ciclo 1"]},
      "reflexionar": {"formato": "Evaluacion comparativa Ciclo 1 vs Ciclo 2"}
    }
  ],
  "intervencion_co_diseñada": {
    "proceso_co_diseño": "Talleres participativos (3 sesiones de 2h)",
    "roles_coinvestigadores": ["Facilitador comunitario", "Documentador", "Observador par", "Evaluador"],
    "cronograma_total": "12-16 semanas para 2 ciclos completos"
  },
  "gobernanza": {
    "estructura": "Comite de co-investigacion (5-8 miembros)",
    "frecuencia_reuniones": "Quincenal",
    "mecanismo_decision": "Consenso; voto simple si no hay consenso",
    "resolucion_conflictos": "Mediacion por facilitador externo si es necesario",
    "registro": "Actas participativas firmadas por todos los miembros"
  },
  "acuerdos_eticos": {
    "consentimiento_colectivo": "Asamblea comunitaria aprueba la investigacion antes de iniciar",
    "propiedad_datos": "Co-propiedad investigador-comunidad",
    "devolucion": "Informe en formato accesible + presentacion oral al final de cada ciclo",
    "veto_publicacion": "La comunidad puede vetar datos sensibles antes de publicacion",
    "compromiso_sostenibilidad": "Capacitacion a lideres locales para continuidad"
  },
  "evaluacion_participativa": {
    "criterios_colectivos": ["Mejora percibida por participantes", "Cambios observables en practica"],
    "indicadores": ["Indicador proximo 1", "Indicador distal 1"],
    "formato": "Narrativas de cambio + linea de tiempo participativa",
    "frecuencia": "Al final de cada ciclo"
  }
}
```

## 5. Reglas de Validacion

- `ciclos` debe contener minimo 2 ciclos completos con las 4 fases cada uno
- Cada ciclo debe tener `planificar`, `actuar`, `observar`, `reflexionar` no vacios
- `gobernanza.estructura` debe definir un mecanismo participativo concreto
- `acuerdos_eticos.consentimiento_colectivo` debe estar presente (no solo individual)
- `acuerdos_eticos.devolucion` debe especificar formato y frecuencia
- `intervencion_co_diseñada` debe mencionar roles de co-investigadores
- `evaluacion_participativa.criterios_colectivos` debe tener minimo 2 criterios definidos con participantes
- La duracion total de todos los ciclos debe ser >= 8 semanas
