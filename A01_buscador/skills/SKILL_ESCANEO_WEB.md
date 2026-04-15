---
name: SKILL_ESCANEO_WEB
version: "1.0"
date: "2026-04-03"
author: "Herwig Borr"
agent: "buscador_convocatorias"
contexto: "Formulador V4 - Pipeline de búsqueda de convocatorias"
description: >
  Skill de escaneo web que accede a los portales de entidades financiadoras
  internacionales para identificar convocatorias abiertas. Define la estrategia
  de scraping por niveles, las reglas de extracción, el pre-filtrado de
  entidades por relevancia geográfica/temática, y el manejo de errores.
  Se activa en el Paso 3 del agente buscador, después de confirmar las
  temáticas con el usuario.
---

# SKILL: Escaneo Web de Entidades Financiadoras

## 1. Propósito

Acceder sistemáticamente a los portales web de las entidades financiadoras
de la base de datos, identificar convocatorias actualmente abiertas, y
extraer los datos básicos de cada una. Este skill maneja la complejidad
técnica del scraping y la diversidad de formatos de portales web.

---

## 2. Inputs Requeridos

| Input | Tipo | Fuente |
|-------|------|--------|
| `input_usuario` | InputUsuario | Estado del agente (Paso 1) |
| `clasificacion` | ClasificacionTematica | Estado del agente (Paso 2) |
| `ENTIDADES_DB` | list[EntidadFinanciadora] | Base de datos del agente |
| `fecha_actual` | date | Sistema |

---

## 3. Pre-filtrado de Entidades

Antes de escanear, reduce la lista de entidades para optimizar tiempo y
costos de API. Escanear las 70+ entidades completas es ineficiente; la
mayoría no serán relevantes para un problema específico.

### 3.1 Reglas de Pre-filtrado

**Filtro 1 — Geográfico (eliminatorio)**:
- Incluir si la cobertura de la entidad es "Global"
- Incluir si el país del usuario está en la lista de cobertura
- Incluir si la región del país está en la cobertura (ej: "LAC" incluye Bolivia)
- Excluir si la cobertura es una región sin relación (ej: excluir ADB si el país es Bolivia)

**Filtro 2 — Temático (priorizador, no eliminatorio)**:
- Prioridad Alta: Al menos 1 temática primaria coincide con el enfoque de la entidad
- Prioridad Media: Al menos 1 temática secundaria coincide
- Prioridad Baja: Sin coincidencia temática directa pero cobertura geográfica relevante
- No se excluye por temática porque las entidades pueden tener convocatorias fuera de su enfoque habitual

**Filtro 3 — Tipo de organización (informativo)**:
- Algunas entidades solo financian gobiernos (ej: bancos multilaterales)
- Marcar pero no excluir, porque pueden tener ventanas para sociedad civil

### 3.2 Mapeo Región-País

Para el filtro geográfico, usa estas agrupaciones:

| Código Región | Países incluidos |
|---------------|-----------------|
| LAC | Todos los países de América Latina y el Caribe |
| SSA | Países del África Subsahariana |
| MENA | Medio Oriente y Norte de África |
| SA | Sur de Asia (India, Bangladesh, Nepal, Sri Lanka, Pakistán, etc.) |
| SEA | Sudeste Asiático |
| ECA | Europa del Este y Asia Central |
| Pacific | Islas del Pacífico |
| Global | Todos los países |
| EU-Neighbourhood | Países vecinos de la UE (Balcanes, Turquía, Norte de África, etc.) |

### 3.3 Resultado del Pre-filtrado

Después de filtrar, el agente debe reportar internamente:
- Total de entidades en la base: N
- Entidades relevantes a escanear: M
- Entidades excluidas por geografía: X
- Orden de escaneo: Prioridad Alta primero, luego Media, luego Baja

Objetivo: reducir de 70+ entidades a 15-30 entidades relevantes.

---

## 4. Estrategia de Escaneo por Niveles

No todos los portales web son iguales. Usa la estrategia apropiada
según la complejidad del sitio.

### Nivel 1 — APIs Oficiales (preferido, más rápido y fiable)

Algunas entidades exponen APIs REST o feeds estructurados. Úsalos
siempre que existan:

| Entidad | Tipo de API | Endpoint / Recurso |
|---------|------------|---------------------|
| EU Funding & Tenders | REST API | `https://api.tech.ec.europa.eu/search-api/prod/rest/search` |
| UNDP Procurement | Atom/RSS | `https://procurement-notices.undp.org/rss.aspx` |
| USAID | REST API | `https://results.usaid.gov/api/` |
| World Bank | REST API | `https://search.worldbank.org/api/v2/` |
| DevEx | Semi-estructurado | `https://www.devex.com/funding` (requiere parsing) |
| FundsforNGOs | Newsletter | No tiene API pública, usar scraping nivel 2 |

Para la API de EU Funding & Tenders (la más relevante para muchos países):
```
Parámetros clave:
- query: palabras clave temáticas
- status: OPEN (solo convocatorias abiertas)
- countries: código ISO del país
- programmePeriod: 2021-2027
```

### Nivel 2 — Scraping con Trafilatura (la mayoría de sitios)

Para sitios web estáticos o semi-estáticos:

1. **Fetch**: HTTP GET con `httpx` (async, timeout 30s, follow redirects)
2. **Extract**: `trafilatura.extract(html, include_links=True)` para
   obtener texto limpio con enlaces
3. **Analyze**: Enviar el contenido extraído a Claude para identificar
   convocatorias

**Configuración de trafilatura**:
```python
contenido = trafilatura.extract(
    html,
    include_links=True,      # Mantener URLs
    include_tables=True,     # Tablas con datos de convocatorias
    favor_recall=True,       # Extraer más contenido (mejor para portales)
    target_language=None,    # No filtrar por idioma
)
```

**Headers HTTP recomendados**:
```python
headers = {
    "User-Agent": "FormuladorV4-Bot/1.0 (research; funding-search)",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en,es,fr",
}
```

### Nivel 3 — Claude como Parser Inteligente (último recurso)

Para sitios JavaScript-heavy (React/Angular/Vue) donde trafilatura no
funciona:

1. Intentar obtener el HTML raw completo
2. Enviar hasta 12,000 tokens del HTML a Claude con instrucciones de extracción
3. Claude identifica convocatorias incluso en HTML semi-estructurado

Usar este nivel solo cuando el Nivel 2 retorna contenido vacío o
irrelevante. Es el más costoso en tokens.

---

## 5. Reglas de Extracción por Convocatoria

Para cada convocatoria identificada en una página, extrae estos campos:

### 5.1 Campos Obligatorios

| Campo | Tipo | Regla de Extracción |
|-------|------|---------------------|
| `titulo` | str | Título completo de la convocatoria, en su idioma original |
| `url_convocatoria` | URL | URL directa a la página de la convocatoria (no la página de listado) |
| `fecha_cierre` | date | Fecha límite de aplicación. Si solo indica mes, usar último día del mes |
| `entidad` | str | Nombre de la entidad financiadora |
| `resumen` | str | 1-2 frases describiendo el objetivo de la convocatoria |

### 5.2 Campos Deseables

| Campo | Tipo | Regla si no está disponible |
|-------|------|---------------------------|
| `monto_minimo` | float | null |
| `monto_maximo` | float | null |
| `moneda` | str | Inferir: EU→EUR, USAID→USD, UK→GBP. Default: EUR |
| `tematicas` | list[str] | Inferir del título y resumen usando taxonomía T01-T20 |
| `paises_elegibles` | list[str] | Si no se especifica, asumir ["global"] |
| `tipos_org_elegibles` | list[str] | Si no se especifica, dejar lista vacía |
| `fecha_apertura` | date | null si no disponible |

### 5.3 Reglas de Validación de Extracción

Después de extraer, valida cada convocatoria:

| Validación | Regla | Acción |
|------------|-------|--------|
| Fecha de cierre | Debe ser posterior a hoy | Descartar si ya cerró |
| URL | Debe ser una URL válida y accesible | Marcar como "no verificada" si falla |
| Título | No vacío, mínimo 10 caracteres | Descartar si no tiene título |
| Duplicados | Mismo título + misma entidad | Mantener solo la primera |
| Idioma | Cualquier idioma es válido | No filtrar por idioma |

---

## 6. Gestión de Concurrencia y Rate Limiting

### 6.1 Control de Concurrencia

```
Máximo 5 requests HTTP simultáneos (semáforo asyncio)
Razón: Evitar ser bloqueado por los servidores y respetar recursos
```

### 6.2 Rate Limiting por Dominio

| Tipo de sitio | Pausa entre requests |
|---------------|---------------------|
| APIs oficiales | 0.5 segundos |
| Sitios gubernamentales | 2 segundos |
| ONGs y fundaciones | 1 segundo |
| Agregadores (DevEx, FundsforNGOs) | 3 segundos |

### 6.3 Retry Logic

```
Máximo 3 intentos por entidad
Backoff exponencial: 2s, 4s, 8s
Si falla después de 3 intentos: registrar error y continuar
No bloquear el escaneo completo por una entidad fallida
```

---

## 7. Manejo de Errores

| Error | Causa probable | Acción |
|-------|---------------|--------|
| HTTP 403 Forbidden | Bot bloqueado | Registrar, saltar entidad, reportar al usuario |
| HTTP 404 Not Found | URL cambió | Registrar, intentar URL base de la entidad |
| HTTP 429 Too Many Requests | Rate limited | Esperar 60s, reintentar 1 vez |
| HTTP 500+ | Servidor caído | Registrar, saltar entidad |
| Timeout (>30s) | Sitio lento | Registrar, saltar entidad |
| Contenido vacío | JavaScript-heavy | Intentar Nivel 3 (Claude parser) |
| SSL Error | Certificado expirado | Intentar con `verify=False`, advertir |
| Encoding Error | Charset no estándar | Forzar UTF-8 con fallback a latin-1 |

Al final del escaneo, reportar al usuario:
- Entidades escaneadas exitosamente: N
- Entidades con error (y cuáles): M
- Convocatorias encontradas (antes del ranking): X

---

## 8. Prompt para Claude (Análisis de Contenido Web)

Cuando envías contenido web a Claude para análisis, usa este prompt
estructurado:

```
Eres un investigador de convocatorias de financiamiento internacional.
Analiza el siguiente contenido extraído de la página web de {entidad_nombre}
({entidad_sigla}).

TU TAREA:
Identifica TODAS las convocatorias de financiamiento que estén
actualmente abiertas (fecha de cierre posterior a {fecha_hoy}).

FILTROS:
- País objetivo: {pais}
- Temáticas relevantes: {lista_tematicas}
- Palabras clave: {lista_keywords}
- Tipo de organización: {tipo_org}

CONTENIDO WEB:
{contenido_extraido}

INSTRUCCIONES:
1. Si encuentras convocatorias abiertas relevantes, devuelve un JSON
   array con los datos de cada una.
2. Si no hay convocatorias abiertas o ninguna es relevante, devuelve: []
3. NO inventes convocatorias. Solo reporta las que aparecen en el contenido.
4. Si una fecha no es clara, extrae lo que puedas y marca como aproximada.
5. Las URLs deben ser completas (absolutas, no relativas).

Responde SOLO con el JSON array, sin texto adicional.
```

---

## 9. Output Schema

El escaneo produce una lista de `ConvocatoriaEncontrada` (sin scores,
esos se calculan en el Paso 4):

```json
[
  {
    "id": "EU-001",
    "titulo": "...",
    "entidad": "Unión Europea - EuropeAid",
    "sigla_entidad": "EU",
    "url_convocatoria": "https://...",
    "fecha_cierre": "2026-06-30",
    "monto_minimo": 100000,
    "monto_maximo": 500000,
    "moneda": "EUR",
    "tematicas": ["agua_saneamiento_higiene", "salud_bienestar"],
    "paises_elegibles": ["Bolivia", "Peru", "Ecuador"],
    "tipos_org_elegibles": ["ong", "consorcio"],
    "resumen": "Convocatoria para proyectos de acceso a agua potable..."
  }
]
```

---

## 10. Optimización de Costos

El escaneo es la fase más costosa en tokens de API. Estrategias para
minimizar costos:

1. **Cachear resultados**: Guardar en Redis con TTL de 24 horas por entidad.
   Si el mismo usuario o otro busca temáticas similares en el mismo día,
   reutilizar el cache.
2. **Modelo por nivel**: Usar Claude Haiku para pre-análisis rápido
   ("¿tiene esta página convocatorias abiertas? sí/no"), y Sonnet solo
   para la extracción detallada cuando Haiku dice "sí".
3. **Truncar inteligentemente**: Enviar máximo 8,000 tokens de contenido
   por página. Si la página es más larga, enviar la sección de
   "calls for proposals" / "convocatorias" / "funding opportunities".
4. **Pre-filtrado agresivo**: Un buen pre-filtrado geográfico reduce
   de 70 a 15-25 entidades, cortando costos a menos de un tercio.
