---
name: mod-saturacion-teorica
description: >
  Define criterios de saturacion teorica y muestreo progresivo para diseños cualitativos en Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14]
requiere_modulos: []
opcional_con: [mod-codificacion-tematica]

requires:
  - Keys.PROBLEMA
  - Keys.QUIEN_QUE
  - Keys.OES_FINALES

provides:
  - Keys.INV_SATURACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Saturacion Teorica

## 1. Proposito

Este modulo genera la seccion de estrategia de muestreo cualitativo y criterios de saturacion teorica del Capitulo III. A diferencia del muestreo cuantitativo basado en formulas de potencia, el cualitativo sigue una logica de muestreo teorico progresivo donde el tamaño de muestra se determina por saturacion — el punto donde nuevos datos dejan de aportar categorias o patrones emergentes. Cubre los criterios operacionales de saturacion (Glaser y Strauss, 1967; Guest, Bunce y Johnson, 2006), el muestreo intencional progresivo y los indicadores verificables de saturacion alcanzada.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central de investigacion |
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Poblacion objetivo y fenomeno |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_SATURACION` (`datos.inv.saturacion`) | `dict` | Estrategia de saturacion: criterios, muestreo progresivo, indicadores, rango participantes |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion cualitativa con PhD y 15+ años de experiencia. Dominas el muestreo teorico (Glaser y Strauss), el muestreo intencional por criterios (Patton, 2015), y los protocolos de saturacion de datos. Has publicado en revistas indexadas sobre criterios operacionales de saturacion y rigor en investigacion cualitativa.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Poblacion objetivo: {quien_que}
Objetivos especificos:
{oes_finales_enumerados}

=== TAREA ===
Genera la seccion de SATURACION TEORICA Y MUESTREO CUALITATIVO para el Cap III.

=== INSTRUCCIONES ===
1. TIPO DE MUESTREO CUALITATIVO:
   - Seleccionar y justificar el tipo:
     * Muestreo teorico (grounded theory): participantes seleccionados segun categorias emergentes
     * Muestreo intencional por criterios (Patton): seleccion por atributos relevantes
     * Muestreo de casos extremos: informantes con experiencias intensas del fenomeno
     * Muestreo de variacion maxima: buscar diversidad de perspectivas
     * Muestreo bola de nieve: para poblaciones de dificil acceso
   - Describir la logica del muestreo progresivo (no predeterminado)

2. PERFIL DE INFORMANTES:
   - Criterios de seleccion (experiencia con el fenomeno, disponibilidad, capacidad de articulacion)
   - Matriz de variacion: dimensiones de diversidad a cubrir (genero, edad, rol, experiencia)
   - Criterios de inclusion y exclusion cualitativos

3. RANGO DE PARTICIPANTES:
   - Rango estimado (ej: 12-20 participantes) basado en la literatura del diseño
   - Referencias empiricas: Guest et al. (2006) — saturacion entre 6-12 entrevistas para temas comunes
   - Creswell (2013): fenomenologia 5-25, teoria fundamentada 20-30, estudio de caso 4-5
   - Morse (1994): saturacion mas rapida con entrevistas extensas y participantes articulados

4. CRITERIOS OPERACIONALES DE SATURACION:
   - Saturacion de codigos: 3 entrevistas consecutivas sin nuevos codigos
   - Saturacion de temas: no emergen nuevas categorias tematicas
   - Saturacion de significados: las interpretaciones se vuelven redundantes
   - Registro sistematico: bitacora de saturacion con conteo de codigos nuevos por entrevista
   - Criterio de parada: decision de campo documentada con evidencia

5. INDICADORES VERIFICABLES:
   - Grafico de acumulacion de codigos (curva de saturacion)
   - Tabla de codigos nuevos por entrevista/participante
   - Memo de decision de saturacion firmado por investigador y director

=== REGLAS ===
- PROHIBIDO establecer un n fijo sin justificacion por saturacion
- El rango estimado es ORIENTATIVO, no un tamaño predeterminado
- La saturacion se verifica EN CAMPO, no se asume a priori
- Los criterios de saturacion deben ser operacionales y verificables por un auditor externo
- Referenciar explicitamente a Guest et al. (2006), Glaser y Strauss (1967) y/o Saunders et al. (2018)
```

## 4. Schema JSON de Respuesta
```json
{
  "tipo_muestreo": {
    "nombre": "Muestreo intencional por criterios",
    "justificacion": "Permite seleccionar informantes con experiencia directa del fenomeno...",
    "referencia": "Patton (2015)"
  },
  "perfil_informantes": {
    "criterios_seleccion": ["Experiencia minima de 2 años con el fenomeno", "Mayor de edad", "Disposicion a participar"],
    "matriz_variacion": [
      {"dimension": "Genero", "categorias": ["Masculino", "Femenino"]},
      {"dimension": "Experiencia", "categorias": ["2-5 años", "6-10 años", ">10 años"]}
    ],
    "criterios_exclusion": ["Menos de 1 año de experiencia", "Incapacidad de comunicacion verbal"]
  },
  "rango_participantes": {
    "minimo": 12,
    "maximo": 20,
    "justificacion_rango": "Guest et al. (2006) reportan saturacion entre 6-12 entrevistas; se amplía a 20 para cubrir variacion maxima del fenomeno.",
    "referencias": ["Guest, Bunce y Johnson (2006)", "Creswell y Poth (2018)"]
  },
  "criterios_saturacion": {
    "saturacion_codigos": "3 entrevistas consecutivas sin codigos nuevos",
    "saturacion_temas": "No emergen categorias tematicas adicionales en 2 participantes consecutivos",
    "saturacion_significados": "Las narrativas se vuelven repetitivas en estructura y contenido",
    "criterio_parada": "Convergencia de los 3 indicadores anteriores, documentada en bitacora"
  },
  "indicadores_verificables": {
    "curva_saturacion": "Grafico de codigos acumulados por entrevista",
    "tabla_codigos_nuevos": "Registro tabular: participante | codigos nuevos | codigos totales acumulados",
    "memo_decision": "Documento firmado por investigador y director con evidencia de saturacion"
  },
  "protocolo_muestreo_progresivo": [
    "Fase 1: 4-6 informantes iniciales por criterios predefinidos",
    "Fase 2: 3-5 informantes adicionales segun categorias emergentes",
    "Fase 3: 2-4 informantes para verificar saturacion y cubrir brechas",
    "Fase 4: 1-3 informantes de validacion (member checking)"
  ]
}
```

## 5. Reglas de Validacion

- `rango_participantes.minimo` debe ser >= 5 (estandar minimo cualitativo)
- `rango_participantes.maximo` debe ser >= `minimo` + 5
- `criterios_saturacion` debe incluir al menos 2 tipos de saturacion distintos
- `perfil_informantes.criterios_seleccion` debe tener minimo 3 criterios
- `perfil_informantes.matriz_variacion` debe tener minimo 2 dimensiones de diversidad
- `indicadores_verificables` debe incluir al menos la curva de saturacion y la tabla de codigos
- `protocolo_muestreo_progresivo` debe tener minimo 3 fases
- `referencias` debe incluir al menos 2 fuentes metodologicas reconocidas
