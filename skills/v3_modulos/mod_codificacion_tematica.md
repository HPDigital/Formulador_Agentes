---
name: mod-codificacion-tematica
description: >
  Define estrategia de codificacion y analisis tematico para datos cualitativos en Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14]
requiere_modulos: [mod-saturacion-teorica]
opcional_con: [mod-descripcion-densa, mod-bracketing-fenomenologico, mod-teoria-fundamentada]

requires:
  - Keys.PROBLEMA
  - Keys.OES_FINALES
  - Keys.INV_INSTRUMENTOS

provides:
  - Keys.INV_CODIFICACION

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Codificacion y Analisis Tematico

## 1. Proposito

Este modulo genera la seccion de estrategia de codificacion y analisis tematico del Capitulo III para estudios cualitativos. Cubre la seleccion del enfoque de codificacion (abierta/axial/selectiva o tematica de seis fases segun Braun y Clarke, 2006), la estructura del libro de codigos, el protocolo de confiabilidad inter-codificador y la seleccion de software CAQDAS. Es la columna vertebral del analisis cualitativo, ya que transforma los datos brutos (transcripciones, notas de campo) en categorias analiticas y patrones interpretativos.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.PROBLEMA` (`datos.f0.problema`) | `str` | Problema central |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Objetivos especificos |
| `Keys.INV_INSTRUMENTOS` (`datos.inv.instrumentos`) | `dict` | Instrumentos de recoleccion definidos |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_CODIFICACION` (`datos.inv.codificacion`) | `dict` | Estrategia de codificacion completa: enfoque, libro de codigos, confiabilidad, software |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion cualitativa con PhD y 15+ años de experiencia en analisis tematico, codificacion y uso de software CAQDAS. Dominas el analisis tematico de Braun y Clarke (2006, 2019), la codificacion de Saldaña (2021), el analisis de contenido cualitativo de Schreier (2012) y el uso de Atlas.ti, NVivo y MAXQDA. Generas secciones de Cap III con procedimientos reproducibles y verificables.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Problema: {problema}
Objetivos especificos:
{oes_finales_enumerados}
Instrumentos: {instrumentos_resumen}
Tipo de datos: {tipos_datos}

=== TAREA ===
Genera la seccion de CODIFICACION Y ANALISIS TEMATICO para el Cap III.

=== INSTRUCCIONES ===
1. ENFOQUE DE CODIFICACION:
   Seleccionar UNO y justificar:
   a) Analisis tematico reflexivo (Braun y Clarke, 2006/2019) — 6 fases:
      1. Familiarizacion con los datos
      2. Generacion de codigos iniciales
      3. Busqueda de temas
      4. Revision de temas
      5. Definicion y denominacion de temas
      6. Produccion del informe
   b) Codificacion por ciclos (Saldaña, 2021):
      - Primer ciclo: codificacion descriptiva, in vivo, de proceso, de emociones
      - Segundo ciclo: codificacion axial, patron, teorica, focalizada
   c) Analisis de contenido cualitativo (Schreier, 2012):
      - Categorias deductivas (del marco teorico) + inductivas (emergentes)

2. LIBRO DE CODIGOS (CODEBOOK):
   - Estructura: codigo | definicion | criterio de inclusion | criterio de exclusion | ejemplo
   - Codigos a priori (deductivos): derivados de los objetivos y marco teorico
   - Codigos emergentes (inductivos): espacio para codigos que surjan de los datos
   - Jerarquia: codigos → subcategorias → categorias → temas
   - Ejemplo concreto de al menos 5 codigos iniciales derivados de los objetivos

3. PROTOCOLO DE CONFIABILIDAD INTER-CODIFICADOR:
   - Seleccion de segundo codificador (perfil: experiencia en investigacion cualitativa)
   - Muestra para doble codificacion: minimo 20% del corpus
   - Metrica de acuerdo: Kappa de Cohen >= 0.60 (aceptable), >= 0.80 (bueno)
   - Procedimiento de resolucion de discrepancias: discusion consensuada
   - Rondas de calibracion: 2-3 rondas con muestra piloto antes de codificacion completa

4. SOFTWARE CAQDAS:
   - Seleccion justificada: Atlas.ti 23 / NVivo 14 / MAXQDA 2024
   - Funcionalidades utilizadas: codificacion, memos, redes tematicas, consultas de co-ocurrencia
   - Exportacion de reportes de codificacion para auditoria

5. PROCEDIMIENTO PASO A PASO:
   - Transcripcion literal de entrevistas (verbatim)
   - Lectura repetida y anotacion de impresiones iniciales
   - Codificacion linea por linea del primer ciclo
   - Agrupacion de codigos en subcategorias y categorias
   - Construccion de temas y verificacion contra datos originales
   - Redaccion de memos analiticos a lo largo del proceso

=== REGLAS ===
- PROHIBIDO codificacion sin libro de codigos estructurado
- Los codigos a priori DEBEN derivarse de los objetivos especificos, no ser genericos
- La confiabilidad inter-codificador es OBLIGATORIA (no opcional)
- El procedimiento debe ser suficientemente detallado para ser replicable
- Citar a Braun y Clarke (2006) o Saldaña (2021) segun el enfoque elegido
```

## 4. Schema JSON de Respuesta
```json
{
  "enfoque_codificacion": {
    "nombre": "Analisis tematico reflexivo",
    "referencia": "Braun y Clarke (2006, 2019)",
    "justificacion": "Permite identificar patrones de significado a traves de los datos...",
    "fases": [
      {"numero": 1, "nombre": "Familiarizacion", "descripcion": "Lectura repetida y anotacion..."},
      {"numero": 2, "nombre": "Codificacion inicial", "descripcion": "Codigos sistematicos linea por linea..."},
      {"numero": 3, "nombre": "Busqueda de temas", "descripcion": "Agrupacion de codigos en temas candidatos..."},
      {"numero": 4, "nombre": "Revision de temas", "descripcion": "Verificacion contra datos y refinamiento..."},
      {"numero": 5, "nombre": "Definicion de temas", "descripcion": "Nombre y alcance de cada tema..."},
      {"numero": 6, "nombre": "Produccion del informe", "descripcion": "Redaccion analitica con extractos..."}
    ]
  },
  "libro_codigos": {
    "estructura": ["codigo", "definicion", "criterio_inclusion", "criterio_exclusion", "ejemplo"],
    "codigos_a_priori": [
      {"codigo": "COD01", "definicion": "...", "criterio_inclusion": "...", "criterio_exclusion": "...", "ejemplo": "..."}
    ],
    "codigos_emergentes": "Se reserva espacio para codigos inductivos que surjan durante el analisis",
    "jerarquia": "Codigos → Subcategorias → Categorias → Temas"
  },
  "confiabilidad_intercodificador": {
    "segundo_codificador": "Investigador con experiencia en analisis cualitativo",
    "muestra_doble_codificacion": "20% del corpus (minimo 3 transcripciones)",
    "metrica": "Kappa de Cohen",
    "umbral_aceptable": 0.60,
    "umbral_bueno": 0.80,
    "rondas_calibracion": 3,
    "resolucion_discrepancias": "Discusion consensuada con registro en memo"
  },
  "software": {
    "nombre": "Atlas.ti 23",
    "justificacion": "Interfaz intuitiva, soporte para multiples tipos de datos...",
    "funcionalidades": ["Codificacion", "Memos analiticos", "Redes tematicas", "Co-ocurrencia", "Exportacion de reportes"]
  },
  "procedimiento_detallado": [
    "1. Transcripcion verbatim de todas las entrevistas",
    "2. Importacion al CAQDAS y organizacion por informante",
    "3. Lectura inmersiva con notas marginales",
    "4. Codificacion abierta linea por linea",
    "5. Calibracion inter-codificador (rondas 1-3)",
    "6. Codificacion completa del corpus",
    "7. Agrupacion en subcategorias y categorias",
    "8. Construccion de temas y mapas tematicos",
    "9. Verificacion de temas contra datos originales",
    "10. Redaccion de hallazgos con extractos textuales"
  ]
}
```

## 5. Reglas de Validacion

- `enfoque_codificacion.fases` debe tener minimo 4 fases descritas
- `libro_codigos.codigos_a_priori` debe tener minimo 5 codigos iniciales
- `confiabilidad_intercodificador.umbral_aceptable` debe ser >= 0.60
- `confiabilidad_intercodificador.muestra_doble_codificacion` debe cubrir al menos 20% del corpus
- `software.nombre` debe ser un CAQDAS reconocido (Atlas.ti, NVivo, MAXQDA, Dedoose)
- `procedimiento_detallado` debe tener minimo 8 pasos
- El enfoque de codificacion debe ser coherente con el diseño cualitativo del estudio
- Los codigos a priori deben derivarse de los objetivos especificos, no ser genericos
