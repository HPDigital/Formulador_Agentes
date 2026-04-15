"""Schema de claves para el DataBus de FORMULADOR V2.

Fuente de verdad absoluta. NUNCA usar strings sueltos para
acceder al bus en ningun archivo del proyecto.
"""

from __future__ import annotations


class Keys:
    """Constantes de clave para el DataBus."""

    # ── Contexto del proyecto ──────────────────────────────────
    PAIS                      = "proyecto.pais"
    ANIO                      = "proyecto.anio"
    SECTOR                    = "proyecto.sector"
    PRESUPUESTO_TOTAL         = "proyecto.presupuesto_total"
    MONEDA                    = "proyecto.moneda"
    TITULO                    = "proyecto.titulo"
    DURACION_MESES            = "proyecto.duracion_meses"
    ORG_EJECUTORA             = "proyecto.org_ejecutora"

    # ── Datos Proyecto EU ──────────────────────────────────────
    EU_FUENTE_TEXTO           = "datos.eu.fuente_texto"
    EU_DATOS                  = "datos.eu.datos"
    EU_LINEAMIENTOS           = "datos.eu.lineamientos"
    EU_CONDICIONES_FORMATEADAS = "datos.eu.condiciones_formateadas"

    # ── Datos ONG ──────────────────────────────────────────────
    ONG_FUENTE_TEXTO          = "datos.ong.fuente_texto"
    ONG_DATOS                 = "datos.ong.datos"
    ONG_REPRESENTANTE         = "datos.ong.representante"

    # ── Fase 0: Delimitacion ───────────────────────────────────
    F0_DEPARTAMENTO           = "datos.f0.departamento"
    F0_PROVINCIA              = "datos.f0.provincia"
    F0_CANTON                 = "datos.f0.canton"
    DONDE                     = "datos.f0.donde"
    QUIEN_QUE                 = "datos.f0.quien_que"
    PROBLEMA                  = "datos.f0.problema"
    PROBLEMA_AMPLIADO         = "datos.f0.problema_ampliado"

    # ── Fase 0.4: Operacionalizacion ──────────────────────────
    FENOMENO_OBSERVABLE       = "datos.f0.fenomeno_observable"
    VDP                       = "datos.f0.variable_dependiente_principal"
    UNIDAD_MEDIDA             = "datos.f0.unidad_medida"
    UNIDAD_ANALISIS           = "datos.f0.unidad_analisis"
    OPCIONES_MEDICION         = "datos.f0.opciones_medicion"
    JUSTIFICACION_VARIABLE    = "datos.f0.justificacion_variable"

    # ── Fase 1: Arbol del Problema ────────────────────────────
    CAUSAS_DIRECTAS           = "datos.f1.causas_directas"
    CAUSAS_ESTRUCTURALES      = "datos.f1.causas_estructurales"
    CONSECUENCIAS_DIRECTAS    = "datos.f1.consecuencias_directas"
    CONSECUENCIAS_SISTEMICAS  = "datos.f1.consecuencias_sistemicas"
    CHECKLIST_F1              = "datos.f1.checklist"

    # ── Fase 2: Solucion y Objetivos ──────────────────────────
    SOLUCION_HUMANO           = "datos.f2.solucion_humano"
    SOLUCION_IA_MEJORADA      = "datos.f2.solucion_ia_mejorada"
    SOLUCIONES_ALTERNATIVAS   = "datos.f2.soluciones_alternativas"
    SOLUCION_FINAL_SELECCION  = "datos.f2.solucion_final_seleccion"
    SOLUCION_FINAL_TEXTO      = "datos.f2.solucion_final_texto"
    SOLUCION_JUSTIFICACION    = "datos.f2.solucion_justificacion"
    SOLUCION_TRAZABILIDAD     = "datos.f2.solucion_trazabilidad"

    OG_HUMANO                 = "datos.f2.og_humano"
    OG_IA_SUGERIDO            = "datos.f2.og_ia_sugerido"
    OG_FINAL                  = "datos.f2.og_final"
    OES_HUMANO                = "datos.f2.oes_humano"
    OES_IA_MEJORADOS          = "datos.f2.oes_ia_mejorados"
    OES_IA_PROPUESTOS         = "datos.f2.oes_ia_propuestos"
    OES_FINALES               = "datos.f2.oes_finales"
    OES_JUSTIFICACION         = "datos.f2.oes_justificacion"
    OES_TRAZABILIDAD          = "datos.f2.oes_trazabilidad"

    VD_NOMBRE                 = "datos.f2.vd_nombre"
    VD_DEFINICION             = "datos.f2.vd_definicion"
    VD_INDICADOR              = "datos.f2.vd_indicador"
    VD_UNIDAD                 = "datos.f2.vd_unidad"
    VD_FUENTE                 = "datos.f2.vd_fuente"
    VARIABLES_INDEPENDIENTES  = "datos.f2.variables_independientes"

    CHECKLIST_F2              = "datos.f2.checklist"

    # ── Fase 3: Matriz de Consistencia ────────────────────────
    MATRIZ_CONSISTENCIA       = "datos.f3.matriz_consistencia"

    # ── Fase 4: Marco Teorico ─────────────────────────────────
    F4_PAIS_REFERENCIA        = "datos.f4.pais_referencia"
    F4_ANTECEDENTES           = "datos.f4.antecedentes"
    F4_CORPUS_DIR             = "datos.f4.corpus_dir"
    F4_CORPUS_MANIFEST        = "datos.f4.corpus_manifest"
    F4_DESCARGA_STATS         = "datos.f4.descarga_stats"
    F4_RANKING_TOP5           = "datos.f4.ranking_top5"
    F4_SELECCIONES_VI         = "datos.f4.selecciones_vi"
    F4_INDICADORES            = "datos.f4.indicadores"
    F4_SUSTENTO               = "datos.f4.sustento"
    F4_COSTOS_UNITARIOS       = "datos.f4.costos_unitarios"
    F4_PRESUPUESTO_ACCIONES   = "datos.f4.presupuesto_acciones"

    # ── Fase 5: Marco Logico ──────────────────────────────────
    F5_LOGFRAME               = "datos.f5.logframe"
    F5_ACTIVIDADES            = "datos.f5.actividades"
    F5_COSTOS_UNITARIOS       = "datos.f5.costos_unitarios"
    F5_PRESUPUESTO_INTEGRAL   = "datos.f5.presupuesto_integral"

    # ── Fase 6: Operacionalizacion Variables ──────────────────
    F6_MATRIZ_OPERACIONALIZACION = "datos.f6.matriz_operacionalizacion"

    # ── Fase 7: Marco Logico Oficial A.2 ──────────────────────
    F7_MARCO_LOGICO           = "datos.f7.marco_logico"

    # ── Fase 8: Presupuesto A.3 ──────────────────────────────
    F8_PRESUPUESTO            = "datos.f8.presupuesto"
    F8_GANTT                  = "datos.f8.gantt"
    F8_RRHH                   = "datos.f8.rrhh"

    # ── Fase 9: Ficha Legal A.4 ──────────────────────────────
    F9_FICHA_LEGAL            = "datos.f9.ficha_legal"

    # ── Fase 10: Ficha Financiera A.5 ─────────────────────────
    F10_FICHA_FINANCIERA      = "datos.f10.ficha_financiera"

    # ── Fase 11: Documentos ───────────────────────────────────
    F11_TESIS_METADATA        = "datos.f11.tesis_metadata"
    F11_TESIS_DOCX_PATH       = "datos.f11.tesis_docx_path"
    F11_DOCUMENTO_PARTE2      = "datos.f11.documento_parte2"
    F11_DOCUMENTO_SINTESIS    = "datos.f11.documento_sintesis"

    # ── Artefactos (paths a archivos generados) ──────────────
    ARBOL_PROBLEMAS_PNG       = "artefacto.arbol_problemas.png"
    ARBOL_OBJETIVOS_PNG       = "artefacto.arbol_objetivos.png"
    MATRIZ_STAKEHOLDERS_PNG   = "artefacto.stakeholders.png"
    MATRIZ_RIESGOS_PNG        = "artefacto.riesgos.png"
    MARCO_LOGICO_PNG          = "artefacto.marco_logico.png"
    TABLA_INDICADORES_PNG     = "artefacto.indicadores.png"
    PRESUPUESTO_XLSX          = "artefacto.presupuesto.xlsx"
    CRONOGRAMA_XLSX           = "artefacto.cronograma.xlsx"
    MARCO_LOGICO_XLSX         = "artefacto.marco_logico.xlsx"

    # ── Metadatos del pipeline ────────────────────────────────
    COMPLETED_BLOCKS          = "meta.completed_blocks"
    BLOCK_VERSIONS            = "meta.block_versions"
    BLOCK_DRAFTS              = "meta.block_drafts"
    SKILL_COMPLETIONS         = "meta.skills.completed_ids"
    SKILL_RUN_LOG             = "meta.skills.run_log"
    SKILL_LAST_OUTPUTS        = "meta.skills.last_outputs"
    AGENT_COMPLETIONS         = "meta.agents.completed_ids"
    CATALOG_GAP_REQUESTS      = "meta.catalog.gap_requests"
    ORCHESTRATOR_DECISIONS    = "meta.orchestrator.decisions"
    MEMORY_SNAPSHOTS          = "meta.memory.snapshots"

    # ── Costos referencia ─────────────────────────────────────
    COSTOS_REFERENCIA         = "datos.costos_referencia"
    TASA_CAMBIO_EUR           = "datos.tasa_cambio_eur"
