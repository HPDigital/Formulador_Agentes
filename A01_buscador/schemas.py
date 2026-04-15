"""
Schemas Pydantic y Base de Datos de Entidades Financiadoras
Agente Buscador de Convocatorias Internacionales
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import date, datetime
from enum import Enum


class TipoOrganizacion(str, Enum):
    ONG = "ong"
    UNIVERSIDAD = "universidad"
    GOBIERNO_LOCAL = "gobierno_local"
    EMPRESA_SOCIAL = "empresa_social"
    CONSORCIO = "consorcio"
    OTRO = "otro"


class TematicaFinanciable(str, Enum):
    DERECHOS_HUMANOS = "derechos_humanos_gobernanza"
    GENERO = "igualdad_genero"
    CAMBIO_CLIMATICO = "cambio_climatico_ambiente"
    SEGURIDAD_ALIMENTARIA = "seguridad_alimentaria"
    WASH = "agua_saneamiento_higiene"
    SALUD = "salud_bienestar"
    EDUCACION = "educacion_formacion"
    INFANCIA = "proteccion_infancia_juventud"
    MIGRACION = "migracion_refugiados"
    DESARROLLO_ECONOMICO = "desarrollo_economico_empleo"
    AGRICULTURA = "agricultura_sostenible"
    ENERGIA = "energia_renovable"
    RESILIENCIA = "reduccion_riesgos_desastres"
    PAZ = "paz_seguridad_conflictos"
    INCLUSION_DIGITAL = "inclusion_digital_tecnologia"
    ECONOMIA_SOCIAL = "economia_social_solidaria"
    CULTURA = "cultura_patrimonio"
    INFRAESTRUCTURA = "infraestructura_urbano"
    BIODIVERSIDAD = "biodiversidad_conservacion"
    JUSTICIA_SOCIAL = "justicia_social_pobreza"


class InputUsuario(BaseModel):
    """Información recopilada del usuario en Paso 1."""
    descripcion_problema: str = Field(
        ..., description="Descripción del problema social/ambiental/económico"
    )
    pais: str = Field(..., description="País donde se implementará el proyecto")
    region_subnacional: Optional[str] = Field(
        None, description="Región o departamento específico"
    )
    tipo_organizacion: TipoOrganizacion
    presupuesto_min: Optional[float] = None
    presupuesto_max: Optional[float] = None
    moneda: str = Field(default="USD")


class ClasificacionTematica(BaseModel):
    """Resultado de la clasificación temática del problema."""
    tematicas_primarias: list[TematicaFinanciable] = Field(
        ..., min_length=1, max_length=3,
        description="Temáticas principales (máximo 3)"
    )
    tematicas_secundarias: list[TematicaFinanciable] = Field(
        default=[], max_length=4,
        description="Temáticas complementarias"
    )
    palabras_clave: list[str] = Field(
        ..., description="Keywords para búsqueda en sitios web"
    )
    resumen_proyecto: str = Field(
        ..., description="Resumen de 2-3 frases del proyecto potencial"
    )


class EntidadFinanciadora(BaseModel):
    """Entidad de la base de datos."""
    nombre: str
    sigla: str
    url_convocatorias: HttpUrl
    cobertura_geografica: list[str]
    tematicas_principales: list[TematicaFinanciable]
    tipo_entidad: str  # multilateral, bilateral, fundacion, red, regional


class ConvocatoriaEncontrada(BaseModel):
    """Convocatoria identificada durante el escaneo."""
    id: str = Field(..., description="Identificador único generado")
    titulo: str
    entidad: str
    sigla_entidad: str
    url_convocatoria: HttpUrl
    fecha_apertura: Optional[date] = None
    fecha_cierre: date
    monto_minimo: Optional[float] = None
    monto_maximo: Optional[float] = None
    moneda: str = "EUR"
    tematicas: list[str]
    paises_elegibles: list[str]  # ["global"] o lista de países
    tipos_org_elegibles: list[str]
    duracion_min_meses: Optional[int] = None
    duracion_max_meses: Optional[int] = None
    cofinanciamiento_requerido: Optional[float] = Field(
        None, description="Porcentaje de cofinanciamiento (ej: 20.0)"
    )
    idiomas_aplicacion: list[str] = ["en"]
    resumen: str = Field(..., description="Resumen breve de la convocatoria")

    # Scores de coincidencia
    score_tematico: float = Field(0.0, ge=0, le=1)
    score_geografico: float = Field(0.0, ge=0, le=1)
    score_organizacion: float = Field(0.0, ge=0, le=1)
    score_temporal: float = Field(0.0, ge=0, le=1)
    score_presupuesto: float = Field(0.0, ge=0, le=1)
    score_total: float = Field(0.0, ge=0, le=1)


class DatosConvocatoriaCompletos(BaseModel):
    """Datos completos extraídos de la convocatoria seleccionada (Paso 6)."""
    # Identificación
    titulo_completo: str
    referencia_codigo: Optional[str] = None
    entidad_financiadora: str
    programa_instrumento: Optional[str] = None
    url_oficial: HttpUrl

    # Contenido
    objetivos: list[str]
    prioridades: list[str]
    resultados_esperados: list[str] = []

    # Elegibilidad
    paises_elegibles: list[str]
    tipos_organizacion_elegibles: list[str]
    requisitos_consorcio: Optional[str] = None
    criterios_exclusion: list[str] = []

    # Financiamiento
    presupuesto_total_programa: Optional[float] = None
    monto_minimo_proyecto: Optional[float] = None
    monto_maximo_proyecto: Optional[float] = None
    cofinanciamiento_porcentaje: Optional[float] = None
    moneda: str = "EUR"

    # Tiempos
    duracion_min_meses: Optional[int] = None
    duracion_max_meses: Optional[int] = None
    fecha_apertura: Optional[date] = None
    fecha_cierre: date
    fecha_evaluacion_estimada: Optional[date] = None
    fecha_notificacion_estimada: Optional[date] = None
    fecha_inicio_proyecto_estimada: Optional[date] = None

    # Aplicación
    documentos_requeridos: list[str]
    criterios_evaluacion: list[dict] = Field(
        default=[], description="[{'criterio': str, 'ponderacion': float}]"
    )
    formato_aplicacion: Optional[str] = None
    plataforma_envio: Optional[str] = None

    # Contacto
    email_contacto: Optional[str] = None
    persona_contacto: Optional[str] = None
    info_sessions: list[str] = []

    # Documentos descargados
    documentos_descargados: list[dict] = Field(
        default=[],
        description="[{'nombre': str, 'tipo': str, 'path_local': str, 'url_origen': str}]"
    )

    # Metadata
    fecha_extraccion: datetime
    clasificacion_tematica: list[str]
    score_coincidencia: float


# ─────────────────────────────────────────────
# BASE DE DATOS DE ENTIDADES FINANCIADORAS
# ─────────────────────────────────────────────

ENTIDADES_DB = [
    # ── 3.1 Organismos Multilaterales y Agencias ONU ──
    {
        "nombre": "Unión Europea - EuropeAid",
        "sigla": "EU",
        "url_convocatorias": "https://ec.europa.eu/info/funding-tenders/opportunities/portal/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Unión Europea - Neighbourhood (NDICI)",
        "sigla": "EU-NDICI",
        "url_convocatorias": "https://neighbourhood-enlargement.ec.europa.eu/funding-and-technical-assistance/calls-proposals_en",
        "cobertura_geografica": ["vecindario EU"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Banco Mundial",
        "sigla": "WB",
        "url_convocatorias": "https://www.worldbank.org/en/projects-operations/products-and-services/brief/trust-fund-directory",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Banco Interamericano de Desarrollo",
        "sigla": "BID",
        "url_convocatorias": "https://www.iadb.org/en/projects",
        "cobertura_geografica": ["LAC", "américa latina", "caribe"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Banco Africano de Desarrollo",
        "sigla": "AfDB",
        "url_convocatorias": "https://www.afdb.org/en/projects-and-operations",
        "cobertura_geografica": ["África"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Banco Asiático de Desarrollo",
        "sigla": "ADB",
        "url_convocatorias": "https://www.adb.org/projects",
        "cobertura_geografica": ["Asia-Pacífico", "asia"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "PNUD",
        "sigla": "UNDP",
        "url_convocatorias": "https://procurement-notices.undp.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "UNICEF",
        "sigla": "UNICEF",
        "url_convocatorias": "https://www.unicef.org/partnerships/funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.INFANCIA, TematicaFinanciable.EDUCACION, TematicaFinanciable.SALUD],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "OMS/WHO",
        "sigla": "WHO",
        "url_convocatorias": "https://www.who.int/about/accountability/funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SALUD],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "FAO",
        "sigla": "FAO",
        "url_convocatorias": "https://www.fao.org/partnerships/resource-partners/funding-opportunities/en/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SEGURIDAD_ALIMENTARIA, TematicaFinanciable.AGRICULTURA],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "UNESCO",
        "sigla": "UNESCO",
        "url_convocatorias": "https://www.unesco.org/en/partnerships",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.EDUCACION, TematicaFinanciable.CULTURA],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "OIT/ILO",
        "sigla": "ILO",
        "url_convocatorias": "https://www.ilo.org/partnerships-and-field-support",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.DESARROLLO_ECONOMICO],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "ACNUR/UNHCR",
        "sigla": "UNHCR",
        "url_convocatorias": "https://www.unhcr.org/what-we-do/how-we-work/partnerships",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.MIGRACION],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "ONU Mujeres / UN Women",
        "sigla": "UNWOMEN",
        "url_convocatorias": "https://www.unwomen.org/en/partnerships/civil-society/fund-for-gender-equality",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.GENERO],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "UNEP / PNUMA",
        "sigla": "UNEP",
        "url_convocatorias": "https://www.unep.org/about-un-environment-programme/funding-and-partnerships",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.BIODIVERSIDAD],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "OCHA / CERF",
        "sigla": "CERF",
        "url_convocatorias": "https://cerf.un.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.RESILIENCIA],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Fondo Verde para el Clima",
        "sigla": "GCF",
        "url_convocatorias": "https://www.greenclimate.fund/projects",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Fondo Global (GFATM)",
        "sigla": "GFATM",
        "url_convocatorias": "https://www.theglobalfund.org/en/funding-model/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SALUD],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "Fondo para el Medio Ambiente Mundial",
        "sigla": "GEF",
        "url_convocatorias": "https://www.thegef.org/projects-operations/database",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.BIODIVERSIDAD],
        "tipo_entidad": "multilateral",
    },
    {
        "nombre": "FIDA / IFAD",
        "sigla": "IFAD",
        "url_convocatorias": "https://www.ifad.org/en/calls-for-proposals",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.AGRICULTURA, TematicaFinanciable.DESARROLLO_ECONOMICO],
        "tipo_entidad": "multilateral",
    },
    # ── 3.2 Agencias de Cooperación Bilateral ──
    {
        "nombre": "USAID",
        "sigla": "USAID",
        "url_convocatorias": "https://www.usaid.gov/work-usaid/get-grant-or-contract/opportunities",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "GIZ / BMZ",
        "sigla": "GIZ",
        "url_convocatorias": "https://www.giz.de/en/workingwithgiz/call_for_proposals.html",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "AFD (Agence Française de Développement)",
        "sigla": "AFD",
        "url_convocatorias": "https://www.afd.fr/en/page-thematique-axe/calls-proposals",
        "cobertura_geografica": ["global", "África", "asia"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "AECID",
        "sigla": "AECID",
        "url_convocatorias": "https://www.aecid.es/convocatorias",
        "cobertura_geografica": ["LAC", "américa latina", "África", "asia"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "DFID / FCDO",
        "sigla": "FCDO",
        "url_convocatorias": "https://www.gov.uk/international-development-funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "SIDA",
        "sigla": "SIDA",
        "url_convocatorias": "https://www.sida.se/en/for-partners/funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "NORAD",
        "sigla": "NORAD",
        "url_convocatorias": "https://www.norad.no/en/front/funding/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "DANIDA",
        "sigla": "DANIDA",
        "url_convocatorias": "https://amg.um.dk/programmes-and-projects",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "SDC / COSUDE",
        "sigla": "SDC",
        "url_convocatorias": "https://www.eda.admin.ch/deza/en/home/partnerships-mandates.html",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "JICA",
        "sigla": "JICA",
        "url_convocatorias": "https://www.jica.go.jp/english/our_work/types_of_assistance/grant_aid/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "KOICA",
        "sigla": "KOICA",
        "url_convocatorias": "https://www.koica.go.kr/koica_en/3437/subview.do",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "CIDA / GAC",
        "sigla": "GAC",
        "url_convocatorias": "https://www.international.gc.ca/world-monde/funding-financement/index.aspx",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "AusAID / DFAT",
        "sigla": "DFAT",
        "url_convocatorias": "https://www.dfat.gov.au/development/who-we-work-with/grants",
        "cobertura_geografica": ["global", "Asia-Pacífico"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "AICS",
        "sigla": "AICS",
        "url_convocatorias": "https://www.aics.gov.it/en/home-eng/",
        "cobertura_geografica": ["global", "África"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "Enabel",
        "sigla": "ENABEL",
        "url_convocatorias": "https://www.enabel.be/calls-proposals/",
        "cobertura_geografica": ["global", "África"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "LuxDev",
        "sigla": "LUXDEV",
        "url_convocatorias": "https://luxdev.lu/en/activities/projects",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "NL Enterprise Agency / RVO",
        "sigla": "RVO",
        "url_convocatorias": "https://english.rvo.nl/subsidies-programmes",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "Irish Aid",
        "sigla": "IRISHAID",
        "url_convocatorias": "https://www.irishaid.ie/what-we-do/who-we-work-with/civil-society/",
        "cobertura_geografica": ["global", "África"],
        "tematicas_principales": [],
        "tipo_entidad": "bilateral",
    },
    {
        "nombre": "AECF",
        "sigla": "AECF",
        "url_convocatorias": "https://www.aecfafrica.org/approach/open-windows",
        "cobertura_geografica": ["África"],
        "tematicas_principales": [TematicaFinanciable.DESARROLLO_ECONOMICO],
        "tipo_entidad": "bilateral",
    },
    # ── 3.3 Fundaciones Privadas Internacionales ──
    {
        "nombre": "Bill & Melinda Gates Foundation",
        "sigla": "GATES",
        "url_convocatorias": "https://www.gatesfoundation.org/about/how-we-work/grants",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SALUD, TematicaFinanciable.EDUCACION, TematicaFinanciable.JUSTICIA_SOCIAL],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Ford Foundation",
        "sigla": "FORD",
        "url_convocatorias": "https://www.fordfoundation.org/work/our-grants/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.JUSTICIA_SOCIAL, TematicaFinanciable.DERECHOS_HUMANOS],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Open Society Foundations (Soros)",
        "sigla": "OSF",
        "url_convocatorias": "https://www.opensocietyfoundations.org/grants",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.DERECHOS_HUMANOS],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Rockefeller Foundation",
        "sigla": "ROCKEFELLER",
        "url_convocatorias": "https://www.rockefellerfoundation.org/grants/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.RESILIENCIA, TematicaFinanciable.ENERGIA, TematicaFinanciable.SALUD],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "MacArthur Foundation",
        "sigla": "MACARTHUR",
        "url_convocatorias": "https://www.macfound.org/programs/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.JUSTICIA_SOCIAL],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Hewlett Foundation",
        "sigla": "HEWLETT",
        "url_convocatorias": "https://hewlett.org/grants/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.EDUCACION, TematicaFinanciable.CAMBIO_CLIMATICO],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Wellcome Trust",
        "sigla": "WELLCOME",
        "url_convocatorias": "https://wellcome.org/grant-funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SALUD],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Bloomberg Philanthropies",
        "sigla": "BLOOMBERG",
        "url_convocatorias": "https://www.bloomberg.org/grants/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.SALUD],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "IKEA Foundation",
        "sigla": "IKEA",
        "url_convocatorias": "https://ikeafoundation.org/grants/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.DESARROLLO_ECONOMICO, TematicaFinanciable.MIGRACION],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Mastercard Foundation",
        "sigla": "MASTERCARD",
        "url_convocatorias": "https://mastercardfdn.org/",
        "cobertura_geografica": ["global", "África"],
        "tematicas_principales": [TematicaFinanciable.DESARROLLO_ECONOMICO],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Conrad N. Hilton Foundation",
        "sigla": "HILTON",
        "url_convocatorias": "https://www.hiltonfoundation.org/grants",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.WASH],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Skoll Foundation",
        "sigla": "SKOLL",
        "url_convocatorias": "https://skoll.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.ECONOMIA_SOCIAL],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Omidyar Network",
        "sigla": "OMIDYAR",
        "url_convocatorias": "https://omidyar.com/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.INCLUSION_DIGITAL, TematicaFinanciable.DERECHOS_HUMANOS],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Oak Foundation",
        "sigla": "OAK",
        "url_convocatorias": "https://oakfnd.org/programmes/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.DERECHOS_HUMANOS, TematicaFinanciable.INFANCIA, TematicaFinanciable.CAMBIO_CLIMATICO],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Aga Khan Foundation",
        "sigla": "AKF",
        "url_convocatorias": "https://www.akdn.org/our-agencies/aga-khan-foundation",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Kellogg Foundation",
        "sigla": "KELLOGG",
        "url_convocatorias": "https://www.wkkf.org/grants",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.INFANCIA],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Carnegie Corporation",
        "sigla": "CARNEGIE",
        "url_convocatorias": "https://www.carnegie.org/grants/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.EDUCACION, TematicaFinanciable.PAZ],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Packard Foundation",
        "sigla": "PACKARD",
        "url_convocatorias": "https://www.packard.org/grants-and-investments/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.BIODIVERSIDAD, TematicaFinanciable.SALUD],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Moore Foundation",
        "sigla": "MOORE",
        "url_convocatorias": "https://www.moore.org/grants",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.BIODIVERSIDAD],
        "tipo_entidad": "fundacion",
    },
    {
        "nombre": "Bezos Earth Fund",
        "sigla": "BEZOS",
        "url_convocatorias": "https://www.bezosearthfund.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.BIODIVERSIDAD],
        "tipo_entidad": "fundacion",
    },
    # ── 3.4 Redes y Mecanismos Especializados ──
    {
        "nombre": "EuropeAid Framework Partners",
        "sigla": "EU-FWC",
        "url_convocatorias": "https://webgate.ec.europa.eu/europeaid/fsd/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Devex Funding",
        "sigla": "DEVEX",
        "url_convocatorias": "https://www.devex.com/funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "red",
    },
    {
        "nombre": "FundsforNGOs",
        "sigla": "FFNGO",
        "url_convocatorias": "https://www2.fundsforngos.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [],
        "tipo_entidad": "red",
    },
    {
        "nombre": "DG ECHO (Ayuda Humanitaria EU)",
        "sigla": "ECHO",
        "url_convocatorias": "https://ec.europa.eu/echo/funding-evaluations/funding-humanitarian-aid_en",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.RESILIENCIA],
        "tipo_entidad": "red",
    },
    {
        "nombre": "START Network",
        "sigla": "START",
        "url_convocatorias": "https://startnetwork.org/funds",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.RESILIENCIA],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Adaptation Fund",
        "sigla": "AF",
        "url_convocatorias": "https://www.adaptation-fund.org/apply-funding/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Global Partnership for Education",
        "sigla": "GPE",
        "url_convocatorias": "https://www.globalpartnership.org/funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.EDUCACION],
        "tipo_entidad": "red",
    },
    {
        "nombre": "GAVI Alliance",
        "sigla": "GAVI",
        "url_convocatorias": "https://www.gavi.org/investing-gavi/funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SALUD],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Global Agriculture and Food Security",
        "sigla": "GAFSP",
        "url_convocatorias": "https://www.gafspfund.org/projects",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.SEGURIDAD_ALIMENTARIA],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Climate Investment Funds",
        "sigla": "CIF",
        "url_convocatorias": "https://www.cif.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO],
        "tipo_entidad": "red",
    },
    {
        "nombre": "International Climate Initiative (IKI)",
        "sigla": "IKI",
        "url_convocatorias": "https://www.international-climate-initiative.com/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.BIODIVERSIDAD],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Small Grants Programme (GEF/UNDP)",
        "sigla": "SGP",
        "url_convocatorias": "https://sgp.undp.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.CAMBIO_CLIMATICO, TematicaFinanciable.BIODIVERSIDAD],
        "tipo_entidad": "red",
    },
    {
        "nombre": "UN Peacebuilding Fund",
        "sigla": "PBF",
        "url_convocatorias": "https://www.un.org/peacebuilding/fund",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.PAZ],
        "tipo_entidad": "red",
    },
    {
        "nombre": "UNDEF (UN Democracy Fund)",
        "sigla": "UNDEF",
        "url_convocatorias": "https://www.un.org/democracyfund/apply-funding",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.DERECHOS_HUMANOS],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Spotlight Initiative",
        "sigla": "SPOTLIGHT",
        "url_convocatorias": "https://www.spotlightinitiative.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.GENERO],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Education Cannot Wait",
        "sigla": "ECW",
        "url_convocatorias": "https://www.educationcannotwait.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.EDUCACION],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Fondo Fiduciario EU para África",
        "sigla": "EUTF",
        "url_convocatorias": "https://trust-fund-for-africa.europa.eu/",
        "cobertura_geografica": ["África"],
        "tematicas_principales": [TematicaFinanciable.MIGRACION],
        "tipo_entidad": "red",
    },
    {
        "nombre": "ECHO (EU Civil Protection)",
        "sigla": "ECHO-CP",
        "url_convocatorias": "https://civil-protection-humanitarian-aid.ec.europa.eu/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.RESILIENCIA],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Global Fund for Children",
        "sigla": "GFC",
        "url_convocatorias": "https://globalfundforchildren.org/apply/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.INFANCIA],
        "tipo_entidad": "red",
    },
    {
        "nombre": "Hivos",
        "sigla": "HIVOS",
        "url_convocatorias": "https://hivos.org/",
        "cobertura_geografica": ["global"],
        "tematicas_principales": [TematicaFinanciable.DERECHOS_HUMANOS, TematicaFinanciable.CAMBIO_CLIMATICO],
        "tipo_entidad": "red",
    },
    # ── 3.5 Entidades Regionales ──
    {
        "nombre": "CAF (Banco de Desarrollo de América Latina)",
        "sigla": "CAF",
        "url_convocatorias": "https://www.caf.com/es/sobre-caf/que-hacemos/",
        "cobertura_geografica": ["LAC", "américa latina"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "BCIE (Banco Centroamericano)",
        "sigla": "BCIE",
        "url_convocatorias": "https://www.bcie.org/",
        "cobertura_geografica": ["centroamérica"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "Fonplata",
        "sigla": "FONPLATA",
        "url_convocatorias": "https://www.fonplata.org/",
        "cobertura_geografica": ["cuenca del plata", "argentina", "bolivia", "brasil", "paraguay", "uruguay"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "Unión Africana",
        "sigla": "UA",
        "url_convocatorias": "https://au.int/en/partnerships",
        "cobertura_geografica": ["África"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "ASEAN Foundation",
        "sigla": "ASEAN",
        "url_convocatorias": "https://www.aseanfoundation.org/",
        "cobertura_geografica": ["sudeste asiático"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "Secretaría General Iberoamericana (SEGIB)",
        "sigla": "SEGIB",
        "url_convocatorias": "https://www.segib.org/cooperacion-iberoamericana/",
        "cobertura_geografica": ["iberoamérica", "LAC", "américa latina", "españa", "portugal"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "AECF (Africa Enterprise Challenge Fund)",
        "sigla": "AECF-R",
        "url_convocatorias": "https://www.aecfafrica.org/",
        "cobertura_geografica": ["África"],
        "tematicas_principales": [TematicaFinanciable.DESARROLLO_ECONOMICO],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "Caribbean Development Bank",
        "sigla": "CDB",
        "url_convocatorias": "https://www.caribank.org/",
        "cobertura_geografica": ["caribe"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "Pacific Community (SPC)",
        "sigla": "SPC",
        "url_convocatorias": "https://www.spc.int/",
        "cobertura_geografica": ["pacífico"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
    {
        "nombre": "EBRD (European Bank for Reconstruction)",
        "sigla": "EBRD",
        "url_convocatorias": "https://www.ebrd.com/",
        "cobertura_geografica": ["europa del este", "asia central"],
        "tematicas_principales": [],
        "tipo_entidad": "regional",
    },
]


# ─────────────────────────────────────────────
# KEYWORDS POR TEMÁTICA FINANCIABLE
# ─────────────────────────────────────────────

TEMATICA_KEYWORDS = {
    TematicaFinanciable.DERECHOS_HUMANOS: [
        "democracia", "transparencia", "anticorrupción", "justicia",
        "derechos civiles", "participación ciudadana", "rendición de cuentas",
        "sociedad civil", "gobernanza", "estado de derecho", "libertad de prensa",
    ],
    TematicaFinanciable.GENERO: [
        "género", "mujer", "feminismo", "violencia de género",
        "empoderamiento", "brecha salarial", "participación política",
        "salud reproductiva", "masculinidades", "igualdad",
    ],
    TematicaFinanciable.CAMBIO_CLIMATICO: [
        "clima", "emisiones", "carbono", "deforestación", "contaminación",
        "reciclaje", "economía circular", "NDC", "Acuerdo de París",
        "transición energética", "huella ecológica",
    ],
    TematicaFinanciable.SEGURIDAD_ALIMENTARIA: [
        "hambre", "alimentación", "nutrición", "malnutrición", "desnutrición",
        "seguridad alimentaria", "cadena alimentaria", "hambruna",
        "soberanía alimentaria", "bancos de alimentos",
    ],
    TematicaFinanciable.WASH: [
        "agua", "saneamiento", "higiene", "letrina", "potabilización",
        "alcantarillado", "recurso hídrico", "cuenca", "lavado de manos", "WASH",
    ],
    TematicaFinanciable.SALUD: [
        "salud", "hospital", "enfermedad", "vacunación", "salud mental",
        "epidemia", "maternal", "infantil", "VIH", "tuberculosis", "malaria",
        "sistema sanitario", "cobertura universal",
    ],
    TematicaFinanciable.EDUCACION: [
        "educación", "escuela", "formación", "alfabetización", "capacitación",
        "docente", "currículo", "TVET", "educación técnica", "beca",
        "aprendizaje", "competencias",
    ],
    TematicaFinanciable.INFANCIA: [
        "niño", "infancia", "juventud", "protección infantil", "trabajo infantil",
        "explotación", "primera infancia", "adolescente", "huérfano",
        "justicia juvenil",
    ],
    TematicaFinanciable.MIGRACION: [
        "migración", "refugiado", "desplazado", "asilo", "trata", "frontera",
        "integración", "diáspora", "remesas", "migración climática",
        "retorno voluntario",
    ],
    TematicaFinanciable.DESARROLLO_ECONOMICO: [
        "empleo", "emprendimiento", "PYME", "microcrédito", "inclusión financiera",
        "mercado laboral", "productividad", "innovación", "economía local",
        "empleo juvenil",
    ],
    TematicaFinanciable.AGRICULTURA: [
        "agricultura", "rural", "campesino", "agroecología", "riego", "cosecha",
        "semilla", "ganadería", "cadena de valor agrícola", "cooperativa agrícola",
        "tierra",
    ],
    TematicaFinanciable.ENERGIA: [
        "energía", "solar", "eólica", "electrificación", "cocina mejorada",
        "mini-red", "biomasa", "eficiencia energética", "acceso energético",
    ],
    TematicaFinanciable.RESILIENCIA: [
        "desastre", "inundación", "sequía", "terremoto", "resiliencia",
        "alerta temprana", "gestión de riesgos", "reconstrucción", "emergencia",
        "preparación",
    ],
    TematicaFinanciable.PAZ: [
        "paz", "conflicto", "reconciliación", "mediación", "desarme",
        "violencia", "seguridad", "justicia transicional", "posconflicto",
        "diálogo",
    ],
    TematicaFinanciable.INCLUSION_DIGITAL: [
        "digital", "tecnología", "internet", "conectividad", "datos",
        "innovación", "brecha digital", "e-gobierno", "TIC",
        "inteligencia artificial", "software",
    ],
    TematicaFinanciable.ECONOMIA_SOCIAL: [
        "cooperativa", "economía social", "comercio justo", "empresa social",
        "solidario", "impacto social", "microfinanzas", "economía circular",
    ],
    TematicaFinanciable.CULTURA: [
        "cultura", "patrimonio", "arte", "indígena", "intercultural", "lengua",
        "museo", "tradición", "identidad cultural", "diversidad",
    ],
    TematicaFinanciable.INFRAESTRUCTURA: [
        "ciudad", "urbano", "vivienda", "transporte", "residuos",
        "infraestructura", "planificación", "espacio público", "asentamiento",
        "barrio",
    ],
    TematicaFinanciable.BIODIVERSIDAD: [
        "biodiversidad", "conservación", "ecosistema", "especie", "bosque",
        "manglar", "coral", "área protegida", "fauna", "flora", "restauración",
    ],
    TematicaFinanciable.JUSTICIA_SOCIAL: [
        "pobreza", "desigualdad", "protección social", "vulnerabilidad",
        "exclusión", "transferencia", "subsidio", "pobreza extrema",
        "redistribución",
    ],
}


# ─────────────────────────────────────────────
# RELACIONES ENTRE TEMÁTICAS (match parcial 0.5)
# ─────────────────────────────────────────────

TEMATICA_RELACIONES = {
    "cambio_climatico_ambiente": ["biodiversidad_conservacion", "energia_renovable"],
    "seguridad_alimentaria": ["agricultura_sostenible"],
    "salud_bienestar": ["agua_saneamiento_higiene"],
    "igualdad_genero": ["justicia_social_pobreza"],
    "proteccion_infancia_juventud": ["educacion_formacion"],
    "migracion_refugiados": ["paz_seguridad_conflictos"],
    "desarrollo_economico_empleo": ["economia_social_solidaria"],
}


# ─────────────────────────────────────────────
# MAPA DE REGIONES Y PAÍSES
# ─────────────────────────────────────────────

REGION_PAIS_MAP = {
    "LAC": [
        "argentina", "bolivia", "brasil", "chile", "colombia", "costa rica",
        "cuba", "ecuador", "el salvador", "guatemala", "haití", "honduras",
        "jamaica", "méxico", "nicaragua", "panamá", "paraguay", "perú",
        "república dominicana", "trinidad y tobago", "uruguay", "venezuela",
    ],
    "SSA": [
        "etiopía", "kenia", "nigeria", "senegal", "ghana", "tanzania",
        "mozambique", "sudáfrica", "uganda", "ruanda", "mali", "niger",
        "burkina faso", "camerún", "congo", "madagascar",
    ],
    "MENA": [
        "egipto", "marruecos", "túnez", "jordania", "líbano", "irak",
        "palestina", "yemen", "libia", "argelia",
    ],
    "SA": [
        "india", "bangladesh", "nepal", "sri lanka", "pakistán", "afganistán",
        "bután", "maldivas",
    ],
    "SEA": [
        "indonesia", "filipinas", "vietnam", "tailandia", "myanmar",
        "camboya", "laos", "malasia", "timor-leste",
    ],
    "ECA": [
        "ucrania", "georgia", "moldavia", "armenia", "azerbaiyán",
        "uzbekistán", "kirguistán", "tayikistán", "kazajistán", "turkmenistán",
        "albania", "kosovo", "serbia", "bosnia",
    ],
    "Pacific": [
        "fiji", "papúa nueva guinea", "samoa", "tonga", "vanuatu",
        "islas salomón", "kiribati", "micronesia",
    ],
}


# ─────────────────────────────────────────────
# EQUIVALENCIAS DE TIPO DE ORGANIZACIÓN
# ─────────────────────────────────────────────

TIPO_ORG_EQUIVALENCIAS = {
    "ong": [
        "ngo", "cso", "civil society", "non-governmental", "nonprofit",
        "non-profit", "organización no gubernamental", "sociedad civil",
    ],
    "universidad": [
        "academic institution", "university", "research",
        "research institution", "higher education", "academia",
    ],
    "gobierno_local": [
        "local authority", "municipality", "subnational",
        "gobierno local", "municipalidad", "gobierno subnacional",
    ],
    "empresa_social": [
        "social enterprise", "b-corp", "empresa social",
        "impact enterprise",
    ],
    "consorcio": [
        "consortium", "partnership", "consorcio", "alianza",
    ],
}


# ─────────────────────────────────────────────
# RATE LIMITS POR TIPO DE SITIO (segundos)
# ─────────────────────────────────────────────

RATE_LIMITS = {
    "api": 0.5,
    "gobierno": 2.0,
    "ong": 1.0,
    "agregador": 3.0,
    "default": 1.0,
}


# ─────────────────────────────────────────────
# HEADERS HTTP PARA ESCANEO WEB
# ─────────────────────────────────────────────

HTTP_HEADERS = {
    "User-Agent": "FormuladorV4-Bot/1.0 (research; funding-search)",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en,es,fr",
}
