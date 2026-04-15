"""Enriquecer plantillas DOCX con placeholders semanticos para RAG.

Transforma META tags genericos en guias ejecutables para el agente de Redaccion.
Ejecutar: py enrich_plantillas.py
"""
import os
import re
import shutil
from datetime import datetime
from docx import Document
from docx.shared import Pt, RGBColor

PLANTILLAS_DIR = 'PLANTILLAS_ONG'
BACKUP_DIR = os.path.join(PLANTILLAS_DIR, 'backup')

FILES = [
    'indice_ideal_UE_External_Action.docx',
    'Indice_Por_DEFECTO.docx',
    'indice_ideal_FAO_Full_Project_Proposal.docx',
    'indice_ideal_Erasmus_KA220.docx',
    'indice_ideal_Horizon_Europe_RIA_IA.docx',
    'indice_ideal_IFAD_Grants.docx',
    'indice_ideal_NED.docx',
    'indice_ideal_UNDP_GEF_SGP.docx',
]

# ══════════════════════════════════════════════════════════════
# MAPEO DE SECCIONES A PLACEHOLDERS SEMANTICOS
# ══════════════════════════════════════════════════════════════
# Cada regla: (patron_regex_en_titulo, placeholder_generado)
# El patron se busca case-insensitive en el titulo de seccion

SECTION_RULES = [
    # ── PORTADA / FICHA TECNICA ──
    (r'portada|ficha\s*t.cnica|cover\s*page|title\s*page',
     lambda t, m: f"""[META: max=100, min=50, formato=tabla]
[TIPO: dato_directo]
[BUSCAR_EN_MEMORIA:
  - "Nombre oficial completo del proyecto" → celda Titulo
  - "Nombre legal completo de la organizacion solicitante" → celda Organizacion
  - "Pais donde se ejecuta el proyecto" → celda Pais
  - "Region o departamento de ejecucion" → celda Region
  - "Duracion del proyecto en meses" → celda Duracion
  - "Presupuesto maximo del proyecto en euros" → celda Presupuesto
  - "Referencia exacta de la convocatoria" → celda Convocatoria
  - "Sector tematico principal del proyecto" → celda Sector
]
[INSTRUCCION_REDACCION: Generar tabla de portada con los datos encontrados. No requiere LLM — solo copiar datos a celdas.]"""),

    # ── RESUMEN EJECUTIVO ──
    (r'resumen\s*ejecutivo|executive\s*summary|abstract|sinopsis',
     lambda t, m: f"""[META: max=400, min=300, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Problema central del proyecto formulado como estado negativo observable" → contexto del problema
  - "Objetivo general del proyecto" → copiar textualmente
  - "Objetivos especificos del proyecto" → listar
  - "Zona geografica exacta de intervencion" → ubicacion
  - "Beneficiarios directos del proyecto con cifras desagregadas" → poblacion
  - "Presupuesto maximo del proyecto en euros" → monto
  - "Duracion del proyecto en meses" → plazo
  - "Resultados esperados por objetivo con indicadores" → logros esperados
  - "Estrategia de intervencion seleccionada" → enfoque
]
[INSTRUCCION_REDACCION: Sintetizar en 4 parrafos: (1) contexto y problema 80w, (2) objetivo y estrategia 80w, (3) resultados esperados y beneficiarios 80w, (4) sostenibilidad y presupuesto 80w. Incluir 5 palabras clave al final. Copiar textualmente OG y OEs — NO parafrasear.]
[PUNTOS_OBLIGATORIOS:
  1. Contexto geografico y problema central
  2. Objetivo general textual
  3. Principales resultados esperados con cifras
  4. Beneficiarios directos e indirectos desagregados
  5. Presupuesto total y duracion
]"""),

    # ── GLOSARIO ──
    (r'glosario|glossary|siglas|abreviaturas|acronym',
     lambda t, m: f"""[META: max=500, min=200, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Sector tematico principal del proyecto" → terminos del sector
  - "Nombre legal completo de la organizacion" → sigla ONG
  - "Nombre del financiador principal" → sigla financiador
]
[COLUMNAS: Sigla/Termino | Significado]
[INSTRUCCION_REDACCION: Generar tabla con minimo 20 terminos tecnicos del sector, siglas de organizaciones y acronimos del marco logico. Orden alfabetico.]"""),

    # ── INDICE / TABLA DE CONTENIDO ──
    (r'[ií]ndice\s*(general|de\s*materia|estructural)|tabla\s*de\s*contenido|table\s*of\s*contents|lista\s*de\s*(tablas|figuras|anexos)',
     lambda t, m: f"""[META: max=200, min=50, formato=tabla]
[TIPO: dato_directo]
[BUSCAR_EN_MEMORIA: ninguna — generado automaticamente por Word]
[INSTRUCCION_REDACCION: Insertar campo TOC de Word. No requiere datos de memoria.]"""),

    # ── PROBLEMA CENTRAL Y CADENA CAUSAL ──
    (r'problema\s*central|cadena\s*causal|planteamiento\s*del\s*problema',
     lambda t, m: f"""[META: max=600, min=400, formato=mixto]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Problema central del proyecto formulado como estado negativo observable" → copiar TEXTUALMENTE como primer parrafo
  - "Version ampliada del problema central con datos cuantitativos" → copiar TEXTUALMENTE como segundo parrafo
  - "Causas directas del problema central" → articular las 5 causas en parrafos
  - "Causas estructurales vinculadas a las causas directas" → articular las 5 causas
  - "Consecuencias directas del problema central" → articular las 5 consecuencias
  - "Consecuencias sistemicas de largo plazo" → articular las 5 consecuencias
]
[INSTRUCCION_REDACCION: Redactar iniciando con el problema central (copiar textualmente entre comillas), luego desarrollar el analisis causal: (1) Problema central y magnitud, (2) Causas directas y relacion, (3) Causas estructurales como raices profundas, (4) Consecuencias directas e impactos sistemicos. NO parafrasear datos canonicos.]
[PUNTOS_OBLIGATORIOS:
  1. Problema central copiado textualmente
  2. Datos cuantitativos del problema ampliado
  3. Las 5 causas directas articuladas
  4. Las 5 causas estructurales vinculadas
  5. Las 5 consecuencias directas y sistemicas
]"""),

    # ── CAUSAS Y EFECTOS ──
    (r'causas\s*(directas|estructurales)|efectos|consecuencias',
     lambda t, m: f"""[META: max=500, min=300, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Causas directas del problema central" → las 5 causas directas
  - "Causas estructurales vinculadas a las causas directas" → las 5 causas estructurales
  - "Consecuencias directas del problema central" → las 5 consecuencias directas
  - "Consecuencias sistemicas de largo plazo" → las 5 consecuencias sistemicas
]
[INSTRUCCION_REDACCION: Desarrollar cada causa/efecto en un parrafo articulado mostrando la relacion causal. Vincular causas estructurales con las directas. NO usar formato de lista — redactar en prosa academica.]
[PUNTOS_OBLIGATORIOS:
  1. Todas las causas directas articuladas
  2. Causas estructurales vinculadas a las directas
  3. Consecuencias y su relacion con el problema
]"""),

    # ── MAGNITUD / EVIDENCIA CUANTITATIVA ──
    (r'magnitud|evidencia\s*cuantitativa|impacto\s*del\s*problema|datos\s*cuantitativos',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Version ampliada del problema central con datos cuantitativos" → cifras y fuentes
  - "Beneficiarios directos del proyecto con cifras desagregadas" → poblacion afectada
  - "Zona geografica exacta de intervencion" → contexto territorial
]
[INSTRUCCION_REDACCION: Presentar datos cuantitativos del problema con fuentes verificables. Incluir tasas, porcentajes, comparaciones y tendencias. Citar fuentes entre parentesis.]
[PUNTOS_OBLIGATORIOS:
  1. Cifras del problema con fuentes
  2. Datos desagregados por genero/edad si disponibles
  3. Tendencias y comparaciones
]"""),

    # ── DELIMITACION / COBERTURA GEOGRAFICA ──
    (r'delimitaci[oó]n|cobertura\s*geogr[aá]fica|territorios?\s*y?\s*participantes|localizaci[oó]n|zona\s*de\s*intervenci[oó]n|focalizaci[oó]n',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Pais donde se ejecuta el proyecto" → pais
  - "Region o departamento de ejecucion" → region
  - "Zona geografica exacta de intervencion" → zona especifica
  - "Beneficiarios directos del proyecto con cifras desagregadas" → beneficiarios directos
  - "Beneficiarios indirectos del proyecto" → beneficiarios indirectos
  - "Porcentaje de mujeres entre los beneficiarios" → desagregacion genero
  - "Criterios de seleccion de beneficiarios" → criterios
]
[INSTRUCCION_REDACCION: Describir la zona de intervencion con datos demograficos, justificar la seleccion territorial y presentar cifras de beneficiarios desagregadas.]
[PUNTOS_OBLIGATORIOS:
  1. Ubicacion geografica precisa
  2. Poblacion total del area
  3. Beneficiarios directos e indirectos con cifras
  4. Desagregacion por genero y edad
]"""),

    # ── POBLACION AFECTADA / BENEFICIARIOS ──
    (r'poblaci[oó]n\s*(afectada|meta|beneficiaria|destinataria)|beneficiarios?\s*(directos|finales)|grupos\s*destinatarios',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Beneficiarios directos del proyecto con cifras desagregadas" → numero y perfil
  - "Beneficiarios indirectos del proyecto" → numero y perfil
  - "Porcentaje de mujeres entre los beneficiarios" → desagregacion genero
  - "Zona geografica exacta de intervencion" → territorio
  - "Diagnostico situacional del area de intervencion" → contexto socioeconomico
]
[INSTRUCCION_REDACCION: Presentar la poblacion beneficiaria con datos desagregados por genero, edad, condicion de vulnerabilidad. Justificar por que esta poblacion fue seleccionada.]
[PUNTOS_OBLIGATORIOS:
  1. Numero de beneficiarios directos
  2. Numero de beneficiarios indirectos
  3. Desagregacion por genero y edad
  4. Criterios de seleccion
]"""),

    # ── JUSTIFICACION ──
    (r'justificaci[oó]n\s*(de\s*la\s*intervenci[oó]n|social|t[eé]cnica|econ[oó]mica|ambiental|institucional)',
     lambda t, m: f"""[META: max=500, min=300, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Justificacion tecnica del proyecto" → pertinencia metodologica
  - "Justificacion social del proyecto" → impacto en beneficiarios
  - "Justificacion economica del proyecto" → costo-efectividad
  - "Justificacion ambiental del proyecto" → sostenibilidad ambiental
  - "Justificacion de enfoque de genero del proyecto" → equidad
  - "Justificacion de contribucion a ODS del proyecto" → alineamiento ODS
  - "Problema central del proyecto" → contexto del problema
]
[INSTRUCCION_REDACCION: Integrar las 6 justificaciones en una narrativa coherente que demuestre por que la intervencion es necesaria, pertinente y viable.]
[PUNTOS_OBLIGATORIOS:
  1. Justificacion tecnica con enfoque metodologico
  2. Justificacion social con impacto en beneficiarios
  3. Justificacion economica con costo-efectividad
  4. Dimension ambiental y de genero
]"""),

    # ── VALOR ANADIDO / PERTINENCIA ──
    (r'valor\s*a[ñn]adido|pertinencia|relevancia\s*frente|correspondencia\s*con',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Objetivo general del proyecto" → OG textual
  - "Objetivos especificos del proyecto" → OEs
  - "Sectores prioritarios de la convocatoria" → alineamiento sectorial
  - "Criterios de evaluacion de la convocatoria" → correspondencia
  - "Prioridades transversales de la convocatoria" → ejes transversales
  - "Acciones elegibles segun la convocatoria" → elegibilidad
]
[INSTRUCCION_REDACCION: Demostrar la correspondencia entre los objetivos del proyecto y las prioridades de la convocatoria. Copiar textualmente OG y OEs. Vincular cada OE con un sector/prioridad del call.]
[PUNTOS_OBLIGATORIOS:
  1. OG copiado textualmente
  2. Correspondencia OE-prioridad del call
  3. Alineamiento con sectores y ejes transversales
]"""),

    # ── CONTEXTO / ANTECEDENTES ──
    (r'contexto\s*(internacional|regional|nacional|territorial|institucional)|antecedentes|introducci[oó]n',
     lambda t, m: f"""[META: max=500, min=300, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Pais donde se ejecuta el proyecto" → contexto nacional
  - "Zona geografica exacta de intervencion" → contexto local
  - "Problema central del proyecto formulado como estado negativo observable" → problema
  - "Version ampliada del problema central con datos cuantitativos" → datos
  - "Diagnostico situacional del area de intervencion" → indicadores socioeconomicos
  - "Sector tematico principal del proyecto" → contexto sectorial
  - "Objetivos de Desarrollo Sostenible vinculados" → marco ODS
]
[INSTRUCCION_REDACCION: Desarrollar el contexto desde lo macro (internacional/nacional) a lo micro (territorial/local). Incluir datos de fuentes oficiales. Conectar el contexto con el problema identificado.]
[PUNTOS_OBLIGATORIOS:
  1. Contexto macro con datos internacionales/nacionales
  2. Contexto local con indicadores del area
  3. Vinculacion con ODS y marcos internacionales
  4. Conexion con el problema del proyecto
]"""),

    # ── EXPERIENCIA PREVIA / LECCIONES ──
    (r'experiencia\s*(previa|relevante)|lecciones\s*(aprendidas|incorporadas)|acciones\s*previas',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Experiencia relevante de la organizacion en proyectos similares" → proyectos previos
  - "Nombre legal completo de la organizacion solicitante" → ONG
  - "Areas tematicas de trabajo de la organizacion" → sectores de experiencia
  - "Sector tematico principal del proyecto" → sector actual
]
[INSTRUCCION_REDACCION: Presentar 3-5 proyectos relevantes ejecutados por la ONG con resultados, financiadores y lecciones. Vincular las lecciones con el diseno del proyecto actual.]
[PUNTOS_OBLIGATORIOS:
  1. Al menos 3 proyectos previos relevantes
  2. Resultados obtenidos en cada uno
  3. Lecciones incorporadas al diseno actual
]"""),

    # ── ANALISIS DE PARTES INTERESADAS / ACTORES ──
    (r'partes\s*interesadas|stakeholder|an[aá]lisis\s*de\s*actores|matriz\s*de\s*actores|actores\s*clave',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Lista completa de actores del proyecto con poder, interes y estrategia" → datos para tabla
  - "Vinculacion de actores con objetivos especificos" → columna OE vinculado
  - "Mapa de poder-interes de los stakeholders" → clasificacion
]
[COLUMNAS: Actor | Tipo | Poder (1-5) | Interes (1-5) | Estrategia | Rol | OE vinculado]
[INSTRUCCION_REDACCION: Generar tabla Word con python-docx. Encabezado azul oscuro, texto blanco. Minimo 10 actores.]"""),

    # ── INCENTIVOS / PODER / INFLUENCIA (sub-seccion de actores) ──
    (r'incentivos|poder.*influencia|involucramiento|titulares\s*de\s*(derechos|obligaciones)',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Texto narrativo del analisis de actores" → narrativa completa
  - "Mapa de poder-interes de los stakeholders" → clasificacion
  - "Riesgos de conflicto entre actores" → riesgos
  - "Relaciones entre actores del proyecto" → alianzas y conflictos
]
[INSTRUCCION_REDACCION: Desarrollar el analisis de poder e influencia de actores clave. Clasificar en cuadrantes del mapa poder-interes. Describir estrategias de involucramiento.]
[PUNTOS_OBLIGATORIOS:
  1. Clasificacion de actores por poder e interes
  2. Estrategias de involucramiento por tipo
  3. Riesgos de conflicto y mitigacion
]"""),

    # ── DIAGNOSTICO / NECESIDADES / BARRERAS ──
    (r'diagn[oó]stico|necesidades.*barreras|necesidades\s*diferenciadas|capacidades\s*existentes|brechas',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Diagnostico situacional del area de intervencion" → datos del diagnostico
  - "Beneficiarios directos del proyecto con cifras desagregadas" → poblacion
  - "Problema central del proyecto" → problema base
  - "Causas directas del problema central" → barreras
  - "Evaluacion transversal de genero del proyecto" → necesidades diferenciadas
]
[INSTRUCCION_REDACCION: Presentar el diagnostico de necesidades basado en datos del area. Diferenciar necesidades por genero, edad y vulnerabilidad. Identificar barreras y capacidades existentes.]
[PUNTOS_OBLIGATORIOS:
  1. Necesidades priorizadas con datos
  2. Diferenciacion por genero y edad
  3. Barreras identificadas
  4. Capacidades existentes
]"""),

    # ── GENERO / INCLUSION / DERECHOS ──
    (r'g[eé]nero|igualdad|juventud|diversidad|inclusi[oó]n|derechos\s*humanos|transversal.*(g[eé]nero|ambiente|inclusi[oó]n)',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Evaluacion transversal de genero del proyecto" → analisis de genero
  - "Evaluacion transversal de inclusion social del proyecto" → inclusion
  - "Porcentaje de mujeres entre los beneficiarios" → datos desagregados
  - "Prioridades transversales de la convocatoria" → requisitos del call
]
[INSTRUCCION_REDACCION: Presentar el enfoque de genero, juventud e inclusion del proyecto. Incluir indicadores desagregados y acciones especificas para cada eje transversal.]
[PUNTOS_OBLIGATORIOS:
  1. Analisis de genero con datos desagregados
  2. Acciones especificas de inclusion
  3. Indicadores de genero en el marco logico
]"""),

    # ── TEORIA DEL CAMBIO / LOGICA DE INTERVENCION ──
    (r'teor[ií]a\s*del\s*cambio|l[oó]gica\s*de\s*intervenci[oó]n|cadena\s*l[oó]gica|if.then|supuestos\s*causales',
     lambda t, m: f"""[META: max=500, min=300, formato=mixto]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Objetivo general del proyecto" → impacto
  - "Objetivos especificos del proyecto" → outcomes
  - "Resultados esperados por objetivo con indicadores" → outputs
  - "Actividades detalladas por resultado" → actividades
  - "Supuestos del marco logico por nivel" → supuestos
  - "Test de coherencia logica IF-THEN del proyecto" → cadena logica
]
[INSTRUCCION_REDACCION: Redactar la logica de intervencion: actividades → outputs → outcomes → impacto. Incluir cadena IF-THEN. Copiar textualmente OG y OEs.]
[PUNTOS_OBLIGATORIOS:
  1. OG copiado textualmente
  2. Cadena logica actividades → outputs → outcomes → impacto
  3. Supuestos por nivel
  4. Test IF-THEN
]"""),

    # ── ALTERNATIVAS / ESTRATEGIA SELECCIONADA ──
    (r'alternativas|estrategia\s*seleccionada|an[aá]lisis\s*de\s*alternativas',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Matriz de evaluacion multicriterio de estrategias" → tabla comparativa
  - "Estrategia de intervencion seleccionada con justificacion" → seleccion
  - "Alcance del proyecto: objetivos incluidos y excluidos" → scope
]
[COLUMNAS: Alternativa | Criterio 1 | Criterio 2 | ... | Total | Seleccionada]
[INSTRUCCION_REDACCION: Generar tabla de evaluacion multicriterio. Resaltar alternativa seleccionada. Incluir justificacion de la seleccion.]"""),

    # ── OBJETIVO GENERAL ──
    (r'objetivo\s*global|objetivo\s*general(?!\s*espec)|overall\s*objective|impact\s*level',
     lambda t, m: f"""[META: max=200, min=100, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Objetivo general del proyecto" → copiar TEXTUALMENTE
  - "Indicador objetivamente verificable del objetivo general" → IOV del OG
  - "Fuente de verificacion del indicador del objetivo general" → FdV
]
[INSTRUCCION_REDACCION: Presentar el OG copiado textualmente (NO parafrasear). Incluir IOV y fuente de verificacion. Vincular con el problema central.]
[PUNTOS_OBLIGATORIOS:
  1. OG copiado textualmente
  2. IOV del OG
  3. Fuente de verificacion
]"""),

    # ── OBJETIVOS ESPECIFICOS ──
    (r'objetivos?\s*espec[ií]ficos?|specific\s*objectives?|outcome\s*level',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Objetivo general del proyecto" → copiar TEXTUALMENTE
  - "Objetivos especificos del proyecto" → copiar TEXTUALMENTE cada uno
  - "Trazabilidad de cada OE hacia medios directos" → vinculacion con arbol
  - "Resultados esperados por objetivo con indicadores y metas" → indicadores
]
[INSTRUCCION_REDACCION: Presentar el OG textual, luego cada OE como subseccion con: (1) enunciado textual, (2) indicador verificable, (3) resultado esperado, (4) vinculacion con el arbol. Tabla resumen al final.]
[PUNTOS_OBLIGATORIOS:
  1. OG copiado textualmente
  2. Cada OE copiado textualmente con numeracion
  3. Indicador verificable por OE
  4. Meta cuantitativa por OE
  5. Tabla resumen OE-indicador-meta
]"""),

    # ── RESULTADOS ESPERADOS ──
    (r'resultados?\s*esperados?|expected\s*results?|outputs?\s*por\s*resultado|hip[oó]tesis\s*de\s*cambio',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Resultados esperados por objetivo con indicadores y metas" → resultados con IOV
  - "Objetivos especificos del proyecto" → contexto OE
  - "Actividades detalladas por resultado con responsables" → actividades vinculadas
  - "Hipotesis general y especificas de investigacion" → hipotesis
]
[INSTRUCCION_REDACCION: Presentar cada resultado esperado vinculado a su OE, con indicador, linea base, meta y actividades asociadas. Formato: tabla + narrativa de hipotesis de cambio.]
[PUNTOS_OBLIGATORIOS:
  1. Resultados por OE con indicadores
  2. Linea base y meta por resultado
  3. Actividades asociadas
]"""),

    # ── DESCRIPCION DE RESULTADOS INDIVIDUALES (R1, R2, R3...) ──
    (r'resultado\s*[1-5]|componente\s*[1-5]|output.*actividades.*entregables',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Resultados esperados por objetivo con indicadores y metas" → resultado especifico
  - "Actividades detalladas por resultado con responsables" → actividades
  - "Cronograma de actividades del proyecto" → temporalidad
]
[INSTRUCCION_REDACCION: Describir tecnicamente el resultado: enunciado, indicador, actividades detalladas, entregables, secuencia logica y responsables. Vincular con el OE correspondiente.]
[PUNTOS_OBLIGATORIOS:
  1. Enunciado del resultado
  2. Indicador con meta
  3. Actividades detalladas
  4. Entregables por actividad
  5. Responsable y cronograma
]"""),

    # ── RESUMEN DE LA ACCION / TITULO ──
    (r'resumen\s*de\s*la\s*acci[oó]n|t[ií]tulo.*localizaci[oó]n.*duraci[oó]n|ficha\s*resumen',
     lambda t, m: f"""[META: max=200, min=100, formato=tabla]
[TIPO: dato_directo]
[BUSCAR_EN_MEMORIA:
  - "Nombre oficial completo del proyecto" → titulo
  - "Pais donde se ejecuta el proyecto" → localizacion
  - "Zona geografica exacta de intervencion" → area
  - "Duracion del proyecto en meses" → duracion
  - "Presupuesto maximo del proyecto en euros" → monto
  - "Nombre legal completo de la organizacion solicitante" → solicitante
]
[INSTRUCCION_REDACCION: Generar tabla resumen con los datos clave del proyecto.]"""),

    # ── METODOLOGIA ──
    (r'metodolog[ií]a|enfoque\s*metodol[oó]gico|fases\s*de\s*implementaci[oó]n|herramientas.*mecanismos.*protocolos',
     lambda t, m: f"""[META: max=500, min=300, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Estrategia de intervencion seleccionada con justificacion" → enfoque
  - "Actividades detalladas por resultado con responsables" → actividades
  - "Justificacion tecnica del proyecto" → pertinencia metodologica
  - "Cronograma de actividades del proyecto" → fases
  - "Estructura de recursos humanos del proyecto" → equipo
]
[INSTRUCCION_REDACCION: Describir la metodologia: enfoque general, fases de implementacion, herramientas e instrumentos, mecanismos de control de calidad. Vincular con resultados esperados.]
[PUNTOS_OBLIGATORIOS:
  1. Enfoque metodologico general
  2. Fases de implementacion
  3. Herramientas e instrumentos
  4. Mecanismos de control de calidad
]"""),

    # ── GOBERNANZA / GESTION / COORDINACION ──
    (r'gobernanza|gesti[oó]n.*coordinaci[oó]n|toma\s*de\s*decisiones|coordinaci[oó]n\s*con\s*autoridades|mecanismos\s*de\s*gesti[oó]n',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Estructura de recursos humanos del proyecto" → organigrama
  - "Nombre legal completo de la organizacion solicitante" → entidad ejecutora
  - "Actividades detalladas por resultado con responsables" → responsabilidades
]
[INSTRUCCION_REDACCION: Describir la estructura de gobernanza del proyecto: comite directivo, equipo tecnico, mecanismos de decision, coordinacion con autoridades locales y otros actores.]
[PUNTOS_OBLIGATORIOS:
  1. Estructura organizativa
  2. Mecanismos de decision
  3. Coordinacion con actores clave
]"""),

    # ── SUBCONTRATACION / PROCUREMENT ──
    (r'subcontrataci[oó]n|procurement|externalizaci[oó]n|compras|apoyo\s*financiero\s*a\s*terceros',
     lambda t, m: f"""[META: max=300, min=100, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Presupuesto de contrataciones de personal y consultores" → contrataciones
  - "Presupuesto de adquisiciones de bienes y equipos" → adquisiciones
  - "Costos elegibles segun la convocatoria" → reglas
]
[COLUMNAS: Item | Tipo | Metodo | Monto estimado | Periodo]
[INSTRUCCION_REDACCION: Generar tabla de contrataciones y adquisiciones previstas. Incluir justificacion de cada externalizacion.]"""),

    # ── VISIBILIDAD / COMUNICACION ──
    (r'visibilidad|comunicaci[oó]n.*financiaci[oó]n|manual\s*de\s*visibilidad|productos.*canales.*cronograma',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Nombre del financiador principal del proyecto" → financiador
  - "Nombre oficial completo del proyecto" → proyecto
  - "Presupuesto maximo del proyecto en euros" → monto
]
[INSTRUCCION_REDACCION: Describir la estrategia de visibilidad y comunicacion: materiales, canales, cronograma, identidad visual del financiador. Incluir plan de comunicacion con actividades y medios.]
[PUNTOS_OBLIGATORIOS:
  1. Plan de comunicacion
  2. Materiales de visibilidad
  3. Identidad visual del financiador
  4. Cronograma de actividades de comunicacion
]"""),

    # ── SOLICITANTE / ORGANIZACION ──
    (r'solicitante\s*principal|identidad\s*legal|misi[oó]n.*mandato|capacidad\s*(t[eé]cnica|financiera|operativa)',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Nombre legal completo de la organizacion solicitante" → nombre
  - "Mision institucional de la organizacion" → mision
  - "Vision institucional de la organizacion" → vision
  - "Areas tematicas de trabajo de la organizacion" → sectores
  - "Experiencia relevante de la organizacion en proyectos similares" → experiencia
  - "Representante legal de la organizacion" → representante
]
[INSTRUCCION_REDACCION: Presentar la organizacion solicitante: identidad legal, mision, vision, areas de trabajo, experiencia relevante, capacidad operativa, tecnica y financiera.]
[PUNTOS_OBLIGATORIOS:
  1. Datos legales de la organizacion
  2. Mision y vision
  3. Areas de experiencia
  4. Capacidad operativa demostrada
]"""),

    # ── CO-SOLICITANTES / SOCIOS ──
    (r'co.solicitantes|entidades\s*afiliadas|asociados|contratistas.*terceros|capacidades\s*complementarias',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Nombre legal completo de la organizacion solicitante" → solicitante principal
  - "Relaciones entre actores del proyecto" → alianzas
  - "Lista completa de actores del proyecto" → socios potenciales
]
[INSTRUCCION_REDACCION: Describir el consorcio: rol de cada co-solicitante, valor anadido, capacidades complementarias, cobertura territorial. Si no hay co-solicitantes definidos, indicar perfil ideal.]
[PUNTOS_OBLIGATORIOS:
  1. Rol de cada entidad en el consorcio
  2. Valor anadido de cada socio
  3. Cobertura territorial complementaria
]"""),

    # ── MARCO LOGICO (TABLA) ──
    (r'marco\s*l[oó]gico|logframe|matriz\s*de\s*marco|impacto.*outcomes.*outputs',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Matriz de marco logico completa con 4 niveles" → estructura de la tabla
  - "Indicadores objetivamente verificables del marco logico" → columna IOV
  - "Supuestos del marco logico por nivel" → columna supuestos
]
[COLUMNAS: Logica de intervencion | IOV | Fuentes de verificacion | Supuestos]
[FILAS: Impacto (OG) | Outcome (OE) | Output 1..N (Resultados) | Actividades por resultado]
[INSTRUCCION_REDACCION: Generar tabla Word del marco logico completo. Encabezado azul #003366. Supuestos del OG vacios (regla C14).]"""),

    # ── COHERENCIA DEL MARCO LOGICO ──
    (r'coherencia\s*(vertical|horizontal)|verificaci[oó]n.*marco\s*l[oó]gico',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Matriz de marco logico completa con 4 niveles" → estructura
  - "Test de coherencia logica IF-THEN del proyecto" → validacion
  - "Supuestos del marco logico por nivel" → supuestos
]
[INSTRUCCION_REDACCION: Analizar la coherencia vertical (actividades→outputs→outcomes→impacto) y horizontal (IOV↔FdV↔Supuestos) del marco logico. Incluir test IF-THEN.]
[PUNTOS_OBLIGATORIOS:
  1. Coherencia vertical demostrada
  2. Coherencia horizontal por nivel
  3. Test IF-THEN
]"""),

    # ── INDICADORES ──
    (r'indicadores?\s*(objetivamente\s*verificables|de\s*impacto|de\s*outcome|de\s*output)|l[ií]nea\s*base.*meta|iov|desagregaciones',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Indicadores objetivamente verificables del marco logico" → tabla de indicadores
  - "Resultados esperados por objetivo con indicadores y metas" → metas
]
[COLUMNAS: Nivel | Indicador | Linea base | Meta | Unidad | Frecuencia | Desagregacion]
[INSTRUCCION_REDACCION: Generar tabla completa de indicadores con linea base, meta, unidad de medida, frecuencia de medicion y desagregaciones por genero/edad.]"""),

    # ── FUENTES DE VERIFICACION ──
    (r'fuentes\s*de\s*verificaci[oó]n|registros\s*internos|trazabilidad.*evidencia|calidad.*evidencia',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Indicadores objetivamente verificables del marco logico" → indicadores y FdV
  - "Matriz de marco logico completa con 4 niveles" → fuentes por nivel
]
[INSTRUCCION_REDACCION: Describir las fuentes de verificacion por nivel del marco logico. Indicar tipo de fuente (registro, encuesta, base de datos), frecuencia y responsable de recoleccion.]
[PUNTOS_OBLIGATORIOS:
  1. Fuentes de verificacion por nivel
  2. Tipo y frecuencia de cada fuente
  3. Responsable de recoleccion
]"""),

    # ── SISTEMA MEAL / SEGUIMIENTO ──
    (r'meal|seguimiento\s*operativo|evaluaci[oó]n.*aprendizaje|monitoreo|participaci[oó]n.*seguimiento',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Indicadores objetivamente verificables del marco logico" → indicadores de seguimiento
  - "Resultados esperados por objetivo con indicadores y metas" → metas
  - "Cronograma de actividades del proyecto" → periodicidad
  - "Estructura de recursos humanos del proyecto" → responsables MEAL
]
[INSTRUCCION_REDACCION: Describir el sistema MEAL: seguimiento operativo, evaluacion intermedia/final, mecanismos de aprendizaje, rendicion de cuentas, participacion de beneficiarios en el monitoreo.]
[PUNTOS_OBLIGATORIOS:
  1. Plan de seguimiento con periodicidad
  2. Evaluacion intermedia y final
  3. Mecanismos de aprendizaje
  4. Participacion de beneficiarios
]"""),

    # ── RIESGOS ──
    (r'an[aá]lisis\s*de\s*riesgos|riesgos\s*(pol[ií]ticos|institucionales|sociales|econ[oó]micos|ambientales)|matriz\s*de\s*probabilidad|mitigaci[oó]n',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Riesgos de conflicto entre actores" → riesgos sociales
  - "Supuestos del marco logico por nivel" → supuestos como riesgos inversos
  - "Supuestos criticos del proyecto" → condiciones externas
  - "Evaluacion transversal ambiental del proyecto" → riesgos ambientales
]
[INSTRUCCION_REDACCION: Desarrollar matriz de riesgos: politicos, institucionales, sociales, economicos, ambientales y de seguridad. Incluir probabilidad, impacto y medidas de mitigacion por riesgo.]
[PUNTOS_OBLIGATORIOS:
  1. Al menos 8 riesgos identificados
  2. Clasificacion por tipo
  3. Probabilidad e impacto
  4. Medidas de mitigacion
]"""),

    # ── SUPUESTOS / CONDICIONES PREVIAS ──
    (r'supuestos\s*(durante|posteriores|y\s*condiciones)|condiciones\s*previas',
     lambda t, m: f"""[META: max=300, min=150, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Supuestos criticos del proyecto" → supuestos externos
  - "Supuestos del marco logico por nivel" → supuestos por nivel
  - "Condiciones previas antes de iniciar el proyecto" → precondiciones
]
[INSTRUCCION_REDACCION: Listar y explicar los supuestos criticos durante la ejecucion y despues del cierre. Incluir condiciones previas necesarias antes del inicio.]
[PUNTOS_OBLIGATORIOS:
  1. Supuestos durante ejecucion
  2. Supuestos post-cierre
  3. Condiciones previas
]"""),

    # ── SOSTENIBILIDAD ──
    (r'sostenibilidad|estrategia\s*de\s*salida|sostenibilidad\s*(financiera|institucional|pol[ií]tica|ambiental|social)',
     lambda t, m: f"""[META: max=500, min=300, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Justificacion economica del proyecto" → sostenibilidad financiera
  - "Justificacion ambiental del proyecto" → sostenibilidad ambiental
  - "Supuestos criticos del proyecto" → condiciones de sostenibilidad
  - "Lista completa de actores del proyecto" → apropiacion local
  - "Estructura de recursos humanos del proyecto" → transferencia capacidades
]
[INSTRUCCION_REDACCION: Desarrollar los 4 mecanismos de sostenibilidad: (1) estrategia de salida, (2) modelo financiero post-proyecto, (3) transferencia de capacidades, (4) institucionalizacion. Incluir cronograma de transicion.]
[PUNTOS_OBLIGATORIOS:
  1. Estrategia de salida con cronograma
  2. Modelo financiero post-proyecto
  3. Transferencia de capacidades a actores locales
  4. Mecanismo de institucionalizacion
]"""),

    # ── REPLICABILIDAD / ESCALAMIENTO ──
    (r'replicabilidad|escalamiento|efectos\s*multiplicadores|r[eé]plica|difusi[oó]n.*apropiaci[oó]n',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Estrategia de intervencion seleccionada con justificacion" → modelo replicable
  - "Resultados esperados por objetivo con indicadores y metas" → resultados a escalar
  - "Pais donde se ejecuta el proyecto" → contexto territorial
]
[INSTRUCCION_REDACCION: Describir el potencial de replica y escalamiento: condiciones necesarias, actores responsables, recursos requeridos, territorios potenciales. Incluir estrategia de difusion.]
[PUNTOS_OBLIGATORIOS:
  1. Potencial de replica y condiciones
  2. Actores responsables de la replica
  3. Estrategia de difusion
]"""),

    # ── ESTRUCTURA DE DESGLOSE / PAQUETES DE TRABAJO ──
    (r'estructura\s*de\s*desglose|paquetes\s*de\s*trabajo|componentes.*l[ií]neas\s*de\s*actividad|relaci[oó]n.*actividades.*responsables',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Actividades detalladas por resultado con responsables" → actividades
  - "Resultados esperados por objetivo con indicadores" → resultados
  - "Estructura de recursos humanos del proyecto" → responsables
]
[COLUMNAS: Componente | Resultado | Actividad | Responsable | Entregable]
[INSTRUCCION_REDACCION: Generar tabla de estructura de desglose del trabajo (WBS) vinculando componentes, resultados, actividades y responsables.]"""),

    # ── CRONOGRAMA / PLAN DE ACCION ──
    (r'cronograma|plan\s*de\s*acci[oó]n\s*indicativo|hitos.*dependencias|ruta\s*cr[ií]tica',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Cronograma de actividades del proyecto" → datos del cronograma
  - "Cronograma tipo Gantt del proyecto" → formato Gantt
  - "Duracion del proyecto en meses" → periodo total
]
[COLUMNAS: Actividad | M1 | M2 | ... | M36 | Responsable | Hito]
[INSTRUCCION_REDACCION: Generar tabla Gantt con barras de actividad por mes. Resaltar hitos clave y dependencias.]"""),

    # ── ENTREGABLES / HITOS ──
    (r'entregables|hitos\s*(de\s*gobernanza|y\s*puntos\s*de\s*control)|puntos\s*de\s*control',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Resultados esperados por objetivo con indicadores y metas" → entregables
  - "Cronograma de actividades del proyecto" → hitos
  - "Actividades detalladas por resultado" → productos por actividad
]
[INSTRUCCION_REDACCION: Listar entregables por resultado con fecha de entrega y criterio de aceptacion. Incluir hitos de gobernanza y puntos de revision.]
[PUNTOS_OBLIGATORIOS:
  1. Entregables por resultado
  2. Fecha de entrega
  3. Hitos de gobernanza
]"""),

    # ── PRESUPUESTO (TABLA) ──
    (r'presupuesto\s*detallado|presupuesto\s*oficial|recursos\s*humanos\s*\(pres|viajes.*vi[aá]ticos|equipos.*suministros|costos\s*indirectos|reservas.*contingencias',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Distribucion del presupuesto por rubro" → presupuesto por rubro
  - "Detalle de lineas presupuestarias" → lineas detalladas
  - "Plan de recursos humanos del proyecto" → costos RRHH
  - "Presupuesto total del proyecto en euros" → total
]
[COLUMNAS: Rubro | Descripcion | Unidad | Cantidad | Costo unitario | Total EUR]
[INSTRUCCION_REDACCION: Generar tabla presupuestaria detallada con subtotales por rubro y total general.]"""),

    # ── PARAMETROS PRESUPUESTARIOS / COSTOS ELEGIBLES ──
    (r'par[aá]metros\s*presupuestarios|costos?\s*elegibles|tipo\s*de\s*cambio|criterios\s*de\s*imputaci[oó]n',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Costos elegibles segun la convocatoria" → costos permitidos
  - "Costos NO elegibles rechazados por el financiador" → costos excluidos
  - "Porcentaje de cofinanciacion de la UE" → regla financiera
  - "Presupuesto total del proyecto en euros" → monto total
]
[INSTRUCCION_REDACCION: Describir los parametros presupuestarios aplicables: costos elegibles y no elegibles, tipo de cambio, topes, reglas financieras del call.]
[PUNTOS_OBLIGATORIOS:
  1. Costos elegibles
  2. Costos no elegibles
  3. Reglas financieras del call
]"""),

    # ── FUENTES DE FINANCIACION / COFINANCIACION ──
    (r'fuentes\s*de\s*financiaci[oó]n|contribuci[oó]n.*UE|cofinanciaci[oó]n|aportaciones',
     lambda t, m: f"""[META: max=300, min=100, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Presupuesto maximo del proyecto en euros" → monto total
  - "Porcentaje de cofinanciacion de la UE" → porcentaje UE
  - "Nombre del financiador principal del proyecto" → financiador
]
[COLUMNAS: Fuente | Monto EUR | Porcentaje | Tipo | Estado]
[INSTRUCCION_REDACCION: Generar tabla de fuentes de financiacion: contribucion UE, cofinanciacion local, aportes en especie.]"""),

    # ── JUSTIFICACION PRESUPUESTARIA ──
    (r'justificaci[oó]n\s*(del\s*)?presupuest|coherencia\s*costo.actividad|coste.eficacia|razonabilidad',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Distribucion del presupuesto por rubro" → desglose
  - "Viabilidad presupuestaria del proyecto" → viabilidad
  - "Detalle de lineas presupuestarias" → lineas
  - "Presupuesto total del proyecto en euros" → total
]
[INSTRUCCION_REDACCION: Justificar el presupuesto demostrando coherencia costo-actividad-resultado. Argumentar razonabilidad de costos, coste-eficacia y alineamiento con reglas del call.]
[PUNTOS_OBLIGATORIOS:
  1. Coherencia costo-actividad-resultado
  2. Razonabilidad de costos principales
  3. Coste-eficacia demostrado
]"""),

    # ── ELEGIBILIDAD ──
    (r'elegibilidad|requisitos?\s*de\s*la\s*propuesta|criterios\s*de\s*elegibilidad',
     lambda t, m: f"""[META: max=400, min=200, formato=mixto]
[TIPO: narrativa_con_datos]
[BUSCAR_EN_MEMORIA:
  - "Criterios de elegibilidad del solicitante" → elegibilidad
  - "Acciones elegibles segun la convocatoria" → acciones permitidas
  - "Zona geografica elegible" → territorio
  - "Nombre legal completo de la organizacion solicitante" → solicitante
]
[INSTRUCCION_REDACCION: Demostrar que el solicitante, la accion, el territorio y el presupuesto cumplen todos los criterios de elegibilidad de la convocatoria.]
[PUNTOS_OBLIGATORIOS:
  1. Elegibilidad del solicitante demostrada
  2. Elegibilidad de la accion
  3. Elegibilidad territorial y temporal
]"""),

    # ── DOCUMENTACION LEGAL ──
    (r'documentaci[oó]n\s*legal|estatutos|registro|identificaci[oó]n\s*fiscal|formularios\s*de\s*entidad|declaraciones.*mandatos|estados\s*financieros|auditor[ií]as',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Nombre legal completo de la organizacion solicitante" → ONG
  - "Numero de identificacion tributaria de la ONG" → NIT
  - "Representante legal de la organizacion" → rep. legal
]
[COLUMNAS: Documento | Descripcion | Estado | Fecha]
[INSTRUCCION_REDACCION: Generar checklist de documentos legales requeridos con estado de preparacion.]"""),

    # ── CUMPLIMIENTO TRANSVERSAL / ETICA / PROTECCION ──
    (r'cumplimiento\s*transversal|protecci[oó]n\s*de\s*datos|[eé]tica|integridad|prevenci[oó]n\s*de\s*fraude|salvaguardas|conflictos\s*de\s*inter[eé]s|debida\s*diligencia',
     lambda t, m: f"""[META: max=300, min=150, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Prioridades transversales de la convocatoria" → requisitos transversales
  - "Nombre legal completo de la organizacion solicitante" → entidad responsable
]
[INSTRUCCION_REDACCION: Describir las medidas de cumplimiento transversal: proteccion de datos, etica, integridad, prevencion de fraude, salvaguardas, conflictos de interes. Incluir protocolos y responsables.]
[PUNTOS_OBLIGATORIOS:
  1. Proteccion de datos y consentimiento
  2. Protocolos de etica
  3. Prevencion de fraude
  4. Salvaguardas
]"""),

    # ── INNOVACION / DIGITALIZACION / SOSTENIBILIDAD AMBIENTAL ──
    (r'innovaci[oó]n\s*social|digitalizaci[oó]n|sostenibilidad\s*ambiental',
     lambda t, m: f"""[META: max=400, min=200, formato=narrativa]
[TIPO: narrativa_generada]
[BUSCAR_EN_MEMORIA:
  - "Evaluacion transversal ambiental del proyecto" → sostenibilidad ambiental
  - "Justificacion ambiental del proyecto" → impacto ambiental
  - "Estrategia de intervencion seleccionada con justificacion" → elementos innovadores
  - "Prioridades transversales de la convocatoria" → ejes requeridos
]
[INSTRUCCION_REDACCION: Describir los componentes de innovacion social, sostenibilidad ambiental y digitalizacion del proyecto. Vincular con prioridades transversales del call.]
[PUNTOS_OBLIGATORIOS:
  1. Elementos innovadores del proyecto
  2. Medidas de sostenibilidad ambiental
  3. Componente digital si aplica
]"""),

    # ── MAPEO / TRAZABILIDAD ──
    (r'mapeo|trazabilidad|lista\s*de\s*verificaci[oó]n|checklist',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Matriz de marco logico completa con 4 niveles" → estructura logica
  - "Resultados esperados por objetivo" → resultados
]
[COLUMNAS: Seccion documento madre | Seccion formulario oficial | Estado | Pagina]
[INSTRUCCION_REDACCION: Generar tabla de mapeo entre el documento madre y los entregables oficiales del call.]"""),

    # ── APROBACION / DECLARACION ──
    (r'aprobaci[oó]n|validaci[oó]n\s*interna|declaraci[oó]n\s*(de\s*originalidad|del\s*solicitante)|mandatos\s*de\s*co',
     lambda t, m: f"""[META: max=200, min=100, formato=narrativa]
[TIPO: dato_directo]
[BUSCAR_EN_MEMORIA:
  - "Nombre legal completo de la organizacion solicitante" → organizacion
  - "Representante legal de la organizacion" → firmante
  - "Nombre oficial completo del proyecto" → proyecto
]
[INSTRUCCION_REDACCION: Generar texto de declaracion/aprobacion con espacios para firma, fecha y sello. Incluir datos del representante legal.]"""),

    # ── FORMULARIO / DOCUMENTOS OFICIALES ──
    (r'formulario\s*completo|presupuesto\s*oficial|marco\s*l[oó]gico\s*oficial|cronograma.*plan\s*de\s*acci[oó]n|formularios\s*de\s*identificaci[oó]n',
     lambda t, m: f"""[META: max=200, min=50, formato=tabla]
[TIPO: dato_directo]
[BUSCAR_EN_MEMORIA:
  - "Nombre oficial completo del proyecto" → referencia
  - "Referencia exacta de la convocatoria" → convocatoria
]
[INSTRUCCION_REDACCION: Indicar que este documento se genera como anexo separado usando los datos de la memoria central. Incluir referencia al documento y su ubicacion.]"""),

    # ── OPERACIONALIZACION DE VARIABLES ──
    (r'operacionalizaci[oó]n|variables\s*(dependientes?|independientes?)',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Variable dependiente de la investigacion" → VD
  - "Variables independientes del proyecto" → VIs
  - "Dimensiones e indicadores de las variables" → dimensiones
]
[COLUMNAS: Variable | Tipo | Dimensiones | Indicadores | Escala]
[INSTRUCCION_REDACCION: Generar tabla de operacionalizacion de variables con dimensiones, indicadores y escalas de medicion.]"""),

    # ── MATRIZ DE CONSISTENCIA ──
    (r'matriz\s*de\s*consistencia|preguntas\s*de\s*investigaci[oó]n|hip[oó]tesis',
     lambda t, m: f"""[META: max=100, min=0, formato=tabla]
[TIPO: tabla_estructurada]
[BUSCAR_EN_MEMORIA:
  - "Pregunta de investigacion general" → pregunta general
  - "Preguntas de investigacion especificas" → preguntas por OE
  - "Hipotesis general de la investigacion" → HG
  - "Hipotesis especificas" → HEs
  - "Objetivos especificos del proyecto" → OEs
]
[COLUMNAS: Problema | Objetivo | Hipotesis | Variable | Indicador | Metodo]
[INSTRUCCION_REDACCION: Generar tabla de consistencia investigativa vinculando problemas, objetivos, hipotesis, variables e indicadores.]"""),
]


def find_heading_for_meta(doc, meta_idx):
    """Busca el titulo de seccion mas cercano anterior al META tag."""
    for j in range(meta_idx - 1, max(0, meta_idx - 10), -1):
        p = doc.paragraphs[j]
        txt = p.text.strip()
        if not txt:
            continue
        if p.style.name.startswith('Heading'):
            return txt
        # Detectar titulos numerados (1.1, 1.1.1, etc.)
        if len(txt) > 3 and txt[0].isdigit() and '.' in txt[:6]:
            return txt
        # Texto en mayusculas (CAPITULO, PRELIMINARES, etc.)
        if txt.isupper() and len(txt) > 5:
            return txt
    return ''


def match_section(title):
    """Busca la regla que mejor coincide con el titulo de seccion."""
    title_lower = title.lower()
    for pattern, generator in SECTION_RULES:
        if re.search(pattern, title_lower):
            return generator
    return None


def generate_generic_placeholder(title, original_meta):
    """Genera un placeholder generico mejorado cuando no hay regla especifica."""
    # Extraer max/formato del META original
    max_match = re.search(r'max=(\d+)', original_meta)
    max_val = max_match.group(1) if max_match else '400'
    fmt_match = re.search(r'formato=(\w+)', original_meta)
    fmt = fmt_match.group(1) if fmt_match else 'narrativa'

    # Determinar tipo basado en formato
    if fmt == 'tabla':
        tipo = 'tabla_estructurada'
    elif 'mixto' in fmt:
        tipo = 'narrativa_con_datos'
    else:
        tipo = 'narrativa_generada'

    # Extraer puntos si existen y no son genericos
    puntos_match = re.search(r'puntos=(.+?)(?:\]|$)', original_meta)
    puntos_text = ''
    if puntos_match:
        puntos_raw = puntos_match.group(1).strip()
        if 'contenido relevante segun titulo' not in puntos_raw:
            puntos_text = f"\n[PUNTOS_OBLIGATORIOS: {puntos_raw}]"

    return f"""[META: max={max_val}, min={int(int(max_val)*0.5)}, formato={fmt}]
[TIPO: {tipo}]
[BUSCAR_EN_MEMORIA:
  - "Problema central del proyecto" → contexto del problema
  - "Objetivo general del proyecto" → marco de referencia
  - "Objetivos especificos del proyecto" → vinculacion con OEs
  - "Zona geografica de intervencion" → contexto territorial
  - "Sector tematico principal del proyecto" → contexto sectorial
]
[INSTRUCCION_REDACCION: Redactar la seccion "{title}" utilizando los datos de la memoria central. Mantener lenguaje tecnico PCM. Vincular con el marco logico del proyecto. Copiar textualmente OG y OEs cuando se mencionen — NO parafrasear.]{puntos_text}"""


def process_plantilla(filename):
    """Procesa una plantilla DOCX enriqueciendo sus META tags."""
    filepath = os.path.join(PLANTILLAS_DIR, filename)
    doc = Document(filepath)

    total_meta = 0
    enriched = 0
    generic_remaining = 0

    for i, para in enumerate(doc.paragraphs):
        if '[META:' not in para.text:
            continue

        total_meta += 1
        original_text = para.text
        heading = find_heading_for_meta(doc, i)

        # Buscar regla que coincida
        generator = match_section(heading)

        if generator:
            new_text = generator(heading, original_text)
            enriched += 1
        else:
            new_text = generate_generic_placeholder(heading, original_text)
            if 'contenido relevante segun titulo' in original_text:
                enriched += 1  # Mejoramos el generico

        # Verificar si queda generico
        if 'contenido relevante segun titulo' in new_text:
            generic_remaining += 1

        # Reemplazar texto del parrafo
        para.clear()
        run = para.add_run(new_text)
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(128, 128, 128)
        run.font.italic = True

    # Guardar
    doc.save(filepath)
    return total_meta, enriched, generic_remaining


def main():
    # Crear directorio de backup
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    for filename in FILES:
        filepath = os.path.join(PLANTILLAS_DIR, filename)
        if not os.path.exists(filepath):
            print(f'SKIP {filename}: no existe')
            continue

        # Backup
        backup_name = f'{os.path.splitext(filename)[0]}_{timestamp}.docx'
        shutil.copy2(filepath, os.path.join(BACKUP_DIR, backup_name))

        # Procesar
        total, enriched, generic = process_plantilla(filename)
        status = 'OK' if generic == 0 else f'{generic} genericos restantes'
        print(f'{filename}: {total} META tags, {enriched} enriquecidos, {status}')


if __name__ == '__main__':
    main()
