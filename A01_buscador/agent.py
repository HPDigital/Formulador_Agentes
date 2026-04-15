"""
Agente Buscador de Convocatorias Internacionales
Formulador V4 - Módulo de Búsqueda

Implementa los skills:
  - SKILL_CLASIFICACION_TEMATICA (Paso 2)
  - SKILL_ESCANEO_WEB (Paso 3)
  - SKILL_RANKING_COINCIDENCIA (Paso 4)
  - SKILL_EXTRACCION_CONVOCATORIA (Paso 6)

Requiere:
    pip install anthropic langgraph httpx beautifulsoup4 trafilatura
    pip install pydantic tenacity aiohttp lxml pymupdf python-dotenv
"""

import asyncio
import json
import logging
import os
import re
from datetime import date, datetime
from typing import Annotated, TypedDict

import httpx
import trafilatura
from anthropic import Anthropic
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

from schemas import (
    InputUsuario,
    ClasificacionTematica,
    ConvocatoriaEncontrada,
    DatosConvocatoriaCompletos,
    ENTIDADES_DB,
    TEMATICA_KEYWORDS,
    TEMATICA_RELACIONES,
    REGION_PAIS_MAP,
    TIPO_ORG_EQUIVALENCIAS,
    RATE_LIMITS,
    HTTP_HEADERS,
)

load_dotenv()
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
DOCS_DIR = os.path.join(DATA_DIR, "convocatorias")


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
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
MODEL_FAST = os.getenv("ANTHROPIC_MODEL_FAST", "claude-haiku-4-5-20251001")


def call_claude(system_prompt: str, user_message: str, model: str | None = None, **kwargs) -> str:
    """Wrapper para llamadas a Claude."""
    response = client.messages.create(
        model=model or MODEL,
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
1. Descripción clara del problema (qué, a quién afecta, dónde, escala) — mínimo 30 palabras
2. País de implementación (un país reconocido, no regiones genéricas)
3. Tipo de organización que presentará la propuesta (ong, universidad, gobierno_local, empresa_social, consorcio, otro)
4. Rango de presupuesto estimado (opcional)

Si la descripción del problema tiene menos de 30 palabras, haz preguntas
de seguimiento específicas:
- ¿A quién afecta este problema? (población objetivo)
- ¿Cuál es la causa principal?
- ¿Qué consecuencias tiene si no se resuelve?
- ¿Existe alguna intervención previa?

Cuando tengas toda la información, responde EXCLUSIVAMENTE con un JSON
válido con esta estructura:
{
  "descripcion_problema": "...",
  "pais": "...",
  "region_subnacional": "..." o null,
  "tipo_organizacion": "ong|universidad|gobierno_local|empresa_social|consorcio|otro",
  "presupuesto_min": número o null,
  "presupuesto_max": número o null,
  "moneda": "USD"
}
No incluyas nada más que el JSON."""


async def nodo_recopilar_info(state: AgentState) -> dict:
    """Recopila información del usuario sobre el problema."""
    last_message = state["messages"][-1].content

    response = call_claude(
        system_prompt=SYSTEM_RECOPILAR,
        user_message=last_message,
    )

    try:
        input_data = InputUsuario.model_validate_json(response)
        # Validar mínimo 30 palabras en descripción
        if len(input_data.descripcion_problema.split()) < 30:
            return {
                "messages": [{"role": "assistant", "content":
                    "Tu descripción del problema es muy breve. Para encontrar "
                    "convocatorias relevantes necesito más detalle:\n"
                    "- ¿A quién afecta este problema?\n"
                    "- ¿Cuál es la causa principal?\n"
                    "- ¿Qué consecuencias tiene si no se resuelve?\n"
                    "- ¿Existe alguna intervención previa?\n\n"
                    "Por favor amplía la descripción."}],
                "fase_actual": "recopilar_info",
            }
        return {
            "input_usuario": input_data,
            "fase_actual": "clasificar_temas",
        }
    except Exception:
        return {
            "messages": [{"role": "assistant", "content": response}],
            "fase_actual": "recopilar_info",
        }


# ─────────────────────────────────────────────
# NODO 2: CLASIFICAR TEMÁTICAS
# (SKILL_CLASIFICACION_TEMATICA)
# ─────────────────────────────────────────────

def _build_taxonomia_text() -> str:
    """Construye la referencia de taxonomía T01-T20 para el prompt."""
    lines = []
    nombres = {
        "derechos_humanos_gobernanza": "T01 - Derechos Humanos y Gobernanza Democrática",
        "igualdad_genero": "T02 - Igualdad de Género y Empoderamiento de la Mujer",
        "cambio_climatico_ambiente": "T03 - Cambio Climático y Medio Ambiente",
        "seguridad_alimentaria": "T04 - Seguridad Alimentaria y Nutrición",
        "agua_saneamiento_higiene": "T05 - Agua, Saneamiento e Higiene (WASH)",
        "salud_bienestar": "T06 - Salud y Bienestar",
        "educacion_formacion": "T07 - Educación y Formación Profesional",
        "proteccion_infancia_juventud": "T08 - Protección de la Infancia y Juventud",
        "migracion_refugiados": "T09 - Migración, Refugiados y Desplazados",
        "desarrollo_economico_empleo": "T10 - Desarrollo Económico Local y Empleo",
        "agricultura_sostenible": "T11 - Agricultura Sostenible y Desarrollo Rural",
        "energia_renovable": "T12 - Energía Renovable y Acceso a Energía",
        "reduccion_riesgos_desastres": "T13 - Reducción de Riesgos de Desastres y Resiliencia",
        "paz_seguridad_conflictos": "T14 - Paz, Seguridad y Resolución de Conflictos",
        "inclusion_digital_tecnologia": "T15 - Inclusión Digital y Tecnología para el Desarrollo",
        "economia_social_solidaria": "T16 - Economía Social y Solidaria",
        "cultura_patrimonio": "T17 - Cultura, Patrimonio y Diversidad Cultural",
        "infraestructura_urbano": "T18 - Infraestructura y Desarrollo Urbano Sostenible",
        "biodiversidad_conservacion": "T19 - Biodiversidad y Conservación de Ecosistemas",
        "justicia_social_pobreza": "T20 - Justicia Social y Lucha contra la Pobreza",
    }
    for tema_enum in TEMATICA_KEYWORDS:
        code = tema_enum.value
        name = nombres.get(code, code)
        kws = ", ".join(TEMATICA_KEYWORDS[tema_enum])
        lines.append(f"### {name}\n- Código: {code}\n- Palabras clave: {kws}\n")
    return "\n".join(lines)


SYSTEM_CLASIFICAR = f"""Eres un experto en taxonomía de proyectos de cooperación
internacional. Analiza el problema descrito y clasifícalo en temáticas estándar.

## REGLAS DE ASIGNACIÓN
1. Máximo 3 temáticas primarias: las que representan el NÚCLEO del problema.
   Pregúntate: "¿El problema es PRINCIPALMENTE un problema de [temática]?"
2. Máximo 4 temáticas secundarias: complementarias que amplían opciones de
   financiamiento. Pregúntate: "¿Un financiador de [temática] financiaría esto?"
3. No sobre-clasificar: 2 temáticas precisas > 5 temáticas vagas.
4. Primarias ≠ Secundarias (sin duplicados).

## REGLAS DE PALABRAS CLAVE
- 5 a 12 palabras clave específicas del problema
- Al menos 2 en el idioma del país si no es español/inglés
- Incluir términos técnicos del sector (ej: "WASH", no solo "agua")
- Incluir el país y región

## RESUMEN
- Frase 1: Problema y población afectada
- Frase 2: Intervención propuesta
- Frase 3 (opcional): Resultado esperado

## TAXONOMÍA DE REFERENCIA
{_build_taxonomia_text()}

## FORMATO DE RESPUESTA
Responde EXCLUSIVAMENTE con un JSON válido:
{{
  "tematicas_primarias": ["codigo_tematica"],
  "tematicas_secundarias": ["codigo_tematica"],
  "palabras_clave": ["keyword1", "keyword2", ...],
  "resumen_proyecto": "2-3 frases"
}}"""


async def nodo_clasificar_temas(state: AgentState) -> dict:
    """Clasifica el problema en temáticas financiables (SKILL_CLASIFICACION_TEMATICA)."""
    input_data = state["input_usuario"]

    response = call_claude(
        system_prompt=SYSTEM_CLASIFICAR,
        user_message=f"""Problema: {input_data.descripcion_problema}
País: {input_data.pais}
Región: {input_data.region_subnacional or 'No especificada'}
Tipo de organización: {input_data.tipo_organizacion.value}
Presupuesto estimado: {input_data.presupuesto_min or 'N/D'} - {input_data.presupuesto_max or 'N/D'} {input_data.moneda}""",
    )

    clasificacion = ClasificacionTematica.model_validate_json(response)

    # Formato de presentación mejorado (SKILL_CLASIFICACION_TEMATICA §8)
    nombres_temas = {
        "derechos_humanos_gobernanza": "Derechos Humanos y Gobernanza Democrática",
        "igualdad_genero": "Igualdad de Género",
        "cambio_climatico_ambiente": "Cambio Climático y Medio Ambiente",
        "seguridad_alimentaria": "Seguridad Alimentaria y Nutrición",
        "agua_saneamiento_higiene": "Agua, Saneamiento e Higiene (WASH)",
        "salud_bienestar": "Salud y Bienestar",
        "educacion_formacion": "Educación y Formación Profesional",
        "proteccion_infancia_juventud": "Protección de la Infancia y Juventud",
        "migracion_refugiados": "Migración, Refugiados y Desplazados",
        "desarrollo_economico_empleo": "Desarrollo Económico Local y Empleo",
        "agricultura_sostenible": "Agricultura Sostenible y Desarrollo Rural",
        "energia_renovable": "Energía Renovable y Acceso a Energía",
        "reduccion_riesgos_desastres": "Reducción de Riesgos de Desastres",
        "paz_seguridad_conflictos": "Paz, Seguridad y Resolución de Conflictos",
        "inclusion_digital_tecnologia": "Inclusión Digital y Tecnología",
        "economia_social_solidaria": "Economía Social y Solidaria",
        "cultura_patrimonio": "Cultura, Patrimonio y Diversidad Cultural",
        "infraestructura_urbano": "Infraestructura y Desarrollo Urbano",
        "biodiversidad_conservacion": "Biodiversidad y Conservación",
        "justicia_social_pobreza": "Justicia Social y Lucha contra la Pobreza",
    }

    primarias_str = "\n".join(
        f"  - {nombres_temas.get(t.value, t.value)}"
        for t in clasificacion.tematicas_primarias
    )
    secundarias_str = "\n".join(
        f"  - {nombres_temas.get(t.value, t.value)}"
        for t in clasificacion.tematicas_secundarias
    ) if clasificacion.tematicas_secundarias else "  (ninguna)"

    keywords_str = ", ".join(clasificacion.palabras_clave)

    temas_msg = f"""He analizado tu problema y lo he clasificado así:

**Temáticas principales:**
{primarias_str}

**Temáticas complementarias:**
{secundarias_str}

**Palabras clave para búsqueda:**
{keywords_str}

**Resumen del proyecto:**
{clasificacion.resumen_proyecto}

¿Estás de acuerdo? ¿Quieres agregar, quitar o cambiar alguna temática?"""

    return {
        "clasificacion": clasificacion,
        "messages": [{"role": "assistant", "content": temas_msg}],
        "fase_actual": "confirmar_temas",
    }


# ─────────────────────────────────────────────
# NODO 3: ESCANEAR ENTIDADES
# (SKILL_ESCANEO_WEB)
# ─────────────────────────────────────────────

SYSTEM_ESCANEAR = """Eres un investigador de convocatorias de financiamiento internacional.
Analiza el siguiente contenido extraído de la página web de una entidad financiadora.

TU TAREA:
Identifica TODAS las convocatorias de financiamiento que estén
actualmente abiertas (fecha de cierre posterior a la fecha indicada).

INSTRUCCIONES:
1. Si encuentras convocatorias abiertas relevantes, devuelve un JSON
   array con los datos de cada una.
2. Si no hay convocatorias abiertas o ninguna es relevante, devuelve: []
3. NO inventes convocatorias. Solo reporta las que aparecen en el contenido.
4. Si una fecha no es clara, extrae lo que puedas y marca como aproximada.
5. Las URLs deben ser completas (absolutas, no relativas).

Cada convocatoria debe tener esta estructura:
{
  "titulo": "título completo en idioma original",
  "url_convocatoria": "URL directa a la convocatoria (no la página de listado)",
  "fecha_cierre": "YYYY-MM-DD",
  "monto_minimo": null o número,
  "monto_maximo": null o número,
  "moneda": "EUR",
  "tematicas": ["codigo_tematica1", "codigo_tematica2"],
  "paises_elegibles": ["país1"] o ["global"],
  "tipos_org_elegibles": ["ong", "universidad", ...],
  "resumen": "1-2 frases"
}

Responde SOLO con el JSON array, sin texto adicional."""


def _get_rate_limit(entidad: dict) -> float:
    """Determina la pausa entre requests según tipo de entidad."""
    tipo = entidad.get("tipo_entidad", "default")
    mapping = {
        "multilateral": RATE_LIMITS.get("gobierno", 2.0),
        "bilateral": RATE_LIMITS.get("gobierno", 2.0),
        "fundacion": RATE_LIMITS.get("ong", 1.0),
        "red": RATE_LIMITS.get("agregador", 3.0),
        "regional": RATE_LIMITS.get("gobierno", 2.0),
    }
    return mapping.get(tipo, RATE_LIMITS.get("default", 1.0))


def _pais_en_region(pais: str) -> list[str]:
    """Retorna las regiones a las que pertenece un país."""
    pais_lower = pais.lower()
    regiones = []
    for region, paises in REGION_PAIS_MAP.items():
        if pais_lower in paises:
            regiones.append(region.lower())
    return regiones


def filtrar_entidades_relevantes(
    todas: list[dict],
    input_usuario: InputUsuario,
    clasificacion: ClasificacionTematica,
) -> list[dict]:
    """Pre-filtra entidades por geografía y prioriza por temática (SKILL_ESCANEO_WEB §3)."""
    pais = input_usuario.pais.lower()
    regiones_pais = _pais_en_region(pais)

    temas_usuario = set(
        t.value for t in
        clasificacion.tematicas_primarias + clasificacion.tematicas_secundarias
    )

    alta, media, baja = [], [], []

    for entidad in todas:
        cobertura = [c.lower() for c in entidad.get("cobertura_geografica", ["global"])]

        # Filtro 1 — Geográfico (eliminatorio)
        geo_relevante = (
            "global" in cobertura
            or pais in cobertura
            or any(region in cobertura for region in regiones_pais)
            or any(pais in c for c in cobertura)
        )
        if not geo_relevante:
            continue

        # Filtro 2 — Temático (priorizador)
        temas_entidad = set(
            t.value for t in entidad.get("tematicas_principales", [])
        )
        primarias_usuario = set(t.value for t in clasificacion.tematicas_primarias)

        if temas_entidad & primarias_usuario:
            alta.append(entidad)
        elif temas_entidad & temas_usuario:
            media.append(entidad)
        else:
            baja.append(entidad)

    resultado = alta + media + baja
    logger.info(
        f"Pre-filtrado: {len(alta)} alta, {len(media)} media, "
        f"{len(baja)} baja prioridad de {len(todas)} totales"
    )
    return resultado


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=2, min=2, max=8))
async def _fetch_url(url: str, headers: dict | None = None) -> str:
    """Fetch HTTP con retry (SKILL_ESCANEO_WEB §6.3)."""
    async with httpx.AsyncClient(timeout=30.0, headers=headers or HTTP_HEADERS) as http_client:
        response = await http_client.get(url, follow_redirects=True)
        response.raise_for_status()
        return response.text


async def escanear_una_entidad(
    entidad: dict,
    input_usuario: InputUsuario,
    clasificacion: ClasificacionTematica,
) -> list[ConvocatoriaEncontrada]:
    """Escanea una entidad con estrategia por niveles (SKILL_ESCANEO_WEB §4)."""
    url = str(entidad["url_convocatorias"])
    sigla = entidad["sigla"]

    try:
        html = await _fetch_url(url)

        # Nivel 2 — Trafilatura con configuración mejorada
        contenido = trafilatura.extract(
            html,
            include_links=True,
            include_tables=True,
            favor_recall=True,
            target_language=None,
        ) or ""

        # Nivel 3 — Si trafilatura falla, enviar HTML raw truncado
        if len(contenido.strip()) < 100:
            logger.info(f"{sigla}: Trafilatura insuficiente, usando HTML raw (Nivel 3)")
            contenido = html[:12000]

        # Construir prompt de análisis
        keywords = ", ".join(clasificacion.palabras_clave)
        temas = ", ".join(
            t.value for t in
            clasificacion.tematicas_primarias + clasificacion.tematicas_secundarias
        )

        prompt = f"""Analiza el contenido de la página de convocatorias de
{entidad['nombre']} ({sigla}).

CONTENIDO WEB:
{contenido[:8000]}

FILTROS:
- País objetivo: {input_usuario.pais}
- Temáticas relevantes: {temas}
- Palabras clave: {keywords}
- Tipo de organización: {input_usuario.tipo_organizacion.value}
- Fecha de hoy: {date.today().isoformat()}

Encuentra convocatorias ABIERTAS (fecha de cierre posterior a hoy)
que sean relevantes para estos filtros."""

        result = call_claude(
            system_prompt=SYSTEM_ESCANEAR,
            user_message=prompt,
        )

        # Parsear resultado — buscar el JSON array en la respuesta
        result = result.strip()
        if not result.startswith("["):
            match = re.search(r'\[.*\]', result, re.DOTALL)
            if match:
                result = match.group(0)
            else:
                return []

        convocatorias_raw = json.loads(result)
        convocatorias = []

        for i, c in enumerate(convocatorias_raw):
            titulo = c.get("titulo", "")
            fecha_cierre_str = c.get("fecha_cierre")

            # Validaciones de extracción (SKILL_ESCANEO_WEB §5.3)
            if not titulo or len(titulo) < 10:
                continue
            if not fecha_cierre_str:
                continue

            try:
                fecha_cierre = date.fromisoformat(fecha_cierre_str)
            except ValueError:
                continue

            if fecha_cierre <= date.today():
                continue

            # Inferir moneda si no viene
            moneda = c.get("moneda")
            if not moneda:
                if sigla in ("USAID", "WB", "BID", "GATES"):
                    moneda = "USD"
                elif sigla in ("FCDO",):
                    moneda = "GBP"
                else:
                    moneda = "EUR"

            conv = ConvocatoriaEncontrada(
                id=f"{sigla}-{i+1:03d}",
                titulo=titulo,
                entidad=entidad["nombre"],
                sigla_entidad=sigla,
                url_convocatoria=c.get("url_convocatoria", url),
                fecha_cierre=fecha_cierre,
                monto_minimo=c.get("monto_minimo"),
                monto_maximo=c.get("monto_maximo"),
                moneda=moneda,
                tematicas=c.get("tematicas", []),
                paises_elegibles=c.get("paises_elegibles", ["global"]),
                tipos_org_elegibles=c.get("tipos_org_elegibles", []),
                resumen=c.get("resumen", ""),
            )
            convocatorias.append(conv)

        # Deduplicar por título+entidad
        seen = set()
        deduplicadas = []
        for conv in convocatorias:
            key = (conv.titulo.lower(), conv.sigla_entidad)
            if key not in seen:
                seen.add(key)
                deduplicadas.append(conv)

        return deduplicadas

    except Exception as e:
        logger.error(f"Error escaneando {sigla}: {e}")
        return []


async def nodo_escanear_entidades(state: AgentState) -> dict:
    """Escanea entidades en paralelo con semáforo y rate limiting (SKILL_ESCANEO_WEB §6)."""
    input_usuario = state["input_usuario"]
    clasificacion = state["clasificacion"]

    entidades_relevantes = filtrar_entidades_relevantes(
        ENTIDADES_DB, input_usuario, clasificacion
    )

    logger.info(
        f"Escaneando {len(entidades_relevantes)} entidades relevantes "
        f"de {len(ENTIDADES_DB)} totales"
    )

    semaphore = asyncio.Semaphore(5)

    async def escanear_con_semaforo(entidad):
        async with semaphore:
            result = await escanear_una_entidad(
                entidad, input_usuario, clasificacion
            )
            # Rate limiting per domain type
            await asyncio.sleep(_get_rate_limit(entidad))
            return result

    tasks = [escanear_con_semaforo(e) for e in entidades_relevantes]
    resultados = await asyncio.gather(*tasks, return_exceptions=True)

    todas_convocatorias = []
    entidades_con_error = []

    for entidad, resultado in zip(entidades_relevantes, resultados):
        if isinstance(resultado, Exception):
            entidades_con_error.append(entidad["sigla"])
            logger.error(f"Error en {entidad['sigla']}: {resultado}")
        else:
            todas_convocatorias.extend(resultado)

    return {
        "convocatorias_encontradas": todas_convocatorias,
        "entidades_escaneadas": len(entidades_relevantes),
        "entidades_con_error": entidades_con_error,
        "fase_actual": "rankear_resultados",
    }


# ─────────────────────────────────────────────
# NODO 4: CALCULAR RANKING
# (SKILL_RANKING_COINCIDENCIA)
# ─────────────────────────────────────────────

def _score_tematico(
    convocatoria: ConvocatoriaEncontrada,
    clasificacion: ClasificacionTematica,
) -> float:
    """Score temático con primarias pesadas 2x y matching flexible (§4.1)."""
    temas_conv = set(t.lower() for t in convocatoria.tematicas)

    if not temas_conv:
        return 0.3

    primarias = set(t.value for t in clasificacion.tematicas_primarias)
    secundarias = set(t.value for t in clasificacion.tematicas_secundarias)

    # Coincidencias directas
    coin_primarias = len(primarias & temas_conv)
    coin_secundarias = len(secundarias & temas_conv)

    # Coincidencias flexibles (0.5 weight) via TEMATICA_RELACIONES
    coin_flex = 0.0
    for tema_usuario in primarias | secundarias:
        relaciones = TEMATICA_RELACIONES.get(tema_usuario, [])
        for rel in relaciones:
            if rel in temas_conv and rel not in (primarias | secundarias):
                weight = 1.0 if tema_usuario in primarias else 0.5
                coin_flex += 0.5 * weight

    # Primarias valen el doble
    denominador = len(primarias) * 2 + len(secundarias)
    if denominador == 0:
        return 0.3

    score = (coin_primarias * 2 + coin_secundarias + coin_flex) / denominador
    return min(score, 1.0)


def _score_geografico(
    convocatoria: ConvocatoriaEncontrada,
    input_usuario: InputUsuario,
) -> float:
    """Score geográfico con matching regional (§4.2)."""
    paises = [p.lower() for p in convocatoria.paises_elegibles]
    pais = input_usuario.pais.lower()

    if pais in paises:
        return 1.0  # País explícitamente listado

    if any(g in paises for g in ("global", "worldwide", "all countries")):
        return 0.85  # Global (puede tener excepciones)

    # Matching regional
    regiones_pais = _pais_en_region(pais)
    for region in regiones_pais:
        region_names = {
            "lac": ["latin america", "américa latina", "lac", "latinoamérica"],
            "ssa": ["sub-saharan africa", "áfrica subsahariana", "ssa", "africa"],
            "mena": ["middle east", "north africa", "mena"],
            "sa": ["south asia", "asia del sur"],
            "sea": ["southeast asia", "sudeste asiático"],
            "eca": ["eastern europe", "central asia", "europa del este"],
            "pacific": ["pacific", "pacífico"],
        }
        for name in region_names.get(region, []):
            if name in paises:
                return 0.90  # Región del país listada

    # Matching parcial por substring
    if any(pais in p for p in paises):
        return 0.80

    return 0.0


def _score_organizacion(
    convocatoria: ConvocatoriaEncontrada,
    input_usuario: InputUsuario,
) -> float:
    """Score de tipo de organización con equivalencias (§4.3)."""
    tipos = [t.lower() for t in convocatoria.tipos_org_elegibles]
    tipo_usuario = input_usuario.tipo_organizacion.value.lower()

    if not tipos:
        return 0.70  # No especificado, probablemente abierto

    # Match directo
    if tipo_usuario in tipos:
        return 1.0

    # Match por equivalencias
    equivalencias = TIPO_ORG_EQUIVALENCIAS.get(tipo_usuario, [])
    if any(eq in " ".join(tipos) for eq in equivalencias):
        return 1.0

    # "any legal entity" = todos
    if any(t in ("any legal entity", "any", "todos", "all") for t in tipos):
        return 1.0

    # Consorcio: puede participar como socio
    if "consorcio" in tipos or "consortium" in tipos:
        return 0.60

    return 0.0


def _score_temporal(convocatoria: ConvocatoriaEncontrada) -> float:
    """Score temporal con 7 niveles (§4.4)."""
    dias = (convocatoria.fecha_cierre - date.today()).days

    if dias > 90:
        return 1.0
    if dias > 60:
        return 0.85
    if dias > 45:
        return 0.70
    if dias > 30:
        return 0.50
    if dias > 14:
        return 0.30
    if dias > 7:
        return 0.15
    if dias > 0:
        return 0.05
    return 0.0


def _score_presupuesto(
    convocatoria: ConvocatoriaEncontrada,
    input_usuario: InputUsuario,
) -> float:
    """Score presupuestario mejorado (§4.5)."""
    if not input_usuario.presupuesto_max or not convocatoria.monto_maximo:
        return 0.50  # Neutro

    u_max = input_usuario.presupuesto_max
    u_min = input_usuario.presupuesto_min or 0
    c_max = convocatoria.monto_maximo
    c_min = convocatoria.monto_minimo or 0

    # Encaje perfecto
    if u_max <= c_max and u_min >= c_min:
        return 1.0

    # Usuario pide menos del máximo
    if u_max <= c_max:
        return 0.80

    # Usuario necesita más de lo que ofrece
    if u_min > c_max:
        return 0.10

    # Usuario pide mucho más
    if u_max > c_max * 1.5:
        return 0.20

    return 0.50


def calcular_score(
    convocatoria: ConvocatoriaEncontrada,
    input_usuario: InputUsuario,
    clasificacion: ClasificacionTematica,
) -> ConvocatoriaEncontrada:
    """Calcula score ponderado con el modelo de 5 dimensiones (SKILL_RANKING §3)."""
    s_tem = _score_tematico(convocatoria, clasificacion)
    s_geo = _score_geografico(convocatoria, input_usuario)
    s_org = _score_organizacion(convocatoria, input_usuario)
    s_tmp = _score_temporal(convocatoria)
    s_pre = _score_presupuesto(convocatoria, input_usuario)

    score_total = (
        s_tem * 0.40
        + s_geo * 0.25
        + s_org * 0.15
        + s_tmp * 0.10
        + s_pre * 0.10
    )

    convocatoria.score_tematico = round(s_tem, 3)
    convocatoria.score_geografico = round(s_geo, 3)
    convocatoria.score_organizacion = round(s_org, 3)
    convocatoria.score_temporal = round(s_tmp, 3)
    convocatoria.score_presupuesto = round(s_pre, 3)
    convocatoria.score_total = round(score_total, 3)

    return convocatoria


def _score_indicator(score: float) -> str:
    """Indicador visual por rango de score (SKILL_RANKING §6.2)."""
    if score >= 0.80:
        return "[ALTA]"
    if score >= 0.60:
        return "[BUENA]"
    if score >= 0.40:
        return "[PARCIAL]"
    if score >= 0.20:
        return "[BAJA]"
    return "[MUY BAJA]"


async def nodo_rankear(state: AgentState) -> dict:
    """Calcula scores, filtra y ordena (SKILL_RANKING §5)."""
    convocatorias = state["convocatorias_encontradas"]
    input_usuario = state["input_usuario"]
    clasificacion = state["clasificacion"]

    rankeadas = [
        calcular_score(c, input_usuario, clasificacion)
        for c in convocatorias
    ]

    # Post-procesamiento (§5.1): eliminar inelegibles
    rankeadas = [
        c for c in rankeadas
        if c.score_geografico > 0.0
        and c.score_organizacion > 0.0
        and c.score_temporal > 0.0
        and c.score_total > 0.10
    ]

    # Ordenar: score_total desc, desempatar por temático, temporal, presupuesto
    rankeadas.sort(
        key=lambda c: (c.score_total, c.score_tematico, c.score_temporal, c.score_presupuesto),
        reverse=True,
    )

    return {
        "convocatorias_encontradas": rankeadas,
        "fase_actual": "presentar_lista",
    }


# ─────────────────────────────────────────────
# NODO 5: PRESENTAR Y SELECCIONAR
# (SKILL_RANKING §6)
# ─────────────────────────────────────────────

async def nodo_presentar_lista(state: AgentState) -> dict:
    """Presenta resultados con tabla + detalle top 3 (SKILL_RANKING §6.1)."""
    convocatorias = state["convocatorias_encontradas"]
    errores = state.get("entidades_con_error", [])
    total_escaneadas = state.get("entidades_escaneadas", 0)
    clasificacion = state.get("clasificacion")

    if not convocatorias:
        # Escenario sin resultados (SKILL_RANKING §7)
        secundarias = ", ".join(
            t.value for t in (clasificacion.tematicas_secundarias if clasificacion else [])
        ) or "ninguna"
        msg = f"""No encontré convocatorias abiertas que coincidan suficientemente
con tu búsqueda. Se escanearon {total_escaneadas} entidades.

Esto puede deberse a:
1. No hay convocatorias abiertas en este momento para tu país/temática
2. Las entidades relevantes no tienen portales accesibles actualmente
3. Las convocatorias pueden estar en fase de pre-anuncio

Sugerencias:
- Ampliar las temáticas secundarias (actualmente: {secundarias})
- EU suele abrir rondas en Q1 y Q3
- USAID tiene convocatorias rolling en muchos programas
- GEF Small Grants tiene ciclos anuales por país
- Suscribirse a alertas de: DevEx, FundsforNGOs, EU portal

¿Quieres que amplíe la búsqueda con temáticas diferentes?"""
        return {
            "messages": [{"role": "assistant", "content": msg}],
            "fase_actual": "terminar",
        }

    # Tabla principal
    tabla = "| #  | Convocatoria | Entidad | Cierre | Monto máx | Match |\n"
    tabla += "|----|-------------|---------|--------|-----------|-------|\n"

    for i, c in enumerate(convocatorias[:20], 1):
        monto = f"{c.monto_maximo:,.0f} {c.moneda}" if c.monto_maximo else "N/D"
        score_pct = f"{c.score_total * 100:.0f}%"
        ind = _score_indicator(c.score_total)
        tabla += (
            f"| {i} | {c.titulo[:45]} | {c.sigla_entidad} | "
            f"{c.fecha_cierre} | {monto} | {score_pct} {ind} |\n"
        )

    # Detalle top 3
    detalle_top3 = ""
    for i, c in enumerate(convocatorias[:3], 1):
        detalle_top3 += f"""
#{i} — {c.titulo}
   Temática: {c.score_tematico*100:.0f}% | País: {c.score_geografico*100:.0f}% | Org: {c.score_organizacion*100:.0f}% | Tiempo: {c.score_temporal*100:.0f}% | Presupuesto: {c.score_presupuesto*100:.0f}%
   URL: {c.url_convocatoria}
"""

    errores_str = f"\n({len(errores)} entidades no accesibles: {', '.join(errores)})" if errores else ""

    msg = f"""## Convocatorias Encontradas

Resumen de búsqueda:
- Entidades escaneadas: {total_escaneadas}
- Convocatorias relevantes: {len(convocatorias)}{errores_str}

{tabla}

**Detalle de coincidencia (top 3):**
{detalle_top3}

### Opciones:
- Escribe el **número** de la convocatoria que te interesa
- Escribe **"auto"** para seleccionar la #1 ({convocatorias[0].titulo[:40]}...)
- Escribe **"ninguna"** para terminar sin seleccionar"""

    return {
        "messages": [{"role": "assistant", "content": msg}],
        "fase_actual": "esperar_seleccion",
    }


# ─────────────────────────────────────────────
# NODO 6: EXTRAER DOCUMENTOS
# (SKILL_EXTRACCION_CONVOCATORIA)
# ─────────────────────────────────────────────

SYSTEM_EXTRAER = """Eres un experto en análisis de convocatorias de financiamiento
de cooperación internacional. Se te proporciona el contenido completo de una
convocatoria.

INSTRUCCIONES:
Extrae TODOS los datos disponibles y devuelve un JSON con la estructura
DatosConvocatoriaCompletos. Si un dato no está disponible, usa null.
NO inventes datos que no aparecen en el contenido.

Presta especial atención a:
1. Criterios de elegibilidad detallados (quién puede aplicar, lead vs co-applicant)
2. Criterios de evaluación con sus ponderaciones exactas (ej: "Relevance: 30 points")
3. Montos mínimos/máximos y requisitos de cofinanciamiento
4. Documentos requeridos para la aplicación
5. Fechas clave del proceso (apertura, cierre, evaluación, notificación)
6. Restricciones específicas por país/región
7. Si hay lotes/lots, extraer los datos del lote más relevante

Para criterios de evaluación, usa este formato:
"criterios_evaluacion": [
  {"criterio": "Relevance of the action", "ponderacion": 30},
  {"criterio": "Design and methodology", "ponderacion": 25}
]

Para cofinanciamiento: si dice "up to X% of eligible costs", el
cofinanciamiento = 100 - X.

Responde EXCLUSIVAMENTE con el JSON válido."""

# Indicadores de sub-páginas a explorar (SKILL_EXTRACCION §3.2)
SUBPAGE_INDICATORS = {
    "guidelines": ["guidelines", "guide", "guía", "how to apply", "applicant guide"],
    "evaluation": ["evaluation", "criteria", "evaluación", "grille", "scoring"],
    "template": ["annex", "template", "formulario", "form", "application form"],
    "faq": ["faq", "questions", "preguntas", "q&a"],
    "budget": ["budget", "financial", "presupuesto"],
}

# Extensiones de documentos descargables
DOWNLOADABLE_EXTENSIONS = (".pdf", ".docx", ".xlsx", ".zip", ".doc", ".xls", ".odt")


async def _find_subpage_urls(html: str, base_url: str) -> dict[str, str]:
    """Identifica URLs de sub-páginas relevantes en el HTML."""
    from urllib.parse import urljoin
    import re

    subpages = {}
    # Buscar todos los enlaces
    links = re.findall(r'href=["\']([^"\']+)["\']', html, re.IGNORECASE)

    for link in links:
        link_lower = link.lower()
        full_url = urljoin(base_url, link)

        for tipo, indicators in SUBPAGE_INDICATORS.items():
            if tipo in subpages:
                continue
            if any(ind in link_lower for ind in indicators):
                subpages[tipo] = full_url
                break

    return subpages


async def _find_document_urls(html: str, base_url: str) -> list[dict]:
    """Identifica URLs de documentos descargables."""
    from urllib.parse import urljoin
    import re

    docs = []
    links = re.findall(r'href=["\']([^"\']+)["\']', html, re.IGNORECASE)

    for link in links:
        if any(link.lower().endswith(ext) for ext in DOWNLOADABLE_EXTENSIONS):
            full_url = urljoin(base_url, link)
            filename = link.split("/")[-1].split("?")[0]

            # Determinar tipo
            link_lower = link.lower()
            tipo = "otro"
            for t, indicators in SUBPAGE_INDICATORS.items():
                if any(ind in link_lower for ind in indicators):
                    tipo = t
                    break

            docs.append({
                "nombre": filename,
                "tipo": tipo,
                "url_origen": full_url,
            })

    return docs[:10]  # Máximo 10 documentos


async def _download_documents(
    doc_urls: list[dict],
    conv_id: str,
) -> list[dict]:
    """Descarga documentos de la convocatoria (SKILL_EXTRACCION §3.3)."""
    docs_dir = os.path.join(DOCS_DIR, conv_id, "documentos")
    os.makedirs(docs_dir, exist_ok=True)

    downloaded = []
    total_bytes = 0
    max_bytes = 50 * 1024 * 1024  # 50MB

    # Priorizar: guidelines > template > evaluation > budget > faq > otro
    priority = {"guidelines": 0, "template": 1, "evaluation": 2, "budget": 3, "faq": 4, "otro": 5}
    doc_urls.sort(key=lambda d: priority.get(d["tipo"], 5))

    for doc in doc_urls:
        if total_bytes >= max_bytes:
            break

        try:
            async with httpx.AsyncClient(timeout=30.0, headers=HTTP_HEADERS) as http_client:
                response = await http_client.get(doc["url_origen"], follow_redirects=True)
                response.raise_for_status()

            content = response.content
            total_bytes += len(content)

            safe_name = f"{doc['tipo']}_{doc['nombre']}"
            safe_name = re.sub(r'[^\w\-_.]', '_', safe_name)
            path = os.path.join(docs_dir, safe_name)

            with open(path, "wb") as f:
                f.write(content)

            downloaded.append({
                "nombre": doc["nombre"],
                "tipo": doc["tipo"],
                "path_local": path,
                "url_origen": doc["url_origen"],
                "tamano_bytes": len(content),
            })
            logger.info(f"Descargado: {safe_name} ({len(content)} bytes)")

        except Exception as e:
            logger.warning(f"Error descargando {doc['nombre']}: {e}")

    return downloaded


async def nodo_extraer_documentos(state: AgentState) -> dict:
    """Extracción multi-fase de la convocatoria (SKILL_EXTRACCION §3)."""
    convocatoria = state["convocatoria_seleccionada"]
    url = str(convocatoria.url_convocatoria)

    try:
        # Fase A — Página principal
        html = await _fetch_url(url)
        contenido_principal = trafilatura.extract(
            html, include_links=True, include_tables=True, favor_recall=True
        ) or ""

        if len(contenido_principal) < 500:
            contenido_principal = html[:12000]

        # Fase B — Identificar y acceder sub-páginas (máx 5)
        subpages = await _find_subpage_urls(html, url)
        contenido_extra = {}

        for tipo, sub_url in list(subpages.items())[:5]:
            try:
                sub_html = await _fetch_url(sub_url)
                sub_content = trafilatura.extract(
                    sub_html, include_links=True, include_tables=True
                ) or ""
                if sub_content:
                    contenido_extra[tipo] = sub_content[:4000]
            except Exception as e:
                logger.warning(f"Error accediendo sub-página {tipo}: {e}")

        # Fase C — Identificar y descargar documentos
        doc_urls = await _find_document_urls(html, url)
        documentos_descargados = await _download_documents(doc_urls, convocatoria.id)

        # Fase D — Extracción con Claude
        prompt_parts = [
            f"URL: {url}",
            f"Entidad: {convocatoria.entidad}",
            f"\nCONTENIDO DE LA PÁGINA PRINCIPAL:\n{contenido_principal[:8000]}",
        ]

        if "guidelines" in contenido_extra:
            prompt_parts.append(f"\nCONTENIDO DE GUIDELINES:\n{contenido_extra['guidelines']}")
        if "evaluation" in contenido_extra:
            prompt_parts.append(f"\nCONTENIDO DE EVALUACIÓN:\n{contenido_extra['evaluation']}")
        for tipo, contenido in contenido_extra.items():
            if tipo not in ("guidelines", "evaluation"):
                prompt_parts.append(f"\nCONTENIDO ({tipo.upper()}):\n{contenido}")

        prompt_parts.extend([
            f"\nFecha de extracción: {datetime.now().isoformat()}",
            f"Score de coincidencia: {convocatoria.score_total}",
            f"Clasificación temática: {convocatoria.tematicas}",
        ])

        if documentos_descargados:
            docs_info = "\n".join(
                f"  - {d['nombre']} ({d['tipo']}, {d['tamano_bytes']} bytes)"
                for d in documentos_descargados
            )
            prompt_parts.append(f"\nDocumentos descargados:\n{docs_info}")

        result = call_claude(
            system_prompt=SYSTEM_EXTRAER,
            user_message="\n".join(prompt_parts),
        )

        datos = DatosConvocatoriaCompletos.model_validate_json(result)

        # Agregar info de documentos descargados
        datos.documentos_descargados = documentos_descargados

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
# (SKILL_EXTRACCION §7)
# ─────────────────────────────────────────────

def _calcular_completitud(datos: DatosConvocatoriaCompletos | None) -> int:
    """Calcula índice de completitud en % (SKILL_EXTRACCION §6.3)."""
    if not datos:
        return 0

    campos_principales = [
        datos.titulo_completo, datos.referencia_codigo,
        datos.entidad_financiadora, datos.programa_instrumento,
        datos.objetivos, datos.prioridades, datos.resultados_esperados,
        datos.paises_elegibles, datos.tipos_organizacion_elegibles,
        datos.requisitos_consorcio,
        datos.presupuesto_total_programa, datos.monto_minimo_proyecto,
        datos.monto_maximo_proyecto, datos.cofinanciamiento_porcentaje,
        datos.duracion_min_meses, datos.duracion_max_meses,
        datos.fecha_apertura, datos.fecha_cierre,
        datos.fecha_evaluacion_estimada, datos.fecha_notificacion_estimada,
        datos.documentos_requeridos, datos.criterios_evaluacion,
        datos.formato_aplicacion, datos.plataforma_envio,
        datos.email_contacto,
    ]

    no_null = sum(
        1 for c in campos_principales
        if c is not None and c != [] and c != ""
    )
    return round(no_null / len(campos_principales) * 100)


async def nodo_guardar_memoria(state: AgentState) -> dict:
    """Guarda datos en formato enriquecido (SKILL_EXTRACCION §7.1)."""
    datos = state.get("datos_completos")
    convocatoria = state["convocatoria_seleccionada"]
    completitud = _calcular_completitud(datos)

    # Estructura enriquecida
    memoria_entry = {
        "metadata": {
            "tipo": "convocatoria_seleccionada",
            "version_schema": "1.0",
            "timestamp_extraccion": datetime.now().isoformat(),
            "agente": "buscador_convocatorias",
            "completitud_porcentaje": completitud,
        },
        "contexto_busqueda": {
            "input_usuario": state["input_usuario"].model_dump(mode="json"),
            "clasificacion_tematica": state["clasificacion"].model_dump(mode="json"),
            "score_coincidencia": convocatoria.score_total,
        },
        "convocatoria": {
            "datos_basicos": convocatoria.model_dump(mode="json"),
            "datos_completos": datos.model_dump(mode="json") if datos else None,
        },
        "documentos": (
            datos.documentos_descargados if datos else []
        ),
    }

    os.makedirs(DOCS_DIR, exist_ok=True)
    output_path = os.path.join(
        DOCS_DIR,
        f"convocatoria_{convocatoria.id}_{date.today().isoformat()}.json",
    )
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(memoria_entry, f, ensure_ascii=False, indent=2, default=str)

    # ── Escritura RAG 2 niveles para memoria compartida ──
    datos_basicos = convocatoria.model_dump(mode="json")
    datos_full = datos.model_dump(mode="json") if datos else {}

    # Construir data section con tags y narrative_hints
    rag_data = {
        "convocatoria_seleccionada": {
            "tag": "convocatoria",
            "descripcion": f"Convocatoria seleccionada: {convocatoria.titulo} de {convocatoria.entidad}",
            "narrative_hint": "Usar como referencia principal de la convocatoria. Contiene titulo, entidad, fechas, montos y elegibilidad.",
            "valor": datos_basicos,
        },
        "clasificacion_tematica": {
            "tag": "tematicas",
            "descripcion": "Tematicas financiables identificadas para el problema del usuario",
            "narrative_hint": "Usar para alinear el proyecto con las prioridades del financiador. Vincula problema social con categorias de financiamiento.",
            "valor": state["clasificacion"].model_dump(mode="json") if state.get("clasificacion") else {},
        },
        "elegibilidad": {
            "tag": "elegibilidad",
            "descripcion": "Criterios de elegibilidad, paises elegibles y tipos de organizacion aceptados",
            "narrative_hint": "Verificar que la ONG cumpla todos los requisitos antes de formular. Usar en seccion de elegibilidad del formulario.",
            "valor": {
                "paises_elegibles": datos_full.get("paises_elegibles", datos_basicos.get("paises_elegibles", [])),
                "tipos_org_elegibles": datos_full.get("tipos_organizacion_elegibles", datos_basicos.get("tipos_org_elegibles", [])),
                "requisitos_consorcio": datos_full.get("requisitos_consorcio"),
                "criterios_exclusion": datos_full.get("criterios_exclusion", []),
            },
        },
        "financiamiento": {
            "tag": "montos",
            "descripcion": "Montos de subvencion, cofinanciamiento y duracion de la convocatoria",
            "narrative_hint": "Usar para dimensionar el presupuesto del proyecto. El cofinanciamiento define cuanto debe aportar la ONG.",
            "valor": {
                "monto_minimo": datos_full.get("monto_minimo_proyecto", datos_basicos.get("monto_minimo")),
                "monto_maximo": datos_full.get("monto_maximo_proyecto", datos_basicos.get("monto_maximo")),
                "moneda": datos_full.get("moneda", datos_basicos.get("moneda", "EUR")),
                "cofinanciamiento_pct": datos_full.get("cofinanciamiento_porcentaje", datos_basicos.get("cofinanciamiento_requerido")),
                "duracion_min_meses": datos_full.get("duracion_min_meses"),
                "duracion_max_meses": datos_full.get("duracion_max_meses"),
            },
        },
        "fechas_clave": {
            "tag": "fechas",
            "descripcion": "Fechas clave de la convocatoria: apertura, cierre, evaluacion",
            "narrative_hint": "Usar para planificar el cronograma de formulacion. La fecha de cierre es el deadline absoluto.",
            "valor": {
                "fecha_cierre": str(convocatoria.fecha_cierre),
                "fecha_apertura": str(convocatoria.fecha_apertura) if convocatoria.fecha_apertura else None,
                "fecha_evaluacion": str(datos.fecha_evaluacion_estimada) if datos and datos.fecha_evaluacion_estimada else None,
            },
        },
        "criterios_evaluacion": {
            "tag": "evaluacion",
            "descripcion": "Criterios de evaluacion de propuestas con ponderaciones",
            "narrative_hint": "Usar para priorizar secciones del documento. Las secciones con mayor ponderacion merecen mas profundidad.",
            "valor": datos_full.get("criterios_evaluacion", []),
        },
        "documentos_descargados": {
            "tag": "documentos",
            "descripcion": "Documentos de la convocatoria descargados localmente (guidelines, templates, anexos)",
            "narrative_hint": "Consultar estos documentos para requisitos detallados que no estan en el texto extraido.",
            "valor": datos_full.get("documentos_descargados", []),
        },
    }

    # Construir narrative summary pre-digerido
    cofin_text = f", cofinanciamiento {datos.cofinanciamiento_porcentaje}%" if datos and datos.cofinanciamiento_porcentaje else ""
    input_u = state.get("input_usuario")
    pais_text = input_u.pais if input_u else "N/D"

    rag_narrative = (
        f"La busqueda identifico la convocatoria '{convocatoria.titulo}' de {convocatoria.entidad} "
        f"como la mas compatible ({convocatoria.score_total * 100:.0f}% coincidencia) para un proyecto "
        f"en {pais_text}. Monto maximo: {monto_str}{cofin_text}. "
        f"Fecha limite: {convocatoria.fecha_cierre}. "
        f"Completitud de datos extraidos: {completitud}%. "
        f"{'Datos listos para formulacion.' if completitud >= 80 else 'Algunos campos requieren revision manual.'}"
    )

    rag_memory = {
        "agent_name": "Buscador de Convocatorias",
        "agent_description": (
            "Agente que busca y selecciona convocatorias de financiamiento internacional "
            "compatibles con un problema social descrito por el usuario. Identifica la "
            "convocatoria optima, extrae sus datos completos (montos, plazos, elegibilidad, "
            "criterios de evaluacion) y descarga los documentos. Buscar cuando se necesiten "
            "los datos de la convocatoria seleccionada, requisitos del financiador, montos "
            "de subvencion, criterios de elegibilidad, o documentos de referencia."
        ),
        "agent_role_tags": [
            "convocatoria", "financiador", "subvencion", "elegibilidad",
            "call for proposals", "grant", "cofinanciamiento", "criterios evaluacion",
            "fecha limite", "montos", "documentos convocatoria",
        ],
        "data": rag_data,
        "for_narrative_agent": {
            "placeholder": "{{CALL_FOR_PROPOSALS_DATA}}",
            "content": rag_narrative,
        },
        "trazabilidad": {
            "timestamp": datetime.now().isoformat(),
            "status": "completed" if completitud >= 60 else "partial",
            "confianza": "alta" if completitud >= 80 else ("media" if completitud >= 60 else "baja"),
            "limitaciones": campos_faltantes.strip() if campos_faltantes else "Ninguna",
            "fuentes": [
                {"descripcion": f"Convocatoria oficial de {convocatoria.entidad}: {convocatoria.url_convocatoria}"},
                {"descripcion": f"Busqueda tematica basada en descripcion del usuario sobre problema en {pais_text}"},
            ],
        },
    }

    # Guardar en memoria compartida (misma carpeta que otros agentes)
    memoria_dir = os.path.join(DATA_DIR, "memoria")
    os.makedirs(memoria_dir, exist_ok=True)
    rag_path = os.path.join(memoria_dir, "convocatoria_seleccionada.json")
    with open(rag_path, "w", encoding="utf-8") as f:
        json.dump(rag_memory, f, ensure_ascii=False, indent=2, default=str)
    logger.info("Memoria RAG 2 niveles escrita: %s", rag_path)

    # Mensaje final mejorado (SKILL_EXTRACCION §8)
    n_docs = len(datos.documentos_descargados) if datos else 0
    monto_str = f"{datos.monto_maximo_proyecto:,.0f} {datos.moneda}" if datos and datos.monto_maximo_proyecto else "N/D"
    cofin_str = f"{datos.cofinanciamiento_porcentaje}%" if datos and datos.cofinanciamiento_porcentaje else "N/D"

    campos_faltantes = ""
    if completitud < 80 and datos:
        faltantes = []
        if not datos.criterios_evaluacion:
            faltantes.append("Criterios de evaluación")
        if not datos.cofinanciamiento_porcentaje:
            faltantes.append("Cofinanciamiento requerido")
        if not datos.documentos_requeridos:
            faltantes.append("Documentos requeridos")
        if not datos.monto_maximo_proyecto:
            faltantes.append("Monto máximo")
        if faltantes:
            campos_faltantes = "\n\nCampos que requieren revisión manual:\n" + "\n".join(f"- {f}" for f in faltantes)

    # Nivel de completitud
    if completitud >= 80:
        nivel = "Extracción completa. Datos listos para formulación."
    elif completitud >= 60:
        nivel = "Extracción parcial. Algunos datos deberán completarse manualmente."
    else:
        nivel = "Extracción limitada. Se recomienda revisar los documentos descargados."

    msg = f"""## Convocatoria Guardada Exitosamente

**{convocatoria.titulo}**
Entidad: {convocatoria.entidad}
Fecha límite: {convocatoria.fecha_cierre}
Monto máximo: {monto_str} (cofinanciamiento: {cofin_str})
Coincidencia: {convocatoria.score_total * 100:.0f}%
Documentos descargados: {n_docs}
Completitud de datos: {completitud}%

{nivel}{campos_faltantes}

Datos guardados en: `{output_path}`

Los datos están listos para ser procesados por los agentes de
formulación de Formulador V4.

### ¿Siguiente paso?
- Escribe **"formular"** para iniciar la formulación del proyecto
- Escribe **"buscar"** para buscar otra convocatoria
- Escribe **"salir"** para terminar"""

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

    graph.add_node("recopilar_info", nodo_recopilar_info)
    graph.add_node("clasificar_temas", nodo_clasificar_temas)
    graph.add_node("escanear_entidades", nodo_escanear_entidades)
    graph.add_node("rankear_resultados", nodo_rankear)
    graph.add_node("presentar_lista", nodo_presentar_lista)
    graph.add_node("extraer_documentos", nodo_extraer_documentos)
    graph.add_node("guardar_memoria", nodo_guardar_memoria)

    graph.set_entry_point("recopilar_info")
    graph.add_conditional_edges("recopilar_info", router_recopilar)
    graph.add_edge("clasificar_temas", "escanear_entidades")
    graph.add_edge("escanear_entidades", "rankear_resultados")
    graph.add_edge("rankear_resultados", "presentar_lista")
    graph.add_conditional_edges("presentar_lista", router_seleccion)
    graph.add_edge("extraer_documentos", "guardar_memoria")
    graph.add_edge("guardar_memoria", END)

    return graph.compile()
