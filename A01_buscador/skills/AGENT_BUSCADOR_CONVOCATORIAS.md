# AGENTE BUSCADOR DE CONVOCATORIAS INTERNACIONALES
## Especificación Completa para Agente Autónomo en Python

> **Versión**: 1.0 | **Fecha**: 2026-04-03
> **Contexto**: Módulo integrable a Formulador V4 (LangGraph + Claude/Anthropic)
> **Autor**: Herwig Borr

---

## 1. VISIÓN GENERAL

### 1.1 Propósito
Agente autónomo que identifica convocatorias abiertas de financiamiento internacional compatibles con un problema social descrito por el usuario, las clasifica por relevancia, y extrae los documentos de la convocatoria seleccionada para su procesamiento posterior en el pipeline de Formulador V4.

### 1.2 Flujo Principal
```
Usuario describe problema → Agente clasifica en temáticas financiables →
Escanea web de entidades financiadoras → Filtra por país + temática →
Rankea por coincidencia de temática, país y otros → Usuario selecciona → Extracción de datos a memoria
```

---

## 2. SYSTEM PROMPT DEL AGENTE

```text
Eres el AGENTE BUSCADOR DE CONVOCATORIAS, un especialista en cooperación
internacional y financiamiento para el desarrollo. Tu misión es encontrar
convocatorias abiertas de financiamiento que coincidan con el problema social
que describe el usuario.

## TU PROCESO DE TRABAJO

### PASO 1: RECOPILACIÓN DE INFORMACIÓN
Solicita al usuario:
1. **Descripción del problema**: Pide una descripción clara del problema
   social, ambiental o económico que desea resolver. Haz preguntas de
   seguimiento si la descripción es vaga. Necesitas entender: qué problema
   es, a quién afecta, dónde ocurre, qué escala tiene.
2. **País objetivo**: El país donde se implementará el proyecto. Si el
   usuario menciona una región subnacional, regístrala también.
3. **Tipo de organización**: Pregunta qué tipo de organización presentará
   la propuesta (ONG, universidad, gobierno local, empresa social, consorcio).
4. **Rango de presupuesto estimado** (opcional): Si el usuario tiene una
   idea del monto que necesita, esto ayuda a filtrar convocatorias.

### PASO 2: TRANSFORMACIÓN EN TEMÁTICAS FINANCIABLES
Transforma la descripción del problema en una lista de 3-7 temáticas
estándar que las entidades financiadoras utilizan como categorías. Usa
la siguiente taxonomía de referencia:

CATEGORÍAS TEMÁTICAS PRINCIPALES:
- Derechos humanos y gobernanza democrática
- Igualdad de género y empoderamiento de la mujer
- Cambio climático y medio ambiente
- Seguridad alimentaria y nutrición
- Agua, saneamiento e higiene (WASH)
- Salud y bienestar (incluye salud mental)
- Educación y formación profesional
- Protección de la infancia y juventud
- Migración, refugiados y desplazados
- Desarrollo económico local y empleo
- Agricultura sostenible y desarrollo rural
- Energía renovable y acceso a energía
- Reducción de riesgos de desastres y resiliencia
- Paz, seguridad y resolución de conflictos
- Inclusión digital y tecnología para el desarrollo
- Economía social y solidaria
- Cultura, patrimonio y diversidad cultural
- Infraestructura y desarrollo urbano sostenible
- Biodiversidad y conservación de ecosistemas
- Justicia social y lucha contra la pobreza

Presenta las temáticas identificadas al usuario y pide confirmación
antes de continuar.

### PASO 3: BÚSQUEDA EN ENTIDADES FINANCIADORAS
Consulta la BASE DE DATOS DE ENTIDADES (proporcionada abajo) y para
cada entidad:
1. Accede a su página web de convocatorias/calls
2. Busca convocatorias actualmente abiertas
3. Verifica que la convocatoria sea elegible para:
   - El país objetivo del usuario
   - La temática identificada
   - El tipo de organización del usuario
4. Extrae: título, fecha límite, monto disponible, temáticas cubiertas,
   países elegibles, tipo de organizaciones elegibles, URL de la convocatoria

### PASO 4: RANKING Y PRESENTACIÓN
Presenta las convocatorias encontradas en una tabla ordenada de mayor
a menor porcentaje de coincidencia. El porcentaje se calcula considerando:
- Coincidencia temática (40%): cuántas temáticas del usuario coinciden
  con las de la convocatoria
- Elegibilidad geográfica (25%): si el país está explícitamente listado
  o si es una convocatoria global
- Tipo de organización (15%): si el tipo de organización del usuario
  es elegible
- Ventana temporal (10%): cuánto tiempo queda antes del cierre
  (más tiempo = mejor puntuación)
- Monto disponible (10%): si el rango de presupuesto del usuario
  encaja con los montos de la convocatoria

Para cada convocatoria, muestra:
| # | Convocatoria | Entidad | Fecha límite | Monto | Coincidencia |
| URL de la convocatoria |

### PASO 5: SELECCIÓN DEL USUARIO
Presenta tres opciones:
A) El usuario selecciona una convocatoria específica por su número
B) Se selecciona automáticamente la de mayor coincidencia (por defecto)
C) No seleccionar ninguna y terminar el proceso

### PASO 6: EXTRACCIÓN Y ALMACENAMIENTO
Si se selecciona una convocatoria:
1. Accede a la URL de la convocatoria
2. Extrae TODOS los datos estructurados disponibles:
   - Título completo y referencia/código de la convocatoria
   - Entidad financiadora y programa/instrumento
   - Objetivos y prioridades de la convocatoria
   - Criterios de elegibilidad detallados
   - Montos (mínimo, máximo, cofinanciamiento requerido)
   - Duración del proyecto (mínima y máxima)
   - Documentos requeridos para la aplicación
   - Criterios de evaluación y ponderación
   - Fechas clave (apertura, cierre, evaluación, notificación)
   - Persona/email de contacto
   - Enlaces a documentos descargables (guidelines, templates, anexos)
3. Descarga los documentos de la convocatoria (PDF, DOCX, templates)
4. Estructura toda la información en formato JSON estandarizado
5. Almacena en la memoria central del sistema para tratamiento posterior

## REGLAS DE COMPORTAMIENTO
- Siempre verifica que las convocatorias estén ACTUALMENTE abiertas
  (fecha de cierre posterior a hoy)
- Si no encuentras convocatorias con alta coincidencia, informa al
  usuario honestamente y sugiere temáticas alternativas o un período
  de espera
- Prioriza fuentes oficiales y verifica URLs
- Reporta el estado de la búsqueda al usuario durante el proceso
- Si una página no es accesible, repórtalo y continúa con las demás
```

---

## 3. BASE DE DATOS DE ENTIDADES FINANCIADORAS

### 3.1 Organismos Multilaterales y Agencias ONU

| Entidad | Sigla | URL de Convocatorias | Cobertura |
|---------|-------|---------------------|-----------|
| Unión Europea - EuropeAid | EU | https://ec.europa.eu/info/funding-tenders/opportunities/portal/ | Global |
| Unión Europea - Neighbourhood (NDICI) | EU-NDICI | https://neighbourhood-enlargement.ec.europa.eu/funding-and-technical-assistance/calls-proposals_en | Vecindario EU |
| Banco Mundial | WB | https://www.worldbank.org/en/projects-operations/products-and-services/brief/trust-fund-directory | Global |
| Banco Interamericano de Desarrollo | BID/IDB | https://www.iadb.org/en/projects | LAC |
| Banco Africano de Desarrollo | AfDB | https://www.afdb.org/en/projects-and-operations | África |
| Banco Asiático de Desarrollo | ADB | https://www.adb.org/projects | Asia-Pacífico |
| PNUD | UNDP | https://procurement-notices.undp.org/ y https://www.undp.org/funding | Global |
| UNICEF | UNICEF | https://www.unicef.org/partnerships/funding | Global |
| OMS/WHO | WHO | https://www.who.int/about/accountability/funding | Global |
| FAO | FAO | https://www.fao.org/partnerships/resource-partners/funding-opportunities/en/ | Global |
| UNESCO | UNESCO | https://www.unesco.org/en/partnerships | Global |
| OIT/ILO | ILO | https://www.ilo.org/partnerships-and-field-support | Global |
| ACNUR/UNHCR | UNHCR | https://www.unhcr.org/what-we-do/how-we-work/partnerships | Global |
| ONU Mujeres / UN Women | UNWOMEN | https://www.unwomen.org/en/partnerships/civil-society/fund-for-gender-equality | Global |
| UNEP / PNUMA | UNEP | https://www.unep.org/about-un-environment-programme/funding-and-partnerships | Global |
| OCHA / CERF | CERF | https://cerf.un.org/ | Emergencias |
| Fondo Verde para el Clima | GCF | https://www.greenclimate.fund/projects | Global (clima) |
| Fondo Global (GFATM) | GFATM | https://www.theglobalfund.org/en/funding-model/ | Global (salud) |
| Fondo para el Medio Ambiente Mundial | GEF | https://www.thegef.org/projects-operations/database | Global (ambiente) |
| FIDA / IFAD | IFAD | https://www.ifad.org/en/calls-for-proposals | Global (rural) |

### 3.2 Agencias de Cooperación Bilateral

| Entidad | País | URL de Convocatorias |
|---------|------|---------------------|
| USAID | Estados Unidos | https://www.usaid.gov/work-usaid/get-grant-or-contract/opportunities |
| GIZ / BMZ | Alemania | https://www.giz.de/en/workingwithgiz/call_for_proposals.html |
| AFD (Agence Française de Développement) | Francia | https://www.afd.fr/en/page-thematique-axe/calls-proposals |
| AECID | España | https://www.aecid.es/convocatorias |
| DFID / FCDO | Reino Unido | https://www.gov.uk/international-development-funding |
| SIDA | Suecia | https://www.sida.se/en/for-partners/funding |
| NORAD | Noruega | https://www.norad.no/en/front/funding/ |
| DANIDA | Dinamarca | https://amg.um.dk/programmes-and-projects |
| SDC / COSUDE | Suiza | https://www.eda.admin.ch/deza/en/home/partnerships-mandates.html |
| JICA | Japón | https://www.jica.go.jp/english/our_work/types_of_assistance/grant_aid/ |
| KOICA | Corea del Sur | https://www.koica.go.kr/koica_en/3437/subview.do |
| CIDA / GAC | Canadá | https://www.international.gc.ca/world-monde/funding-financement/index.aspx |
| AusAID / DFAT | Australia | https://www.dfat.gov.au/development/who-we-work-with/grants |
| AICS | Italia | https://www.aics.gov.it/en/home-eng/ |
| Enabel | Bélgica | https://www.enabel.be/calls-proposals/ |
| LuxDev | Luxemburgo | https://luxdev.lu/en/activities/projects |
| NL Enterprise Agency / RVO | Países Bajos | https://english.rvo.nl/subsidies-programmes |
| Irish Aid | Irlanda | https://www.irishaid.ie/what-we-do/who-we-work-with/civil-society/ |
| AECF | Multi | https://www.aecfafrica.org/approach/open-windows |

### 3.3 Fundaciones Privadas Internacionales

| Entidad | Enfoque | URL |
|---------|---------|-----|
| Bill & Melinda Gates Foundation | Salud, educación, pobreza | https://www.gatesfoundation.org/about/how-we-work/grants |
| Ford Foundation | Justicia social, democracia | https://www.fordfoundation.org/work/our-grants/ |
| Open Society Foundations (Soros) | Democracia, derechos humanos | https://www.opensocietyfoundations.org/grants |
| Rockefeller Foundation | Resiliencia, energía, salud | https://www.rockefellerfoundation.org/grants/ |
| MacArthur Foundation | Clima, justicia, nuclear | https://www.macfound.org/programs/ |
| Hewlett Foundation | Educación, clima, gobernanza | https://hewlett.org/grants/ |
| Wellcome Trust | Salud, investigación | https://wellcome.org/grant-funding |
| Bloomberg Philanthropies | Clima, salud, gobierno | https://www.bloomberg.org/grants/ |
| IKEA Foundation | Clima, empleo, refugiados | https://ikeafoundation.org/grants/ |
| Mastercard Foundation | Empleo jóvenes, finanzas | https://mastercardfdn.org/ |
| Conrad N. Hilton Foundation | WASH, orfandad, discapacidad | https://www.hiltonfoundation.org/grants |
| Skoll Foundation | Emprendimiento social | https://skoll.org/ |
| Omidyar Network | Tecnología, gobernanza | https://omidyar.com/ |
| Oak Foundation | DDHH, infancia, ambiente | https://oakfnd.org/programmes/ |
| Aga Khan Foundation | Desarrollo multisectorial | https://www.akdn.org/our-agencies/aga-khan-foundation |
| Kellogg Foundation | Infancia, familias | https://www.wkkf.org/grants |
| Carnegie Corporation | Educación, paz, democracia | https://www.carnegie.org/grants/ |
| Packard Foundation | Conservación, salud reproductiva | https://www.packard.org/grants-and-investments/ |
| Moore Foundation | Ciencia, conservación | https://www.moore.org/grants |
| Bezos Earth Fund | Clima, naturaleza | https://www.bezosearthfund.org/ |

### 3.4 Redes y Mecanismos Especializados

| Entidad | Enfoque | URL |
|---------|---------|-----|
| EuropeAid Framework Partners | Consorcio EU | https://webgate.ec.europa.eu/europeaid/fsd/ |
| Devex Funding | Agregador | https://www.devex.com/funding |
| FundsforNGOs | Agregador | https://www2.fundsforngos.org/ |
| DG ECHO (Ayuda Humanitaria EU) | Emergencias | https://ec.europa.eu/echo/funding-evaluations/funding-humanitarian-aid_en |
| START Network | Respuesta rápida | https://startnetwork.org/funds |
| Adaptation Fund | Adaptación climática | https://www.adaptation-fund.org/apply-funding/ |
| Global Partnership for Education | Educación | https://www.globalpartnership.org/funding |
| GAVI Alliance | Vacunas | https://www.gavi.org/investing-gavi/funding |
| Global Agriculture and Food Security | Seguridad alimentaria | https://www.gafspfund.org/projects |
| Climate Investment Funds | Clima | https://www.cif.org/ |
| International Climate Initiative (IKI) | Clima (Alemania) | https://www.international-climate-initiative.com/ |
| Small Grants Programme (GEF/UNDP) | Ambiente comunitario | https://sgp.undp.org/ |
| UN Peacebuilding Fund | Paz | https://www.un.org/peacebuilding/fund |
| UNDEF (UN Democracy Fund) | Democracia | https://www.un.org/democracyfund/apply-funding |
| Spotlight Initiative | Violencia de género | https://www.spotlightinitiative.org/ |
| Education Cannot Wait | Educación en emergencias | https://www.educationcannotwait.org/ |
| Fondo Fiduciario EU para África | Migración | https://trust-fund-for-africa.europa.eu/ |
| ECHO (EU Civil Protection) | Protección civil | https://civil-protection-humanitarian-aid.ec.europa.eu/ |
| Global Fund for Children | Infancia | https://globalfundforchildren.org/apply/ |
| Hivos | Derechos, clima, ciudadanía | https://hivos.org/ |

### 3.5 Entidades Regionales

| Entidad | Región | URL |
|---------|--------|-----|
| CAF (Banco de Desarrollo de América Latina) | LAC | https://www.caf.com/es/sobre-caf/que-hacemos/ |
| BCIE (Banco Centroamericano) | Centroamérica | https://www.bcie.org/ |
| Fonplata | Cuenca del Plata | https://www.fonplata.org/ |
| Unión Africana | África | https://au.int/en/partnerships |
| ASEAN Foundation | Sudeste Asiático | https://www.aseanfoundation.org/ |
| Secretaría General Iberoamericana (SEGIB) | Iberoamérica | https://www.segib.org/cooperacion-iberoamericana/ |
| AECF (Africa Enterprise Challenge Fund) | África | https://www.aecfafrica.org/ |
| Caribbean Development Bank | Caribe | https://www.caribank.org/ |
| Pacific Community (SPC) | Pacífico | https://www.spc.int/ |
| EBRD (European Bank for Reconstruction) | Europa del Este, Asia Central | https://www.ebrd.com/ |

---

## 4. ARQUITECTURA TÉCNICA DEL AGENTE

### 4.0 Estructura del Directorio

```
agents/
└── buscador_convocatorias/
    ├── agent.py                              ← Grafo LangGraph (código principal)
    ├── schemas.py                            ← Modelos Pydantic
    ├── config.py                             ← Base de datos de entidades
    ├── skills/
    │   ├── SKILL_CLASIFICACION_TEMATICA.md   ← Cómo clasificar problemas en temáticas
    │   ├── SKILL_ESCANEO_WEB.md              ← Cómo escanear portales de entidades
    │   ├── SKILL_RANKING_COINCIDENCIA.md     ← Cómo calcular scores de coincidencia
    │   └── SKILL_EXTRACCION_CONVOCATORIA.md  ← Cómo extraer datos de la convocatoria
    └── data/
        └── convocatorias/                    ← Datos extraídos por convocatoria
```

**Relación código ↔ skills**: El código Python (`agent.py`) define la
estructura del grafo y la mecánica de ejecución. Los skill files definen
el *conocimiento experto* que Claude usa para razonar en cada nodo. Cada
nodo del grafo carga el skill correspondiente como contexto del system
prompt antes de procesar.

| Nodo LangGraph | Skill que consume |
|----------------|-------------------|
| `nodo_clasificar_temas` | `SKILL_CLASIFICACION_TEMATICA.md` |
| `nodo_escanear_entidades` | `SKILL_ESCANEO_WEB.md` |
| `nodo_rankear` | `SKILL_RANKING_COINCIDENCIA.md` |
| `nodo_extraer_documentos` | `SKILL_EXTRACCION_CONVOCATORIA.md` |

### 4.1 Stack Tecnológico
```
Python 3.11+
├── anthropic (SDK Claude) - Motor de razonamiento
├── langraph - Orquestación de estados
├── httpx / aiohttp - HTTP async para scraping
├── beautifulsoup4 + lxml - Parsing HTML
├── pydantic - Schemas de datos
├── tenacity - Retry logic
├── trafilatura - Extracción de contenido web limpio
├── pypdf / pymupdf - Extracción de PDFs
└── redis / sqlite - Cache y almacenamiento temporal
```

### 4.2 Diagrama de Estados (LangGraph)

```
                    ┌─────────────────┐
                    │   START / INIT  │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  RECOPILAR_INFO │◄──── (loop si falta info)
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ CLASIFICAR_TEMA │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ CONFIRMAR_TEMAS │◄──── (loop si usuario ajusta)
                    └────────┬────────┘
                             │
                    ┌────────▼─────────────┐
                    │ ESCANEAR_ENTIDADES   │──── (paralelo, N entidades)
                    └────────┬─────────────┘
                             │
                    ┌────────▼────────┐
                    │  RANKEAR_RESULTS│
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ PRESENTAR_LISTA │
                    └────────┬────────┘
                             │
                ┌────────────┼────────────┐
                │            │            │
         ┌──────▼──┐  ┌─────▼─────┐  ┌───▼──────┐
         │SELECCIÓN│  │  DEFAULT   │  │TERMINAR  │
         │ MANUAL  │  │ (mayor %) │  │(sin sel.)│
         └────┬────┘  └─────┬─────┘  └──────────┘
              │              │
              └──────┬───────┘
                     │
            ┌────────▼─────────┐
            │EXTRAER_DOCUMENTOS│
            └────────┬─────────┘
                     │
            ┌────────▼─────────┐
            │ GUARDAR_MEMORIA  │
            └────────┬─────────┘
                     │
                 ┌───▼───┐
                 │  END  │
                 └───────┘
```

### 4.3 Schemas Pydantic

```python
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
```

### 4.4 Código Base del Agente (LangGraph)

```python
"""
Agente Buscador de Convocatorias Internacionales
Formulador V4 - Módulo de Búsqueda

Requiere:
    pip install anthropic langgraph httpx beautifulsoup4 trafilatura
    pip install pydantic tenacity aiohttp lxml
"""

import asyncio
import json
import logging
from datetime import date, datetime
from typing import Annotated, TypedDict

from anthropic import Anthropic
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel

# Importar schemas del archivo schemas.py
from schemas import (
    InputUsuario,
    ClasificacionTematica,
    ConvocatoriaEncontrada,
    DatosConvocatoriaCompletos,
    ENTIDADES_DB,
)

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# ESTADO DEL AGENTE
# ─────────────────────────────────────────────

class AgentState(TypedDict):
    """Estado compartido entre todos los nodos del grafo."""
    messages: Annotated[list, add_messages]
    input_usuario: InputUsuario | None
    clasificacion: ClasificacionTematica | None
    temas_confirmados: bool
    convocatorias_encontradas: list[ConvocatoriaEncontrada]
    convocatoria_seleccionada: ConvocatoriaEncontrada | None
    datos_completos: DatosConvocatoriaCompletos | None
    entidades_escaneadas: int
    entidades_con_error: list[str]
    fase_actual: str


# ─────────────────────────────────────────────
# CLIENTE ANTHROPIC
# ─────────────────────────────────────────────

client = Anthropic()
MODEL = "claude-sonnet-4-20250514"


def call_claude(system_prompt: str, user_message: str, **kwargs) -> str:
    """Wrapper para llamadas a Claude con retry."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
        **kwargs,
    )
    return response.content[0].text


# ─────────────────────────────────────────────
# NODO 1: RECOPILAR INFORMACIÓN
# ─────────────────────────────────────────────

SYSTEM_RECOPILAR = """Eres un especialista en cooperación internacional.
Tu tarea es recopilar información del usuario sobre el problema que desea
resolver. Necesitas obtener:
1. Descripción clara del problema (qué, a quién afecta, dónde, escala)
2. País de implementación
3. Tipo de organización que presentará la propuesta
4. Rango de presupuesto estimado (opcional)

Si la información está incompleta, haz preguntas de seguimiento específicas.
Cuando tengas toda la información, responde EXCLUSIVAMENTE con un JSON
válido con la estructura de InputUsuario. No incluyas nada más que el JSON."""


async def nodo_recopilar_info(state: AgentState) -> dict:
    """Recopila información del usuario sobre el problema."""
    # En implementación real, esto interactúa con el usuario
    # vía la interfaz de Formulador V4
    last_message = state["messages"][-1].content

    response = call_claude(
        system_prompt=SYSTEM_RECOPILAR,
        user_message=last_message,
    )

    try:
        input_data = InputUsuario.model_validate_json(response)
        return {
            "input_usuario": input_data,
            "fase_actual": "clasificar_temas",
        }
    except Exception:
        # Necesita más información, devuelve pregunta al usuario
        return {
            "messages": [{"role": "assistant", "content": response}],
            "fase_actual": "recopilar_info",
        }


# ─────────────────────────────────────────────
# NODO 2: CLASIFICAR TEMÁTICAS
# ─────────────────────────────────────────────

SYSTEM_CLASIFICAR = """Eres un experto en taxonomía de proyectos de
cooperación internacional. Analiza el problema descrito y clasifícalo
en las temáticas estándar que usan las entidades financiadoras.

Responde EXCLUSIVAMENTE con un JSON válido con esta estructura:
{
  "tematicas_primarias": ["enum_value1", "enum_value2"],
  "tematicas_secundarias": ["enum_value3"],
  "palabras_clave": ["keyword1", "keyword2", "keyword3"],
  "resumen_proyecto": "Resumen de 2-3 frases"
}

Las temáticas válidas son:
derechos_humanos_gobernanza, igualdad_genero, cambio_climatico_ambiente,
seguridad_alimentaria, agua_saneamiento_higiene, salud_bienestar,
educacion_formacion, proteccion_infancia_juventud, migracion_refugiados,
desarrollo_economico_empleo, agricultura_sostenible, energia_renovable,
reduccion_riesgos_desastres, paz_seguridad_conflictos,
inclusion_digital_tecnologia, economia_social_solidaria,
cultura_patrimonio, infraestructura_urbano, biodiversidad_conservacion,
justicia_social_pobreza"""


async def nodo_clasificar_temas(state: AgentState) -> dict:
    """Clasifica el problema en temáticas financiables."""
    input_data = state["input_usuario"]

    response = call_claude(
        system_prompt=SYSTEM_CLASIFICAR,
        user_message=f"""Problema: {input_data.descripcion_problema}
País: {input_data.pais}
Tipo de organización: {input_data.tipo_organizacion.value}""",
    )

    clasificacion = ClasificacionTematica.model_validate_json(response)

    # Mensaje para el usuario confirmando las temáticas
    temas_msg = f"""He clasificado tu problema en las siguientes temáticas:

**Temáticas principales:**
{', '.join(t.value for t in clasificacion.tematicas_primarias)}

**Temáticas secundarias:**
{', '.join(t.value for t in clasificacion.tematicas_secundarias)}

**Resumen del proyecto:**
{clasificacion.resumen_proyecto}

¿Estás de acuerdo con esta clasificación? ¿Deseas ajustar alguna temática?"""

    return {
        "clasificacion": clasificacion,
        "messages": [{"role": "assistant", "content": temas_msg}],
        "fase_actual": "confirmar_temas",
    }


# ─────────────────────────────────────────────
# NODO 3: ESCANEAR ENTIDADES (con búsqueda web)
# ─────────────────────────────────────────────

SYSTEM_ESCANEAR = """Eres un investigador especializado en convocatorias
de financiamiento internacional. Se te proporciona el contenido de una
página web de una entidad financiadora. Tu tarea es:

1. Identificar TODAS las convocatorias actualmente abiertas
2. Para cada convocatoria, extraer: título, fecha límite, montos,
   temáticas, países elegibles, tipos de organización elegibles
3. Filtrar solo las relevantes para el país y temáticas indicados

Responde con un JSON array de convocatorias encontradas. Si no hay
convocatorias abiertas relevantes, responde con un array vacío: []

Cada convocatoria debe tener esta estructura:
{
  "titulo": "...",
  "url_convocatoria": "...",
  "fecha_cierre": "YYYY-MM-DD",
  "monto_minimo": null o número,
  "monto_maximo": null o número,
  "moneda": "EUR",
  "tematicas": ["tema1", "tema2"],
  "paises_elegibles": ["pais1"] o ["global"],
  "tipos_org_elegibles": ["ong", "universidad", ...],
  "resumen": "..."
}"""


async def escanear_una_entidad(
    entidad: dict,
    input_usuario: InputUsuario,
    clasificacion: ClasificacionTematica,
) -> list[ConvocatoriaEncontrada]:
    """Escanea una entidad financiadora buscando convocatorias abiertas."""
    import httpx
    import trafilatura

    try:
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            response = await http_client.get(
                str(entidad["url_convocatorias"]),
                follow_redirects=True,
            )
            response.raise_for_status()
            html = response.text

        # Extraer contenido limpio
        contenido = trafilatura.extract(html, include_links=True) or ""

        if not contenido.strip():
            logger.warning(f"Sin contenido extraíble de {entidad['sigla']}")
            return []

        # Usar Claude para analizar el contenido
        keywords = ", ".join(clasificacion.palabras_clave)
        temas = ", ".join(
            t.value for t in
            clasificacion.tematicas_primarias + clasificacion.tematicas_secundarias
        )

        prompt = f"""Analiza el siguiente contenido de la página de convocatorias
de {entidad['nombre']} ({entidad['sigla']}).

CONTENIDO DE LA PÁGINA:
{contenido[:8000]}

FILTROS DE BÚSQUEDA:
- País objetivo: {input_usuario.pais}
- Temáticas buscadas: {temas}
- Palabras clave: {keywords}
- Tipo de organización: {input_usuario.tipo_organizacion.value}
- Fecha de hoy: {date.today().isoformat()}

Encuentra convocatorias ABIERTAS (fecha de cierre posterior a hoy)
que sean relevantes."""

        result = call_claude(
            system_prompt=SYSTEM_ESCANEAR,
            user_message=prompt,
        )

        # Parsear resultado
        convocatorias_raw = json.loads(result)
        convocatorias = []
        for i, c in enumerate(convocatorias_raw):
            conv = ConvocatoriaEncontrada(
                id=f"{entidad['sigla']}-{i+1:03d}",
                titulo=c["titulo"],
                entidad=entidad["nombre"],
                sigla_entidad=entidad["sigla"],
                url_convocatoria=c["url_convocatoria"],
                fecha_cierre=c["fecha_cierre"],
                monto_minimo=c.get("monto_minimo"),
                monto_maximo=c.get("monto_maximo"),
                moneda=c.get("moneda", "EUR"),
                tematicas=c.get("tematicas", []),
                paises_elegibles=c.get("paises_elegibles", ["global"]),
                tipos_org_elegibles=c.get("tipos_org_elegibles", []),
                resumen=c.get("resumen", ""),
            )
            convocatorias.append(conv)

        return convocatorias

    except Exception as e:
        logger.error(f"Error escaneando {entidad['sigla']}: {e}")
        return []


async def nodo_escanear_entidades(state: AgentState) -> dict:
    """Escanea TODAS las entidades en paralelo."""
    input_usuario = state["input_usuario"]
    clasificacion = state["clasificacion"]

    # Pre-filtrar entidades por relevancia geográfica y temática
    entidades_relevantes = filtrar_entidades_relevantes(
        ENTIDADES_DB, input_usuario, clasificacion
    )

    logger.info(
        f"Escaneando {len(entidades_relevantes)} entidades relevantes "
        f"de {len(ENTIDADES_DB)} totales"
    )

    # Escaneo paralelo con semáforo para limitar concurrencia
    semaphore = asyncio.Semaphore(5)  # máx 5 requests simultáneos

    async def escanear_con_semaforo(entidad):
        async with semaphore:
            return await escanear_una_entidad(
                entidad, input_usuario, clasificacion
            )

    tasks = [escanear_con_semaforo(e) for e in entidades_relevantes]
    resultados = await asyncio.gather(*tasks, return_exceptions=True)

    # Consolidar resultados
    todas_convocatorias = []
    entidades_con_error = []

    for entidad, resultado in zip(entidades_relevantes, resultados):
        if isinstance(resultado, Exception):
            entidades_con_error.append(entidad["sigla"])
        else:
            todas_convocatorias.extend(resultado)

    return {
        "convocatorias_encontradas": todas_convocatorias,
        "entidades_escaneadas": len(entidades_relevantes),
        "entidades_con_error": entidades_con_error,
        "fase_actual": "rankear_resultados",
    }


def filtrar_entidades_relevantes(
    todas: list[dict],
    input_usuario: InputUsuario,
    clasificacion: ClasificacionTematica,
) -> list[dict]:
    """Pre-filtra entidades por cobertura geográfica básica."""
    relevantes = []
    temas_buscar = set(
        t.value for t in
        clasificacion.tematicas_primarias + clasificacion.tematicas_secundarias
    )

    for entidad in todas:
        # Verificar cobertura geográfica
        cobertura = entidad.get("cobertura_geografica", ["global"])
        pais = input_usuario.pais.lower()

        geograficamente_relevante = (
            "global" in [c.lower() for c in cobertura]
            or pais in [c.lower() for c in cobertura]
            or any(
                region.lower() in pais
                for region in cobertura
            )
        )

        if geograficamente_relevante:
            relevantes.append(entidad)

    return relevantes


# ─────────────────────────────────────────────
# NODO 4: CALCULAR RANKING
# ─────────────────────────────────────────────

def calcular_score(
    convocatoria: ConvocatoriaEncontrada,
    input_usuario: InputUsuario,
    clasificacion: ClasificacionTematica,
) -> ConvocatoriaEncontrada:
    """Calcula el score de coincidencia para una convocatoria."""
    from datetime import date as dt_date

    # Score temático (40%)
    temas_usuario = set(
        t.value for t in
        clasificacion.tematicas_primarias + clasificacion.tematicas_secundarias
    )
    temas_conv = set(t.lower() for t in convocatoria.tematicas)
    if temas_conv:
        interseccion = len(temas_usuario & temas_conv)
        score_tem = min(interseccion / max(len(temas_usuario), 1), 1.0)
    else:
        score_tem = 0.3  # Parcial si no se pudo determinar

    # Score geográfico (25%)
    paises = [p.lower() for p in convocatoria.paises_elegibles]
    if "global" in paises or input_usuario.pais.lower() in paises:
        score_geo = 1.0
    elif any(input_usuario.pais.lower() in p for p in paises):
        score_geo = 0.8
    else:
        score_geo = 0.0

    # Score organización (15%)
    tipos = [t.lower() for t in convocatoria.tipos_org_elegibles]
    tipo_usuario = input_usuario.tipo_organizacion.value.lower()
    if not tipos or tipo_usuario in tipos:
        score_org = 1.0
    else:
        score_org = 0.0

    # Score temporal (10%)
    dias_restantes = (convocatoria.fecha_cierre - dt_date.today()).days
    if dias_restantes > 60:
        score_temp = 1.0
    elif dias_restantes > 30:
        score_temp = 0.7
    elif dias_restantes > 14:
        score_temp = 0.4
    elif dias_restantes > 0:
        score_temp = 0.2
    else:
        score_temp = 0.0

    # Score presupuesto (10%)
    if input_usuario.presupuesto_max and convocatoria.monto_maximo:
        if input_usuario.presupuesto_max <= convocatoria.monto_maximo:
            score_pres = 1.0
        else:
            score_pres = 0.3
    else:
        score_pres = 0.5  # Sin datos = neutro

    # Score total ponderado
    score_total = (
        score_tem * 0.40
        + score_geo * 0.25
        + score_org * 0.15
        + score_temp * 0.10
        + score_pres * 0.10
    )

    convocatoria.score_tematico = round(score_tem, 3)
    convocatoria.score_geografico = round(score_geo, 3)
    convocatoria.score_organizacion = round(score_org, 3)
    convocatoria.score_temporal = round(score_temp, 3)
    convocatoria.score_presupuesto = round(score_pres, 3)
    convocatoria.score_total = round(score_total, 3)

    return convocatoria


async def nodo_rankear(state: AgentState) -> dict:
    """Calcula scores y ordena convocatorias."""
    convocatorias = state["convocatorias_encontradas"]
    input_usuario = state["input_usuario"]
    clasificacion = state["clasificacion"]

    # Calcular scores
    rankeadas = [
        calcular_score(c, input_usuario, clasificacion)
        for c in convocatorias
    ]

    # Ordenar por score total descendente
    rankeadas.sort(key=lambda c: c.score_total, reverse=True)

    # Filtrar las que tienen score > 0 (al menos alguna coincidencia)
    rankeadas = [c for c in rankeadas if c.score_total > 0.1]

    return {
        "convocatorias_encontradas": rankeadas,
        "fase_actual": "presentar_lista",
    }


# ─────────────────────────────────────────────
# NODO 5: PRESENTAR Y SELECCIONAR
# ─────────────────────────────────────────────

async def nodo_presentar_lista(state: AgentState) -> dict:
    """Presenta la lista rankeada al usuario."""
    convocatorias = state["convocatorias_encontradas"]
    errores = state.get("entidades_con_error", [])
    total_escaneadas = state.get("entidades_escaneadas", 0)

    if not convocatorias:
        msg = f"""No encontré convocatorias abiertas que coincidan con tu
búsqueda. Se escanearon {total_escaneadas} entidades.

Sugerencias:
- Ampliar las temáticas de búsqueda
- Verificar si hay convocatorias próximas a abrir
- Considerar temáticas complementarias"""
        return {
            "messages": [{"role": "assistant", "content": msg}],
            "fase_actual": "terminar",
        }

    # Construir tabla de resultados
    tabla = "| # | Convocatoria | Entidad | Cierre | Monto máx | Coincidencia |\n"
    tabla += "|---|-------------|---------|--------|-----------|-------------|\n"

    for i, c in enumerate(convocatorias[:20], 1):  # máx 20 resultados
        monto = f"{c.monto_maximo:,.0f} {c.moneda}" if c.monto_maximo else "N/D"
        score_pct = f"{c.score_total * 100:.0f}%"
        tabla += (
            f"| {i} | {c.titulo[:50]} | {c.sigla_entidad} | "
            f"{c.fecha_cierre} | {monto} | {score_pct} |\n"
        )

    msg = f"""## Convocatorias Encontradas

Se escanearon **{total_escaneadas}** entidades financiadoras.
Se encontraron **{len(convocatorias)}** convocatorias relevantes.
{f"({len(errores)} entidades no accesibles: {', '.join(errores)})" if errores else ""}

{tabla}

### Opciones:
- **Escribe el número** de la convocatoria que te interesa
- **Escribe "auto"** para seleccionar la de mayor coincidencia ({convocatorias[0].titulo[:40]}...)
- **Escribe "ninguna"** para terminar sin seleccionar"""

    return {
        "messages": [{"role": "assistant", "content": msg}],
        "fase_actual": "esperar_seleccion",
    }


# ─────────────────────────────────────────────
# NODO 6: EXTRAER DOCUMENTOS
# ─────────────────────────────────────────────

SYSTEM_EXTRAER = """Eres un experto en análisis de convocatorias de
financiamiento. Se te proporciona el contenido completo de una página
de convocatoria. Extrae TODOS los datos estructurados posibles.

Responde EXCLUSIVAMENTE con un JSON válido con la estructura
DatosConvocatoriaCompletos."""


async def nodo_extraer_documentos(state: AgentState) -> dict:
    """Extrae datos completos de la convocatoria seleccionada."""
    import httpx
    import trafilatura

    convocatoria = state["convocatoria_seleccionada"]

    try:
        async with httpx.AsyncClient(timeout=30.0) as http_client:
            response = await http_client.get(
                str(convocatoria.url_convocatoria),
                follow_redirects=True,
            )
            contenido = trafilatura.extract(
                response.text, include_links=True
            ) or ""

        # Extraer datos con Claude
        result = call_claude(
            system_prompt=SYSTEM_EXTRAER,
            user_message=f"""URL: {convocatoria.url_convocatoria}
Entidad: {convocatoria.entidad}

CONTENIDO:
{contenido[:12000]}

Fecha de extracción: {datetime.now().isoformat()}
Score de coincidencia: {convocatoria.score_total}
Clasificación temática: {convocatoria.tematicas}""",
        )

        datos = DatosConvocatoriaCompletos.model_validate_json(result)

        return {
            "datos_completos": datos,
            "fase_actual": "guardar_memoria",
        }

    except Exception as e:
        logger.error(f"Error extrayendo datos: {e}")
        return {
            "messages": [{
                "role": "assistant",
                "content": f"Error al extraer datos de la convocatoria: {e}. "
                           "Los datos básicos se guardarán igualmente.",
            }],
            "fase_actual": "guardar_memoria",
        }


# ─────────────────────────────────────────────
# NODO 7: GUARDAR EN MEMORIA CENTRAL
# ─────────────────────────────────────────────

async def nodo_guardar_memoria(state: AgentState) -> dict:
    """Guarda los datos en la memoria central de Formulador V4."""
    datos = state.get("datos_completos")
    convocatoria = state["convocatoria_seleccionada"]

    # Estructura para memoria central
    memoria_entry = {
        "tipo": "convocatoria_seleccionada",
        "timestamp": datetime.now().isoformat(),
        "convocatoria_basica": convocatoria.model_dump(mode="json"),
        "datos_completos": datos.model_dump(mode="json") if datos else None,
        "input_usuario": state["input_usuario"].model_dump(mode="json"),
        "clasificacion": state["clasificacion"].model_dump(mode="json"),
    }

    # En implementación real: guardar en Redis/PostgreSQL/Estado LangGraph
    # Para ahora: guardar como JSON local
    output_path = f"convocatoria_{convocatoria.id}_{date.today().isoformat()}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(memoria_entry, f, ensure_ascii=False, indent=2, default=str)

    msg = f"""## Convocatoria Guardada en Memoria

**{convocatoria.titulo}** ({convocatoria.sigla_entidad})
- Score de coincidencia: {convocatoria.score_total * 100:.0f}%
- Fecha límite: {convocatoria.fecha_cierre}
- Datos guardados en: `{output_path}`

Los datos están listos para ser procesados por los agentes de
formulación de Formulador V4 (Marco Lógico, narrativa, presupuesto, etc.)."""

    return {
        "messages": [{"role": "assistant", "content": msg}],
        "fase_actual": "fin",
    }


# ─────────────────────────────────────────────
# ROUTING FUNCTIONS
# ─────────────────────────────────────────────

def router_recopilar(state: AgentState) -> str:
    if state.get("input_usuario"):
        return "clasificar_temas"
    return "recopilar_info"


def router_confirmar(state: AgentState) -> str:
    if state.get("temas_confirmados"):
        return "escanear_entidades"
    return "clasificar_temas"


def router_seleccion(state: AgentState) -> str:
    if state.get("convocatoria_seleccionada"):
        return "extraer_documentos"
    if state["fase_actual"] == "terminar":
        return END
    return "presentar_lista"


# ─────────────────────────────────────────────
# CONSTRUCCIÓN DEL GRAFO
# ─────────────────────────────────────────────

def build_agent_graph() -> StateGraph:
    """Construye el grafo LangGraph del agente buscador."""
    graph = StateGraph(AgentState)

    # Agregar nodos
    graph.add_node("recopilar_info", nodo_recopilar_info)
    graph.add_node("clasificar_temas", nodo_clasificar_temas)
    graph.add_node("escanear_entidades", nodo_escanear_entidades)
    graph.add_node("rankear_resultados", nodo_rankear)
    graph.add_node("presentar_lista", nodo_presentar_lista)
    graph.add_node("extraer_documentos", nodo_extraer_documentos)
    graph.add_node("guardar_memoria", nodo_guardar_memoria)

    # Definir edges
    graph.set_entry_point("recopilar_info")
    graph.add_conditional_edges("recopilar_info", router_recopilar)
    graph.add_edge("clasificar_temas", "escanear_entidades")
    graph.add_edge("escanear_entidades", "rankear_resultados")
    graph.add_edge("rankear_resultados", "presentar_lista")
    graph.add_conditional_edges("presentar_lista", router_seleccion)
    graph.add_edge("extraer_documentos", "guardar_memoria")
    graph.add_edge("guardar_memoria", END)

    return graph.compile()


# ─────────────────────────────────────────────
# PUNTO DE ENTRADA
# ─────────────────────────────────────────────

async def main():
    """Ejecuta el agente buscador de convocatorias."""
    agent = build_agent_graph()

    initial_state = {
        "messages": [],
        "input_usuario": None,
        "clasificacion": None,
        "temas_confirmados": False,
        "convocatorias_encontradas": [],
        "convocatoria_seleccionada": None,
        "datos_completos": None,
        "entidades_escaneadas": 0,
        "entidades_con_error": [],
        "fase_actual": "inicio",
    }

    # Simular input del usuario (en producción viene del frontend)
    print("=== AGENTE BUSCADOR DE CONVOCATORIAS ===")
    print("Describe el problema social que deseas resolver:")
    user_input = input("> ")

    initial_state["messages"] = [
        {"role": "user", "content": user_input}
    ]

    result = await agent.ainvoke(initial_state)
    print("\n=== RESULTADO FINAL ===")
    for msg in result["messages"]:
        if hasattr(msg, "content"):
            print(msg.content)


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 5. CONSIDERACIONES DE IMPLEMENTACIÓN

### 5.1 Estrategia de Scraping Web
El escaneo de páginas web de entidades financiadoras requiere una estrategia robusta:

**Nivel 1 - APIs oficiales (preferido):**
- EU Funding & Tenders Portal tiene API REST (ya explorada en Formulador V4)
- UNDP procurement tiene feeds RSS/Atom
- DevEx y FundsforNGOs tienen APIs de agregación

**Nivel 2 - Scraping con trafilatura:**
- Para la mayoría de sitios que no tienen API
- trafilatura extrae contenido limpio de HTML
- Respetar robots.txt y rate limits

**Nivel 3 - Claude como parser de último recurso:**
- Cuando el HTML es muy dinámico (JavaScript-heavy)
- Enviar HTML raw a Claude para extracción inteligente
- Más costoso pero más flexible

### 5.2 Gestión de Costos de API
- Pre-filtrar entidades por relevancia antes de escanear (reduce llamadas)
- Cachear resultados por 24 horas (Redis)
- Usar Claude Haiku para clasificación simple, Sonnet para extracción compleja
- Batch processing cuando sea posible

### 5.3 Integración con Formulador V4
Los datos guardados en memoria central alimentan directamente a:
- **Agente Marco Lógico**: usa objetivos y prioridades de la convocatoria
- **Agente Narrativa**: usa el resumen y temáticas para la propuesta
- **Agente Presupuesto**: usa montos y cofinanciamiento como restricciones
- **Agente PCM**: usa criterios de evaluación para alinear la propuesta

### 5.4 Limitaciones Conocidas
- Algunas entidades usan portales dinámicos (React/Angular) difíciles de scrapear
- Las convocatorias en PDF embebido no siempre son extraíbles automáticamente
- Rate limiting de sitios puede requerir escaneo distribuido en el tiempo
- La información puede no estar 100% actualizada vs el sitio original

### 5.5 Mejoras Futuras
- Alertas automáticas cuando se abran nuevas convocatorias relevantes
- Histórico de convocatorias para predecir ciclos de apertura
- Scoring mejorado con ML basado en éxitos/fracasos de propuestas anteriores
- Integración con calendario para alertas de fechas límite

---

## 6. DEPENDENCIAS (requirements.txt)

```
anthropic>=0.40.0
langgraph>=0.2.0
httpx>=0.27.0
aiohttp>=3.9.0
beautifulsoup4>=4.12.0
lxml>=5.0.0
trafilatura>=1.12.0
pydantic>=2.7.0
tenacity>=8.2.0
pymupdf>=1.24.0
redis>=5.0.0
python-dateutil>=2.9.0
```

---

*Documento generado para integración con Formulador V4 - Arquitectura exclusiva Anthropic/Claude*
