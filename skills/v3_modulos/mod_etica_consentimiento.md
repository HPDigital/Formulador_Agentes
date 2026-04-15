---
name: mod-etica-consentimiento
description: >
  Define protocolo etico completo con consentimiento informado, proteccion de datos y evaluacion de vulnerabilidad para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q01, Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11]
requiere_modulos: [mod-instrumentos-recoleccion]
opcional_con: []

requires:
  - Keys.QUIEN_QUE
  - Keys.INV_INSTRUMENTOS
  - Keys.INV_MUESTRA

provides:
  - Keys.INV_ETICA

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Etica y Consentimiento Informado

## 1. Proposito

Este modulo genera la seccion de consideraciones eticas del Capitulo III. Cubre el protocolo de consentimiento informado, la tramitacion ante comite de etica institucional, la proteccion de datos personales (con referencia a GDPR si el contexto es europeo), la estrategia de anonimizacion, la evaluacion de vulnerabilidad de los participantes y el protocolo de retiro voluntario. Es un modulo universal aplicable a todos los diseños de investigacion, ya que la dimension etica es transversal e irrenunciable independientemente del enfoque metodologico.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo |
| `Keys.INV_INSTRUMENTOS` (`datos.inv.instrumentos`) | `dict` | Instrumentos definidos |
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_ETICA` (`datos.inv.etica`) | `dict` | Protocolo etico completo: consentimiento, comite, proteccion datos, vulnerabilidad, retiro |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en etica de la investigacion con seres humanos. Dominas la Declaracion de Helsinki (2013), el Informe Belmont (1979), las directrices CIOMS (2016), el Reglamento General de Proteccion de Datos (GDPR 2016/679), y los procedimientos de comites de etica institucionales (IRB/CEI). Has presidido comites de etica y supervisado protocolos eticos para investigaciones con poblaciones vulnerables.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Poblacion: {quien_que}
Instrumentos: {instrumentos_resumen}
Muestra: {muestra_resumen}
Contexto: {donde}
Enfoque: {enfoque}

=== TAREA ===
Genera la seccion de CONSIDERACIONES ETICAS para el Cap III.

=== INSTRUCCIONES ===
1. PRINCIPIOS ETICOS FUNDAMENTALES:
   - Autonomia: respeto a la decision libre e informada del participante
   - Beneficencia: maximizar beneficios potenciales del estudio
   - No maleficencia: minimizar riesgos y daños potenciales
   - Justicia: distribucion equitativa de cargas y beneficios de la investigacion
   - Referenciar: Declaracion de Helsinki (2013), Informe Belmont (1979)

2. CONSENTIMIENTO INFORMADO:
   - Formato del documento (incluir los 8 elementos esenciales):
     a) Titulo y proposito del estudio
     b) Procedimientos en que participara
     c) Duracion estimada de participacion
     d) Riesgos e incomodidades potenciales
     e) Beneficios potenciales (para el participante y para la sociedad)
     f) Confidencialidad y manejo de datos
     g) Voluntariedad y derecho de retiro sin penalizacion
     h) Datos de contacto del investigador y comite de etica
   - Proceso de obtencion: oral + escrito, tiempo para preguntas, copia para participante
   - Si hay menores: asentimiento del menor + consentimiento del tutor legal
   - Idioma: adaptado al nivel de comprension de los participantes

3. COMITE DE ETICA INSTITUCIONAL:
   - Institucion ante la cual se tramita (CEI de la universidad o IRB equivalente)
   - Documentos a presentar: protocolo, consentimiento, instrumentos, curriculum investigador
   - Tipo de revision esperada: expedita (riesgo minimo) o completa (riesgo mayor)
   - Timeline: tramitacion antes del inicio de recoleccion de datos
   - Numero de aprobacion (se completara post-revision)

4. EVALUACION DE RIESGOS:
   - Clasificacion del estudio: riesgo minimo / riesgo mayor que minimo / riesgo alto
   - Riesgos identificados por tipo:
     * Fisicos: ninguno esperado (encuestas/entrevistas)
     * Psicologicos: malestar emocional al abordar temas sensibles
     * Sociales: estigmatizacion si se revela participacion
     * Economicos: tiempo invertido sin compensacion
   - Plan de mitigacion por cada riesgo identificado
   - Protocolo de derivacion si hay malestar emocional

5. PROTECCION DE DATOS PERSONALES:
   - Base legal: Ley nacional de proteccion de datos + GDPR si contexto EU
   - Datos recolectados: lista taxativa de datos personales
   - Anonimizacion: codigos alfanumericos, separacion de identificadores
   - Almacenamiento: archivos cifrados (AES-256), acceso solo investigador principal
   - Retencion: periodo de conservacion (5 años post-publicacion, luego destruccion)
   - Transferencia: no se transfieren datos a terceros

6. EVALUACION DE VULNERABILIDAD:
   - ¿La poblacion incluye grupos vulnerables? (menores, ancianos, privados de libertad, enfermos, embarazadas, grupos etnicos marginados, discapacidad cognitiva)
   - Si SI: medidas de proteccion reforzada (tutores, facilitadores, adaptaciones)
   - Si NO: justificacion de por que no se considera poblacion vulnerable
   - Relacion de poder investigador-participante: ¿existe subordinacion? Mitigacion

7. PROTOCOLO DE RETIRO:
   - Derecho de retiro en cualquier momento sin penalizacion
   - Procedimiento: comunicacion verbal al investigador
   - Destino de datos ya recolectados: eliminacion a solicitud del participante
   - Sin consecuencias academicas, laborales o de otro tipo

=== REGLAS ===
- PROHIBIDO recolectar datos antes de la aprobacion del comite de etica
- El consentimiento informado debe incluir los 8 elementos esenciales
- La evaluacion de riesgos es OBLIGATORIA incluso si el riesgo es minimo
- Los datos personales deben estar separados de los datos de investigacion
- Referenciar normativa etica internacional (Helsinki, Belmont, CIOMS)
- Si hay poblacion vulnerable, las medidas de proteccion reforzada son obligatorias
```

## 4. Schema JSON de Respuesta
```json
{
  "principios_eticos": {
    "autonomia": "Respeto a la decision libre e informada...",
    "beneficencia": "El estudio busca generar conocimiento que beneficie...",
    "no_maleficencia": "Se identifican y minimizan riesgos potenciales...",
    "justicia": "La seleccion de participantes es equitativa...",
    "referencias": ["Declaracion de Helsinki (2013)", "Informe Belmont (1979)", "CIOMS (2016)"]
  },
  "consentimiento_informado": {
    "elementos": [
      "Titulo y proposito del estudio",
      "Procedimientos: encuesta de 20 min + entrevista opcional de 45 min",
      "Riesgos: malestar emocional minimo al abordar el tema",
      "Beneficios: contribucion al conocimiento sobre el fenomeno",
      "Confidencialidad: datos anonimizados con codigo alfanumerico",
      "Voluntariedad: participacion libre, retiro sin penalizacion",
      "Duracion: sesion unica de 20-65 minutos",
      "Contacto: investigador principal y comite de etica"
    ],
    "proceso_obtencion": "Lectura conjunta, tiempo para preguntas, firma en duplicado",
    "menores": "No aplica (poblacion adulta) / Asentimiento + consentimiento tutor",
    "idioma": "Español, adaptado al nivel de comprension de la poblacion"
  },
  "comite_etica": {
    "institucion": "Comite de Etica de Investigacion de [Universidad]",
    "documentos": ["Protocolo de investigacion", "Formato de consentimiento", "Instrumentos", "CV investigador"],
    "tipo_revision": "Expedita (riesgo minimo)",
    "timeline": "Tramitacion 4-6 semanas antes del inicio de recoleccion",
    "numero_aprobacion": "[PENDIENTE — se completara tras revision]"
  },
  "evaluacion_riesgos": {
    "clasificacion": "Riesgo minimo",
    "riesgos": [
      {"tipo": "Psicologico", "descripcion": "Malestar al abordar tema sensible", "probabilidad": "baja", "mitigacion": "Protocolo de derivacion a servicio de apoyo psicologico"},
      {"tipo": "Social", "descripcion": "Estigma por participacion", "probabilidad": "muy baja", "mitigacion": "Anonimizacion completa, sin publicacion de datos identificables"},
      {"tipo": "Economico", "descripcion": "Tiempo invertido sin compensacion", "probabilidad": "media", "mitigacion": "Sesion breve (20 min), horarios flexibles"}
    ],
    "protocolo_derivacion": "Si el participante manifiesta malestar, suspender y ofrecer contacto con [servicio de apoyo]"
  },
  "proteccion_datos": {
    "base_legal": "Ley [nacional] de Proteccion de Datos",
    "gdpr_aplica": false,
    "datos_recolectados": ["Respuestas a encuesta", "Transcripciones de entrevistas", "Datos sociodemograficos"],
    "anonimizacion": "Codigo alfanumerico (P001, P002...), separacion de identificadores",
    "almacenamiento": "Archivos cifrados AES-256 en disco del investigador principal",
    "retencion_años": 5,
    "destruccion": "Eliminacion segura post-periodo de retencion"
  },
  "vulnerabilidad": {
    "poblacion_vulnerable": false,
    "justificacion": "Participantes adultos, autonomos, sin relacion de subordinacion",
    "relacion_poder": "Sin subordinacion — participantes son externos a la institucion del investigador"
  },
  "protocolo_retiro": {
    "derecho": "Retiro en cualquier momento sin penalizacion",
    "procedimiento": "Comunicacion verbal al investigador",
    "datos_previos": "Eliminados a solicitud del participante",
    "consecuencias": "Ninguna consecuencia academica, laboral o personal"
  }
}
```

## 5. Reglas de Validacion

- `consentimiento_informado.elementos` debe contener los 8 elementos esenciales
- `comite_etica.institucion` no puede estar vacio
- `evaluacion_riesgos.riesgos` debe identificar al menos 2 riesgos (incluso si son de baja probabilidad)
- `proteccion_datos.anonimizacion` debe describir el metodo concreto
- `proteccion_datos.retencion_años` debe ser >= 3
- Si `vulnerabilidad.poblacion_vulnerable` es true, debe haber medidas de proteccion reforzada
- `protocolo_retiro.derecho` debe afirmar explicitamente el retiro sin penalizacion
- `principios_eticos.referencias` debe incluir al menos 2 normativas internacionales
