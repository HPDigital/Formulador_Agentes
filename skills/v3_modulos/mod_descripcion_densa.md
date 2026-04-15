---
name: mod-descripcion-densa
description: >
  Define protocolo de descripcion densa etnografica con guia de observacion y notas de campo para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L01, L07]
requiere_modulos: [mod-saturacion-teorica]
opcional_con: [mod-codificacion-tematica]

requires:
  - Keys.PROBLEMA
  - Keys.DONDE
  - Keys.QUIEN_QUE

provides:
  - Keys.INV_CODIFICACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Descripcion Densa (Thick Description)

## 1. Proposito

Este modulo genera la seccion de protocolo de descripcion densa del Capitulo III para estudios etnograficos. Basado en el concepto de Geertz (1973), la descripcion densa va mas alla de la mera observacion para capturar las capas de significado cultural que los actores asignan a sus practicas. Cubre la estrategia de entrada al campo, el rol del investigador (observador participante vs no participante), la guia de observacion estructurada, el formato de notas de campo y el protocolo de reflexividad. Es esencial para diseños etnograficos (L01) y estudios de caso etnograficos (L07) donde la inmersion prolongada es el metodo central.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.DONDE` (`datos.f0.donde`) | `str` | Contexto geografico/institucional |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion y fenomeno |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_CODIFICACION` (`datos.inv.codificacion`) | `dict` | Contribuye a la estrategia de codificacion con elementos etnograficos: guia de observacion, notas de campo, reflexividad |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion cualitativa con PhD y 15+ años de experiencia en etnografia y trabajo de campo prolongado. Dominas la descripcion densa de Geertz (1973), la observacion participante de Spradley (1980), los protocolos de notas de campo de Emerson, Fretz y Shaw (2011) y la reflexividad metodologica de Hammersley y Atkinson (2019). Has conducido etnografias en contextos educativos, comunitarios y organizacionales en America Latina.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Contexto (donde): {donde}
Poblacion y fenomeno: {quien_que}

=== TAREA ===
Genera la seccion de PROTOCOLO DE DESCRIPCION DENSA para el Cap III.

=== INSTRUCCIONES ===
1. ESTRATEGIA DE ENTRADA AL CAMPO:
   - Contacto inicial: gatekeepers, permisos institucionales, presentacion del estudio
   - Fase de rapport: duracion estimada (2-4 semanas), actividades de familiarizacion
   - Negociacion de acceso: areas permitidas, horarios, restricciones
   - Compromiso etico con la comunidad: devolucion de resultados, anonimizacion

2. ROL DEL INVESTIGADOR:
   - Posicion en el continuo participacion-observacion (Gold, 1958):
     * Participante completo → Participante como observador → Observador como participante → Observador completo
   - Justificacion de la posicion elegida para este estudio
   - Gestion de la subjetividad: diario reflexivo, supervision con director de tesis
   - Consideraciones de posicionalidad: genero, edad, clase, origen del investigador

3. GUIA DE OBSERVACION ESTRUCTURADA:
   Dimensiones a observar (Spradley, 1980):
   a) Espacio: distribucion fisica, mobiliario, recursos materiales
   b) Actores: quienes estan presentes, roles, jerarquias visibles
   c) Actividades: que hacen, secuencias, rutinas, rituales
   d) Objetos: artefactos, documentos, tecnologia en uso
   e) Actos: acciones puntuales y su significado contextual
   f) Eventos: ocasiones especiales, reuniones, celebraciones
   g) Tiempo: temporalidad, duracion, frecuencia de actividades
   h) Metas: objetivos que persiguen los actores (declarados y observados)
   i) Sentimientos: emociones expresadas, clima afectivo del grupo

4. FORMATO DE NOTAS DE CAMPO (Emerson et al., 2011):
   - Notas descriptivas: lo observado (sin interpretacion)
   - Notas reflexivas: interpretaciones, preguntas, conexiones teoricas
   - Notas metodologicas: decisiones sobre el proceso, ajustes
   - Plantilla: fecha | hora | lugar | duracion | participantes presentes | descripcion | reflexion
   - Frecuencia: notas inmediatas (jottings) + expansion dentro de las 24 horas

5. DURACION Y PERIODICIDAD DEL TRABAJO DE CAMPO:
   - Duracion total: minimo 3-6 meses de inmersion
   - Frecuencia de visitas: minimo 3 dias/semana
   - Horas por visita: 3-5 horas minimo
   - Fases: exploracion (mes 1-2), focalizacion (mes 2-4), saturacion (mes 4-6)

6. DIARIO DE REFLEXIVIDAD:
   - Frecuencia: entrada semanal minimo
   - Contenido: posicionalidad, sesgos reconocidos, decisiones metodologicas, emociones
   - Uso en el analisis: triangulacion con datos observacionales

=== REGLAS ===
- PROHIBIDO observacion sin guia estructurada previa
- Las notas de campo deben expandirse dentro de las 24 horas de la observacion
- El rol del investigador debe justificarse, no asumirse por defecto
- La duracion del trabajo de campo debe ser >= 3 meses para calificar como etnografia
- Referenciar a Geertz (1973), Spradley (1980) y Emerson et al. (2011)
```

## 4. Schema JSON de Respuesta
```json
{
  "entrada_al_campo": {
    "gatekeepers": "Autoridad institucional del contexto de estudio",
    "permisos": ["Carta de presentacion institucional", "Consentimiento de directivos", "Autorizacion comite etica"],
    "fase_rapport": {"duracion_semanas": 3, "actividades": ["Visitas informales", "Presentacion del estudio", "Participacion en actividades cotidianas"]},
    "compromisos_comunidad": ["Devolucion de resultados", "Anonimizacion total", "Derecho a revision de textos"]
  },
  "rol_investigador": {
    "posicion": "Observador como participante",
    "justificacion": "Permite inmersion suficiente sin alterar la dinamica natural del grupo...",
    "gestion_subjetividad": ["Diario reflexivo semanal", "Supervision con director cada 2 semanas"],
    "posicionalidad": "Descripcion del perfil del investigador y posibles sesgos"
  },
  "guia_observacion": {
    "dimensiones": [
      {"dimension": "Espacio", "indicadores": ["Distribucion fisica", "Recursos visibles", "Condiciones ambientales"]},
      {"dimension": "Actores", "indicadores": ["Roles identificados", "Interacciones", "Jerarquias"]},
      {"dimension": "Actividades", "indicadores": ["Rutinas diarias", "Secuencias de accion", "Rituales"]},
      {"dimension": "Objetos", "indicadores": ["Artefactos en uso", "Documentos", "Tecnologia"]},
      {"dimension": "Actos", "indicadores": ["Acciones puntuales", "Significados asignados"]},
      {"dimension": "Eventos", "indicadores": ["Reuniones", "Celebraciones", "Incidentes criticos"]},
      {"dimension": "Tiempo", "indicadores": ["Horarios", "Duraciones", "Frecuencias"]},
      {"dimension": "Metas", "indicadores": ["Objetivos declarados", "Objetivos observados"]},
      {"dimension": "Sentimientos", "indicadores": ["Emociones expresadas", "Clima grupal"]}
    ]
  },
  "notas_campo": {
    "tipos": ["Descriptivas", "Reflexivas", "Metodologicas"],
    "plantilla": "Fecha | Hora | Lugar | Duracion | Presentes | Descripcion | Reflexion",
    "expansion": "Dentro de las 24 horas posteriores a la observacion",
    "jottings": "Notas rapidas in situ en cuaderno de campo"
  },
  "trabajo_campo": {
    "duracion_meses": 5,
    "frecuencia_semanal": "3-4 dias",
    "horas_visita": "3-5 horas",
    "fases": [
      {"fase": "Exploracion", "meses": "1-2", "foco": "Familiarizacion, mapeo del campo"},
      {"fase": "Focalizacion", "meses": "2-4", "foco": "Observacion sistematica de dimensiones clave"},
      {"fase": "Saturacion", "meses": "4-5", "foco": "Verificacion de patrones, cierre de brechas"}
    ]
  },
  "reflexividad": {
    "frecuencia": "Semanal",
    "contenido": ["Posicionalidad", "Sesgos", "Decisiones metodologicas", "Emociones"],
    "uso_analitico": "Triangulacion con datos observacionales y entrevistas"
  }
}
```

## 5. Reglas de Validacion

- `guia_observacion.dimensiones` debe incluir minimo 7 de las 9 dimensiones de Spradley
- `trabajo_campo.duracion_meses` debe ser >= 3 para calificar como etnografia
- `notas_campo.tipos` debe incluir los 3 tipos (descriptivas, reflexivas, metodologicas)
- `entrada_al_campo.permisos` debe incluir al menos 2 tipos de permisos
- `rol_investigador.posicion` debe ser un valor valido del continuo de Gold (1958)
- `reflexividad.frecuencia` debe ser minimo semanal
- `trabajo_campo.fases` debe tener minimo 3 fases cronologicas
