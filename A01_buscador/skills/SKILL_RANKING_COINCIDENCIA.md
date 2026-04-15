---
name: SKILL_RANKING_COINCIDENCIA
version: "1.0"
date: "2026-04-03"
author: "Herwig Borr"
agent: "buscador_convocatorias"
contexto: "Formulador V4 - Pipeline de búsqueda de convocatorias"
description: >
  Skill de ranking que calcula el porcentaje de coincidencia entre las
  convocatorias encontradas y el problema/contexto del usuario. Usa un modelo
  de scoring ponderado con 5 dimensiones (temática, geográfica, organización,
  temporal, presupuesto) para ordenar las convocatorias de mayor a menor
  relevancia. Se activa en el Paso 4 del agente buscador.
---

# SKILL: Ranking y Cálculo de Coincidencia

## 1. Propósito

Calcular un score de coincidencia objetivo para cada convocatoria encontrada,
considerando múltiples dimensiones de compatibilidad con el problema y
contexto del usuario. El ranking resultante permite al usuario tomar una
decisión informada sobre qué convocatoria perseguir.

---

## 2. Inputs Requeridos

| Input | Tipo | Fuente |
|-------|------|--------|
| `convocatorias_encontradas` | list[ConvocatoriaEncontrada] | Paso 3 (escaneo) |
| `input_usuario` | InputUsuario | Estado del agente |
| `clasificacion` | ClasificacionTematica | Estado del agente |
| `fecha_actual` | date | Sistema |

---

## 3. Modelo de Scoring Ponderado

### 3.1 Las 5 Dimensiones

| Dimensión | Peso | Justificación |
|-----------|------|---------------|
| Coincidencia Temática | **40%** | La temática es el factor más determinante para la elegibilidad |
| Elegibilidad Geográfica | **25%** | Sin elegibilidad geográfica, no hay posibilidad |
| Tipo de Organización | **15%** | Criterio eliminatorio si no coincide |
| Ventana Temporal | **10%** | Más tiempo = mejor preparación de propuesta |
| Rango de Presupuesto | **10%** | Alineación de montos reduce riesgo de rechazo |

**Total: 100%**

### 3.2 Fórmula General

```
Score_Total = (S_temático × 0.40) + (S_geográfico × 0.25) +
              (S_organización × 0.15) + (S_temporal × 0.10) +
              (S_presupuesto × 0.10)
```

Cada sub-score va de 0.0 a 1.0. El score total resultante también va de
0.0 a 1.0 y se presenta al usuario como porcentaje (× 100).

---

## 4. Cálculo Detallado por Dimensión

### 4.1 Score Temático (40%)

Compara las temáticas del usuario (primarias + secundarias) con las
temáticas de la convocatoria.

**Algoritmo**:
```
temas_usuario = {primarias} ∪ {secundarias}
temas_convocatoria = {temáticas extraídas de la convocatoria}

Si temas_convocatoria está vacío:
    score = 0.3  (parcial: no pudimos determinar, no penalizar totalmente)

Si no:
    coincidencias_primarias = |{primarias} ∩ temas_convocatoria|
    coincidencias_secundarias = |{secundarias} ∩ temas_convocatoria|

    # Las primarias valen el doble que las secundarias
    score_bruto = (coincidencias_primarias × 2 + coincidencias_secundarias) /
                  (len(primarias) × 2 + len(secundarias))

    score = min(score_bruto, 1.0)
```

**Tabla de referencia rápida**:

| Situación | Score |
|-----------|-------|
| Todas las primarias coinciden + alguna secundaria | 0.85 - 1.0 |
| Al menos 1 primaria coincide | 0.50 - 0.80 |
| Solo secundarias coinciden | 0.20 - 0.45 |
| Ninguna coincide pero temáticas no determinadas | 0.30 |
| Ninguna coincide y temáticas claras | 0.0 |

**Matching de temáticas**: La comparación no es solo por código exacto.
Aplica estas reglas de matching flexible:

| Temática usuario | También coincide con |
|-----------------|---------------------|
| cambio_climatico_ambiente | biodiversidad_conservacion, energia_renovable |
| seguridad_alimentaria | agricultura_sostenible |
| salud_bienestar | agua_saneamiento_higiene |
| igualdad_genero | justicia_social_pobreza |
| proteccion_infancia_juventud | educacion_formacion |
| migracion_refugiados | paz_seguridad_conflictos |
| desarrollo_economico_empleo | economia_social_solidaria |

Estas coincidencias flexibles cuentan como 0.5 en lugar de 1.0 al
calcular la intersección.

### 4.2 Score Geográfico (25%)

Verifica si el país del usuario es elegible para la convocatoria.

**Algoritmo**:
```
paises_elegibles = convocatoria.paises_elegibles (en minúsculas)
pais_usuario = input_usuario.pais (en minúsculas)

Si "global" o "worldwide" o "all countries" en paises_elegibles:
    score = 0.85  (no 1.0 porque "global" a veces tiene excepciones)

Si pais_usuario está explícitamente listado:
    score = 1.0  (máxima certeza)

Si la región del país está listada (ej: "Latin America" y el país es Bolivia):
    score = 0.90

Si un país vecino o de la misma subregión está listado pero no el país exacto:
    score = 0.40  (posible pero no confirmado)

Si ninguna coincidencia:
    score = 0.0  (eliminatorio en la práctica)
```

**Mapeo País → Región** (para matching regional):

| País (ejemplo) | Subregión | Región |
|----------------|-----------|--------|
| Bolivia | Andean | Latin America and Caribbean |
| Senegal | West Africa | Sub-Saharan Africa |
| Bangladesh | South Asia | Asia |
| Ukraine | Eastern Europe | Europe and Central Asia |

### 4.3 Score de Tipo de Organización (15%)

Verifica si el tipo de organización del usuario es elegible.

**Algoritmo**:
```
tipos_elegibles = convocatoria.tipos_org_elegibles (en minúsculas)
tipo_usuario = input_usuario.tipo_organizacion.value

Si tipos_elegibles está vacío (no especificado):
    score = 0.70  (probablemente abierto, pero no confirmado)

Si tipo_usuario está en tipos_elegibles:
    score = 1.0

Si "consorcio" está en tipos_elegibles Y tipo_usuario ≠ "consorcio":
    score = 0.60  (puede participar como socio en un consorcio)

Si tipo_usuario NO está en tipos_elegibles:
    score = 0.0  (eliminatorio)
```

**Mapeo de equivalencias de tipos de organización**:

| Término en convocatoria | Equivale a |
|------------------------|------------|
| NGO, CSO, civil society | ong |
| academic institution, university, research | universidad |
| local authority, municipality, subnational | gobierno_local |
| social enterprise, B-corp | empresa_social |
| consortium, partnership | consorcio |
| any legal entity | todos los tipos |

### 4.4 Score Temporal (10%)

Evalúa cuánto tiempo queda para preparar la propuesta. Más tiempo es
mejor porque las propuestas de cooperación internacional requieren
preparación sustancial.

**Algoritmo**:
```
dias_restantes = (convocatoria.fecha_cierre - fecha_actual).days

Si dias_restantes > 90:  score = 1.0    (excelente: más de 3 meses)
Si dias_restantes > 60:  score = 0.85   (bueno: 2-3 meses)
Si dias_restantes > 45:  score = 0.70   (aceptable: 6-9 semanas)
Si dias_restantes > 30:  score = 0.50   (ajustado: 1-2 meses)
Si dias_restantes > 14:  score = 0.30   (urgente: 2-4 semanas)
Si dias_restantes > 7:   score = 0.15   (muy urgente: 1-2 semanas)
Si dias_restantes > 0:   score = 0.05   (prácticamente imposible)
Si dias_restantes <= 0:  score = 0.0    (cerrada, descartar)
```

**Nota contextual**: Formulador V4 puede acelerar la preparación de
propuestas, pero incluso con IA, una propuesta seria requiere al menos
2-3 semanas de trabajo (recopilar datos, cartas de socios, presupuesto
detallado, etc.).

### 4.5 Score de Presupuesto (10%)

Evalúa si el rango de presupuesto del usuario encaja con los montos
de la convocatoria.

**Algoritmo**:
```
Si el usuario NO especificó presupuesto:
    score = 0.50  (neutro, no penalizar ni premiar)

Si la convocatoria NO especifica montos:
    score = 0.50  (neutro)

Si ambos tienen datos:
    Si presupuesto_usuario_max <= convocatoria.monto_maximo
       AND presupuesto_usuario_min >= convocatoria.monto_minimo:
        score = 1.0  (encaje perfecto)

    Si presupuesto_usuario_max <= convocatoria.monto_maximo:
        score = 0.80  (el usuario pide menos del máximo, bueno)

    Si presupuesto_usuario_min > convocatoria.monto_maximo:
        score = 0.10  (el usuario necesita más de lo que ofrece la convocatoria)

    Si presupuesto_usuario_max > convocatoria.monto_maximo × 1.5:
        score = 0.20  (el usuario pide mucho más, poco probable)

    Default:
        score = 0.50
```

**Conversión de monedas**: Si las monedas difieren, usa tasas
aproximadas para la comparación. No necesita ser precisa al centavo,
solo determinar si los rangos son compatibles.

---

## 5. Post-procesamiento del Ranking

### 5.1 Filtrado Post-Score

Después de calcular todos los scores:

1. **Eliminar score = 0.0 en geográfico**: Si el país no es elegible, la
   convocatoria no tiene sentido. Eliminar del listado final.
2. **Eliminar score = 0.0 en organización**: Si el tipo de organización
   no es elegible, eliminar.
3. **Eliminar fecha cerrada**: Si score_temporal = 0.0, eliminar.
4. **Umbral mínimo**: Eliminar convocatorias con score_total < 0.10
   (menos del 10% de coincidencia no aporta valor).

### 5.2 Ordenamiento

Ordenar por `score_total` descendente. En caso de empate, desempatar por:
1. Score temático (mayor primero)
2. Score temporal (mayor primero, más tiempo disponible)
3. Score presupuesto (mayor primero)

### 5.3 Límite de Resultados

- Presentar máximo **20 convocatorias** al usuario
- Si hay más de 20, las restantes se guardan internamente pero no se
  muestran (el usuario puede pedir "ver más" si lo desea)
- Si hay 0 resultados, reportar y sugerir alternativas (ver sección 7)

---

## 6. Formato de Presentación al Usuario

### 6.1 Tabla Principal

```
## Convocatorias Encontradas

📊 Resumen de búsqueda:
- Entidades escaneadas: {N_escaneadas}
- Convocatorias identificadas: {N_total}
- Convocatorias relevantes (filtradas): {N_filtradas}
- Entidades con errores de acceso: {N_errores} {lista si >0}

| #  | Convocatoria              | Entidad | Cierre     | Monto máx    | Match |
|----|--------------------------|---------|------------|--------------|-------|
| 1  | {titulo truncado 45ch}   | {sigla} | {YYYY-MM-DD} | {monto moneda} | {XX%} |
| 2  | ...                      | ...     | ...        | ...          | ...   |

💡 Detalle de coincidencia de las top 3:
#1 — {titulo}
   Temática: {score_t}% | País: {score_g}% | Org: {score_o}% |
   Tiempo: {score_tmp}% | Presupuesto: {score_p}%
   URL: {url}

#2 — ...

### Opciones:
→ Escribe el **número** de la convocatoria que te interesa
→ Escribe **"auto"** para seleccionar la #1 ({titulo corto})
→ Escribe **"ninguna"** para terminar sin seleccionar
→ Escribe **"más"** para ver más detalles de cualquier convocatoria
```

### 6.2 Código de Colores por Score (si la interfaz lo permite)

| Rango Score | Indicador | Significado |
|-------------|-----------|-------------|
| 80-100% | 🟢 | Alta coincidencia, muy recomendable |
| 60-79% | 🟡 | Buena coincidencia, vale la pena revisar |
| 40-59% | 🟠 | Coincidencia parcial, revisar con cuidado |
| 20-39% | 🔴 | Baja coincidencia, solo si no hay mejores opciones |
| <20% | ⚫ | No recomendado (no debería mostrarse normalmente) |

---

## 7. Escenario: Sin Resultados

Si después del escaneo y ranking no hay convocatorias con score > 0.10:

```
No encontré convocatorias abiertas que coincidan suficientemente
con tu búsqueda. Esto puede deberse a:

1. No hay convocatorias abiertas en este momento para tu país/temática
2. Las entidades relevantes no tienen portales accesibles actualmente
3. Las convocatorias pueden estar en fase de pre-anuncio

🔄 Sugerencias:
- Ampliar las temáticas secundarias (actualmente: {lista})
- Considerar temáticas relacionadas: {sugerencias}
- Revisar convocatorias que abren periódicamente:
  - EU: suele abrir rondas en Q1 y Q3
  - USAID: convocatorias rolling en muchos programas
  - GEF Small Grants: ciclos anuales por país
- Suscribirse a alertas de: DevEx, FundsforNGOs, EU portal

¿Quieres que amplíe la búsqueda con temáticas diferentes?
```

---

## 8. Validación del Output

| Criterio | Regla | Acción si falla |
|----------|-------|-----------------|
| Scores en rango | Todos entre 0.0 y 1.0 | Cortar a límites |
| Score total = suma ponderada | Verificar cálculo | Recalcular |
| Sin convocatorias cerradas | fecha_cierre > hoy | Eliminar |
| Sin duplicados | titulo + entidad único | Mantener mayor score |
| Orden correcto | Descendente por score_total | Reordenar |
| Máximo 20 presentados | Contar lista final | Truncar |

---

## 9. Output Schema

Lista ordenada de `ConvocatoriaEncontrada` con scores calculados:

```json
[
  {
    "id": "EU-001",
    "titulo": "...",
    "entidad": "...",
    "sigla_entidad": "EU",
    "url_convocatoria": "https://...",
    "fecha_cierre": "2026-06-30",
    "monto_maximo": 500000,
    "moneda": "EUR",
    "tematicas": ["agua_saneamiento_higiene"],
    "paises_elegibles": ["Bolivia"],
    "tipos_org_elegibles": ["ong"],
    "resumen": "...",
    "score_tematico": 0.85,
    "score_geografico": 1.0,
    "score_organizacion": 1.0,
    "score_temporal": 0.70,
    "score_presupuesto": 0.80,
    "score_total": 0.88
  }
]
```
