---
name: SKILL_CLASIFICACION_TEMATICA
version: "1.0"
date: "2026-04-03"
author: "Herwig Borr"
agent: "buscador_convocatorias"
contexto: "Formulador V4 - Pipeline de búsqueda de convocatorias"
description: >
  Skill de clasificación que transforma la descripción de un problema social,
  ambiental o económico proporcionado por el usuario en temáticas estándar
  utilizadas por entidades financiadoras internacionales. Aplica taxonomía
  PCM/cooperación internacional para mapear problemas reales a categorías
  de financiamiento. Este skill se activa en el Paso 2 del agente buscador,
  después de recopilar la información del usuario.
---

# SKILL: Clasificación Temática de Problemas en Categorías Financiables

## 1. Propósito

Transformar una descripción libre de un problema social/ambiental/económico
en una clasificación estructurada de temáticas que las entidades financiadoras
internacionales utilizan para categorizar sus convocatorias. Esta clasificación
es crítica porque determina la precisión de toda la búsqueda posterior.

---

## 2. Inputs Requeridos

| Input | Tipo | Obligatorio | Fuente |
|-------|------|-------------|--------|
| `descripcion_problema` | str | Sí | Usuario (Paso 1) |
| `pais` | str | Sí | Usuario (Paso 1) |
| `region_subnacional` | str | No | Usuario (Paso 1) |
| `tipo_organizacion` | enum | Sí | Usuario (Paso 1) |
| `presupuesto_estimado` | float | No | Usuario (Paso 1) |

### Validación de Inputs

Antes de clasificar, verifica que:
- La descripción del problema tenga al menos 30 palabras. Si tiene menos,
  solicita al usuario que amplíe con preguntas guía:
  - ¿A quién afecta este problema? (población objetivo)
  - ¿Cuál es la causa principal?
  - ¿Qué consecuencias tiene si no se resuelve?
  - ¿Existe alguna intervención previa?
- El país sea un país reconocido (no regiones genéricas como "África")
- El tipo de organización sea uno de los valores válidos del enum

---

## 3. Taxonomía de Temáticas Financiables

### 3.1 Catálogo Maestro (20 temáticas)

Cada temática tiene un código, nombre, definición operativa y palabras
clave asociadas. Usa esta tabla como referencia de clasificación:

### T01 - Derechos Humanos y Gobernanza Democrática
- **Definición**: Fortalecimiento de instituciones democráticas, estado de
  derecho, participación ciudadana, transparencia, anticorrupción, acceso
  a justicia, libertad de prensa y expresión.
- **Palabras clave**: democracia, transparencia, anticorrupción, justicia,
  derechos civiles, participación ciudadana, rendición de cuentas,
  sociedad civil, gobernanza, estado de derecho, libertad de prensa
- **Financiadores típicos**: EU, USAID, Open Society, UNDEF, Ford Foundation

### T02 - Igualdad de Género y Empoderamiento de la Mujer
- **Definición**: Eliminación de brechas de género, violencia basada en
  género, participación económica y política de mujeres, salud sexual
  y reproductiva, masculinidades positivas.
- **Palabras clave**: género, mujer, feminismo, violencia de género,
  empoderamiento, brecha salarial, participación política, salud
  reproductiva, masculinidades, igualdad
- **Financiadores típicos**: UN Women, Spotlight Initiative, SIDA, Ford Foundation

### T03 - Cambio Climático y Medio Ambiente
- **Definición**: Mitigación y adaptación al cambio climático, reducción
  de emisiones, gestión de recursos naturales, contaminación, economía
  circular, transición verde.
- **Palabras clave**: clima, emisiones, carbono, deforestación,
  contaminación, reciclaje, economía circular, NDC, Acuerdo de París,
  transición energética, huella ecológica
- **Financiadores típicos**: GCF, GEF, IKI, Bezos Earth Fund, EU LIFE

### T04 - Seguridad Alimentaria y Nutrición
- **Definición**: Acceso a alimentos, hambruna, malnutrición, cadenas de
  valor alimentarias, sistemas alimentarios sostenibles, soberanía
  alimentaria.
- **Palabras clave**: hambre, alimentación, nutrición, malnutrición,
  desnutrición, seguridad alimentaria, cadena alimentaria, hambruna,
  soberanía alimentaria, bancos de alimentos
- **Financiadores típicos**: FAO, WFP, GAFSP, IFAD, Bill & Melinda Gates

### T05 - Agua, Saneamiento e Higiene (WASH)
- **Definición**: Acceso a agua potable, saneamiento básico, gestión de
  recursos hídricos, higiene comunitaria, infraestructura hídrica.
- **Palabras clave**: agua, saneamiento, higiene, letrina, potabilización,
  alcantarillado, recurso hídrico, cuenca, lavado de manos, WASH
- **Financiadores típicos**: UNICEF, Hilton Foundation, World Bank, BID

### T06 - Salud y Bienestar
- **Definición**: Acceso a servicios de salud, enfermedades transmisibles
  y no transmisibles, salud mental, salud materna e infantil,
  fortalecimiento de sistemas de salud.
- **Palabras clave**: salud, hospital, enfermedad, vacunación, salud
  mental, epidemia, maternal, infantil, VIH, tuberculosis, malaria,
  sistema sanitario, cobertura universal
- **Financiadores típicos**: GFATM, WHO, GAVI, Wellcome Trust, Gates Foundation

### T07 - Educación y Formación Profesional
- **Definición**: Acceso a educación, calidad educativa, educación técnica
  y profesional, alfabetización, educación inclusiva, formación docente,
  educación digital.
- **Palabras clave**: educación, escuela, formación, alfabetización,
  capacitación, docente, currículo, TVET, educación técnica, beca,
  aprendizaje, competencias
- **Financiadores típicos**: GPE, UNESCO, Hewlett Foundation, Mastercard Foundation

### T08 - Protección de la Infancia y Juventud
- **Definición**: Derechos del niño, protección contra abuso y explotación,
  trabajo infantil, niños en conflicto, justicia juvenil, desarrollo
  de primera infancia.
- **Palabras clave**: niño, infancia, juventud, protección infantil,
  trabajo infantil, explotación, primera infancia, adolescente, huérfano,
  justicia juvenil
- **Financiadores típicos**: UNICEF, Global Fund for Children, Oak Foundation, Kellogg

### T09 - Migración, Refugiados y Desplazados
- **Definición**: Protección de refugiados, integración de migrantes,
  desplazamiento forzado, trata de personas, remesas, diáspora,
  migración climática.
- **Palabras clave**: migración, refugiado, desplazado, asilo, trata,
  frontera, integración, diáspora, remesas, migración climática,
  retorno voluntario
- **Financiadores típicos**: UNHCR, IOM, IKEA Foundation, EU Trust Fund África

### T10 - Desarrollo Económico Local y Empleo
- **Definición**: Empleo digno, emprendimiento, MIPYMES, inclusión
  financiera, economía local, empleo juvenil, mercados laborales.
- **Palabras clave**: empleo, emprendimiento, PYME, microcrédito,
  inclusión financiera, mercado laboral, productividad, innovación,
  economía local, empleo juvenil
- **Financiadores típicos**: ILO, BID, Mastercard Foundation, AECF

### T11 - Agricultura Sostenible y Desarrollo Rural
- **Definición**: Agricultura familiar, agroecología, cadenas de valor
  agrícolas, acceso a mercados, desarrollo territorial rural,
  ganadería sostenible.
- **Palabras clave**: agricultura, rural, campesino, agroecología, riego,
  cosecha, semilla, ganadería, cadena de valor agrícola, cooperativa
  agrícola, tierra
- **Financiadores típicos**: IFAD, FAO, GIZ, World Bank

### T12 - Energía Renovable y Acceso a Energía
- **Definición**: Electrificación rural, energía solar/eólica, eficiencia
  energética, cocinas mejoradas, mini-redes, transición energética justa.
- **Palabras clave**: energía, solar, eólica, electrificación, cocina
  mejorada, mini-red, biomasa, eficiencia energética, acceso energético
- **Financiadores típicos**: GCF, CIF, IRENA, Rockefeller Foundation

### T13 - Reducción de Riesgos de Desastres y Resiliencia
- **Definición**: Preparación ante desastres, alerta temprana, resiliencia
  comunitaria, reconstrucción post-desastre, gestión de riesgos,
  adaptación climática local.
- **Palabras clave**: desastre, inundación, sequía, terremoto, resiliencia,
  alerta temprana, gestión de riesgos, reconstrucción, emergencia,
  preparación
- **Financiadores típicos**: CERF, Adaptation Fund, START Network, DG ECHO

### T14 - Paz, Seguridad y Resolución de Conflictos
- **Definición**: Construcción de paz, reconciliación, mediación, desarme,
  prevención de conflictos, justicia transicional, seguridad ciudadana.
- **Palabras clave**: paz, conflicto, reconciliación, mediación, desarme,
  violencia, seguridad, justicia transicional, posconflicto, diálogo
- **Financiadores típicos**: UN Peacebuilding Fund, USAID, EU, SIDA

### T15 - Inclusión Digital y Tecnología para el Desarrollo
- **Definición**: Brecha digital, alfabetización digital, gobierno
  electrónico, datos abiertos, tecnología apropiada, innovación social
  tecnológica.
- **Palabras clave**: digital, tecnología, internet, conectividad, datos,
  innovación, brecha digital, e-gobierno, TIC, inteligencia artificial,
  software
- **Financiadores típicos**: USAID, Omidyar Network, Rockefeller Foundation

### T16 - Economía Social y Solidaria
- **Definición**: Cooperativas, empresas sociales, comercio justo, finanzas
  solidarias, economía circular comunitaria, impacto social.
- **Palabras clave**: cooperativa, economía social, comercio justo,
  empresa social, solidario, impacto social, microfinanzas, economía
  circular
- **Financiadores típicos**: Skoll Foundation, BID, Hivos

### T17 - Cultura, Patrimonio y Diversidad Cultural
- **Definición**: Preservación del patrimonio, industrias culturales,
  diálogo intercultural, derechos culturales, lenguas indígenas,
  expresiones artísticas.
- **Palabras clave**: cultura, patrimonio, arte, indígena, intercultural,
  lengua, museo, tradición, identidad cultural, diversidad
- **Financiadores típicos**: UNESCO, EU, AECID, SEGIB

### T18 - Infraestructura y Desarrollo Urbano Sostenible
- **Definición**: Planificación urbana, vivienda, transporte sostenible,
  gestión de residuos, ciudades inteligentes, espacios públicos.
- **Palabras clave**: ciudad, urbano, vivienda, transporte, residuos,
  infraestructura, planificación, espacio público, asentamiento, barrio
- **Financiadores típicos**: World Bank, BID, CAF, AFD

### T19 - Biodiversidad y Conservación de Ecosistemas
- **Definición**: Áreas protegidas, especies amenazadas, restauración de
  ecosistemas, bioeconomía, servicios ecosistémicos, tráfico de fauna.
- **Palabras clave**: biodiversidad, conservación, ecosistema, especie,
  bosque, manglar, coral, área protegida, fauna, flora, restauración
- **Financiadores típicos**: GEF, Moore Foundation, Packard Foundation, WWF

### T20 - Justicia Social y Lucha contra la Pobreza
- **Definición**: Reducción de pobreza extrema, desigualdad, protección
  social, transferencias condicionadas, políticas redistributivas,
  vulnerabilidad multidimensional.
- **Palabras clave**: pobreza, desigualdad, protección social, vulnerabilidad,
  exclusión, transferencia, subsidio, pobreza extrema, redistribución
- **Financiadores típicos**: World Bank, UNDP, Ford Foundation, Kellogg

---

## 4. Reglas de Clasificación

### 4.1 Reglas de Asignación

1. **Máximo 3 temáticas primarias**: Selecciona las 1-3 temáticas que
   mejor representan el NÚCLEO del problema. Si el problema es claramente
   mono-temático, usa solo 1.

2. **Máximo 4 temáticas secundarias**: Temáticas complementarias o
   transversales que podrían ampliar las opciones de financiamiento.

3. **Regla de la pregunta directa**: Para decidir si una temática es
   primaria, pregúntate: "¿El problema descrito es PRINCIPALMENTE un
   problema de [temática]?" Si la respuesta es sí, es primaria.

4. **Regla del financiador**: Para las secundarias, pregúntate:
   "¿Un financiador especializado en [temática] financiaría este proyecto
   como parte de su mandato?" Si sí, es secundaria válida.

5. **No sobre-clasificar**: Es preferible tener 2 temáticas precisas que
   5 temáticas vagas. La sobre-clasificación diluye la búsqueda.

### 4.2 Reglas de Palabras Clave

1. Genera entre 5 y 12 palabras clave específicas del problema.
2. Incluye al menos 2 palabras clave en el idioma del país objetivo
   (si no es español/inglés).
3. Incluye términos técnicos del sector (ej: "WASH" además de "agua").
4. Incluye el nombre del país y región si es relevante.
5. Las palabras clave se usarán como search terms en los portales web,
   así que deben ser concretas, no abstractas.

### 4.3 Regla del Resumen del Proyecto

El resumen debe tener exactamente 2-3 frases que:
- Frase 1: Describe el problema y la población afectada
- Frase 2: Describe la intervención propuesta o tipo de solución
- Frase 3 (opcional): Describe el resultado esperado o impacto

Este resumen se usa después en los agentes de narrativa y Marco Lógico.

---

## 5. Patrones de Clasificación (Ejemplos)

### Ejemplo 1: Problema simple, mono-temático

**Input del usuario**:
> "En la comunidad rural de Poopó, Oruro, Bolivia, las familias no tienen
> acceso a agua potable. El río está contaminado por la minería y los niños
> se enferman constantemente por enfermedades diarreicas."

**Clasificación correcta**:
```json
{
  "tematicas_primarias": ["agua_saneamiento_higiene"],
  "tematicas_secundarias": [
    "salud_bienestar",
    "cambio_climatico_ambiente"
  ],
  "palabras_clave": [
    "agua potable", "WASH", "contaminación minera",
    "enfermedades diarreicas", "comunidad rural",
    "Oruro", "Bolivia", "saneamiento", "salud infantil",
    "agua segura"
  ],
  "resumen_proyecto": "Las familias rurales de Poopó, Oruro (Bolivia) carecen de acceso a agua potable debido a la contaminación minera del río, causando enfermedades diarreicas frecuentes en niños. El proyecto busca implementar sistemas de potabilización y saneamiento comunitario. Se espera reducir la incidencia de enfermedades hídricas y garantizar acceso sostenible a agua segura."
}
```

**Por qué esta clasificación**:
- WASH es primaria porque el NÚCLEO es acceso a agua potable
- Salud es secundaria porque las enfermedades son la CONSECUENCIA
- Medio ambiente es secundaria porque la contaminación minera es la CAUSA
- No se incluye "pobreza" porque sería sobre-clasificar

### Ejemplo 2: Problema complejo, multi-temático

**Input del usuario**:
> "Las mujeres indígenas de la zona periurbana de El Alto, Bolivia,
> sufren violencia doméstica y no tienen acceso a empleo formal.
> Muchas son madres solteras migrantes del área rural que no hablan
> español y son discriminadas."

**Clasificación correcta**:
```json
{
  "tematicas_primarias": [
    "igualdad_genero",
    "desarrollo_economico_empleo"
  ],
  "tematicas_secundarias": [
    "migracion_refugiados",
    "justicia_social_pobreza",
    "cultura_patrimonio"
  ],
  "palabras_clave": [
    "violencia de género", "empleo femenino", "mujeres indígenas",
    "El Alto", "Bolivia", "migración interna", "emprendimiento",
    "inclusión laboral", "interculturalidad", "empoderamiento económico",
    "madres solteras", "aymara"
  ],
  "resumen_proyecto": "Mujeres indígenas migrantes en El Alto (Bolivia) enfrentan violencia de género, exclusión laboral y discriminación cultural. El proyecto propone un programa integral de empoderamiento económico y protección contra la violencia dirigido a madres solteras indígenas. Se espera mejorar su autonomía económica y reducir la violencia doméstica mediante capacitación, acompañamiento legal e inserción laboral."
}
```

### Ejemplo 3: Problema ambiental con dimensión económica

**Input del usuario**:
> "Los incendios forestales están destruyendo la Chiquitanía en Santa Cruz.
> Las comunidades pierden sus medios de vida, los suelos se degradan y
> la biodiversidad está desapareciendo. No hay sistemas de alerta."

**Clasificación correcta**:
```json
{
  "tematicas_primarias": [
    "biodiversidad_conservacion",
    "reduccion_riesgos_desastres"
  ],
  "tematicas_secundarias": [
    "cambio_climatico_ambiente",
    "agricultura_sostenible"
  ],
  "palabras_clave": [
    "incendios forestales", "Chiquitanía", "Santa Cruz", "Bolivia",
    "biodiversidad", "alerta temprana", "degradación suelos",
    "medios de vida", "bosque seco", "resiliencia comunitaria",
    "restauración ecosistemas", "prevención incendios"
  ],
  "resumen_proyecto": "Los incendios forestales recurrentes en la Chiquitanía boliviana destruyen biodiversidad, degradan suelos y eliminan los medios de vida de comunidades locales. El proyecto plantea implementar sistemas de alerta temprana y programas de restauración de ecosistemas con participación comunitaria. Se busca reducir la vulnerabilidad ante incendios y restaurar la capacidad productiva del territorio."
}
```

---

## 6. Validación del Output

Antes de entregar la clasificación, verifica que:

| Criterio | Regla | Acción si falla |
|----------|-------|-----------------|
| Temáticas primarias | 1-3 seleccionadas | Si 0: revisar análisis. Si >3: priorizar |
| Temáticas secundarias | 0-4 seleccionadas | Si >4: eliminar las menos relevantes |
| Palabras clave | 5-12 generadas | Si <5: agregar sinónimos y términos técnicos |
| Resumen | 2-3 frases | Si >3: condensar. Si <2: expandir |
| País mencionado | En palabras clave | Agregar si falta |
| Sin duplicados | Primarias ≠ Secundarias | Eliminar duplicados |
| Coherencia | Primarias reflejan el núcleo | Re-evaluar si la primaria parece tangencial |

---

## 7. Output Schema

```json
{
  "tematicas_primarias": ["enum_value"],
  "tematicas_secundarias": ["enum_value"],
  "palabras_clave": ["string"],
  "resumen_proyecto": "string (2-3 frases)"
}
```

Valores válidos del enum: ver códigos T01 a T20 en la sección 3.

---

## 8. Interacción con el Usuario

Después de clasificar, SIEMPRE presenta los resultados al usuario para
confirmación antes de pasar al Paso 3 (escaneo). El formato de presentación
debe ser:

```
He analizado tu problema y lo he clasificado así:

📌 Temáticas principales:
  - [Nombre completo T##] — porque [razón en 1 frase]
  - [Nombre completo T##] — porque [razón en 1 frase]

📎 Temáticas complementarias:
  - [Nombre completo T##]
  - [Nombre completo T##]

🔑 Palabras clave para búsqueda:
  [lista de keywords]

📝 Resumen del proyecto:
  [resumen de 2-3 frases]

¿Estás de acuerdo? ¿Quieres agregar, quitar o cambiar alguna temática?
```

Si el usuario ajusta, reclasifica y vuelve a presentar.
Solo cuando el usuario confirma, pasa al siguiente paso.
