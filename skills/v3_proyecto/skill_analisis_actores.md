---
name: skill-analisis-actores
description: >
  Mapea todos los actores (stakeholders) involucrados en el proyecto: beneficiarios
  directos e indirectos, ejecutores, financiadores, opositores y aliados. Genera
  tabla de actores con tipo, rol, intereses, poder/influencia y estrategia de
  involucramiento. Analiza relaciones y riesgos de conflicto entre actores.
interaction_type: autonomous
---

# Skill — Analisis de Actores (Stakeholder Mapping)

## 1. Proposito

Realizar el mapeo sistematico de todos los actores (stakeholders) involucrados en
el proyecto, clasificandolos por tipo, analizando sus intereses, poder/influencia
y definiendo estrategias de involucramiento para cada uno. Este analisis es un
requisito estandar en formulaciones EU (EuropeAid), FAO, UNDP e IFAD.

El analisis de actores cumple 3 funciones criticas:

1. **Identificar QUIEN se beneficia, QUIEN ejecuta, QUIEN financia y QUIEN podria oponerse**
2. **Evaluar riesgos de conflicto** entre actores con intereses divergentes
3. **Definir estrategias de involucramiento** que maximicen el apoyo y minimicen resistencias

**DATOS CANONICOS REFERENCIADOS:**

| Dato Canonico | Clave en ContextMemory | Uso en Analisis de Actores |
|---------------|----------------------|----------------------------|
| Problema central | `canonical.problema_texto` | Contexto del mapeo de actores |
| Beneficiarios directos | `canonical.poblacion_directa` | Actor principal tipo beneficiario |
| Organizacion ejecutora | `canonical.organizacion_nombre` | Actor principal tipo ejecutor |
| Objetivo General | `canonical.og_texto` | Marco de referencia para intereses |
| Objetivos Especificos | `canonical.oes_textos` | Vinculacion actores-resultados |

**REGLA C18:** Los datos canonicos (problema, beneficiarios, OG) se copian TEXTUALMENTE.

## 2. Contrato de Datos

### Requires (inputs — ContextMemory canonica)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `canonical.problema_texto` | `str` | Problema central del proyecto |
| `canonical.poblacion_directa` | `str` | Beneficiarios directos (cantidad, tipo, ubicacion) |
| `canonical.organizacion_nombre` | `str` | Nombre de la organizacion ejecutora |
| `canonical.og_texto` | `str` | Objetivo General del proyecto |
| `canonical.oes_textos` | `list[str]` | Lista de Objetivos Especificos |
| `canonical.pct_mujeres` | `str` | Porcentaje de mujeres beneficiarias (opcional) |
| `canonical.duracion_meses` | `str` | Duracion del proyecto (opcional) |

### Provides (outputs)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `output_text` | `str` | Texto narrativo + tabla de mapeo de actores |

Nota: Este skill no genera datos canonicos nuevos. Su salida alimenta la seccion
de analisis de actores del documento y es insumo para la matriz de riesgos.

## 3. Metodologia de Formulacion

### Tipologia de actores (clasificacion obligatoria)

Todo actor identificado debe clasificarse en UNA de las siguientes categorias:

| Tipo | Definicion | Ejemplos |
|------|-----------|----------|
| **Beneficiario directo** | Poblacion meta que recibe beneficios directos del proyecto | Familias productoras, comunidades, cooperativas |
| **Beneficiario indirecto** | Poblacion que se beneficia indirectamente por efecto derrame | Proveedores locales, familias extendidas, consumidores |
| **Ejecutor** | Organizacion responsable de implementar actividades | ONG lider, socios implementadores, consultores |
| **Financiador** | Entidad que aporta recursos financieros | UE, cooperacion bilateral, gobierno nacional |
| **Facilitador** | Entidad que habilita condiciones para la intervencion | Gobierno local, reguladores, academia |
| **Opositor potencial** | Actor que podria resistir u obstaculizar el proyecto | Intermediarios desplazados, competidores, grupos politicos |
| **Aliado estrategico** | Actor con intereses alineados pero sin rol operativo directo | Redes sectoriales, organizaciones de base, medios |

### Dimensiones del analisis por actor

Para CADA actor identificado se debe evaluar:

1. **Intereses**: Que espera obtener o que teme perder con el proyecto
2. **Poder/Influencia**: Capacidad real de afectar (positiva o negativamente) al proyecto
   - **Alto**: Puede bloquear o habilitar el proyecto unilateralmente
   - **Medio**: Puede influir significativamente en resultados especificos
   - **Bajo**: Influencia limitada pero debe ser considerado
3. **Actitud probable**: Favorable, neutral, resistente
4. **Estrategia de involucramiento**: Accion concreta para gestionar al actor

### Matriz Poder-Interes (obligatoria)

Clasificar cada actor en uno de 4 cuadrantes:

| | Interes ALTO | Interes BAJO |
|---|---|---|
| **Poder ALTO** | GESTIONAR DE CERCA (consulta frecuente, co-decision) | MANTENER SATISFECHO (informar, no sobrecargar) |
| **Poder BAJO** | MANTENER INFORMADO (participacion, retroalimentacion) | MONITOREAR (vigilar cambios de posicion) |

### Analisis de relaciones entre actores

Identificar al menos 3 relaciones criticas:
- **Alianzas**: Actores con intereses convergentes que pueden coordinarse
- **Tensiones**: Actores con intereses divergentes que requieren mediacion
- **Dependencias**: Actores cuya colaboracion es condicion necesaria

### Riesgos de conflicto

Para cada tension identificada:
- Descripcion del conflicto potencial
- Probabilidad (alta/media/baja)
- Impacto en el proyecto (alto/medio/bajo)
- Medida de mitigacion propuesta

## 4. Formato de Salida (Markdown con headings obligatorios)

```markdown
## Analisis de Actores

### Contexto del analisis

[Parrafo introductorio que presenta el problema central TEXTUALMENTE (C18),
los beneficiarios directos y el alcance del mapeo de actores. Min 150 palabras.]

### Mapeo de actores

| Actor | Tipo | Rol en el proyecto | Intereses | Poder / Influencia | Estrategia de involucramiento |
|-------|------|-------------------|-----------|-------------------|-------------------------------|
| [Beneficiarios directos — COPIA TEXTUAL de canonical.poblacion_directa] | Beneficiario directo | [Rol especifico] | [Intereses concretos] | [Alto/Medio/Bajo] | [Estrategia concreta] |
| [Organizacion ejecutora — COPIA TEXTUAL de canonical.organizacion_nombre] | Ejecutor | [Rol especifico] | [Intereses concretos] | [Alto/Medio/Bajo] | [Estrategia concreta] |
| [Financiador] | Financiador | [Rol especifico] | [Intereses concretos] | [Alto] | [Estrategia concreta] |
| [Gobierno local/nacional] | Facilitador | [Rol especifico] | [Intereses concretos] | [Alto/Medio] | [Estrategia concreta] |
| [Beneficiarios indirectos] | Beneficiario indirecto | [Rol especifico] | [Intereses concretos] | [Bajo/Medio] | [Estrategia concreta] |
| [Posible opositor] | Opositor potencial | [Rol especifico] | [Intereses/temores] | [Alto/Medio/Bajo] | [Estrategia concreta] |
| ... | ... | ... | ... | ... | ... |

### Analisis narrativo por tipo de actor

#### Beneficiarios directos e indirectos

[Parrafo analitico: Caracterizacion de los beneficiarios directos. Datos
cuantitativos (cantidad, % mujeres, distribucion geografica). Intereses y
expectativas. Capacidad de participacion. Min 150 palabras.]

#### Ejecutores y aliados estrategicos

[Parrafo analitico: Capacidades de la organizacion ejecutora. Red de socios.
Experiencia previa. Complementariedad de competencias. Min 150 palabras.]

#### Financiadores y facilitadores institucionales

[Parrafo analitico: Rol del financiador. Condiciones y expectativas.
Articulacion con gobierno local/nacional. Marco regulatorio. Min 150 palabras.]

#### Opositores potenciales y riesgos de conflicto

[Parrafo analitico: Identificacion de actores con intereses divergentes.
Riesgos de conflicto. Estrategias de mitigacion. Min 150 palabras.]

### Matriz Poder-Interes

| Cuadrante | Actores | Estrategia |
|-----------|---------|------------|
| Alto poder / Alto interes | [Lista de actores] | Gestionar de cerca |
| Alto poder / Bajo interes | [Lista de actores] | Mantener satisfecho |
| Bajo poder / Alto interes | [Lista de actores] | Mantener informado |
| Bajo poder / Bajo interes | [Lista de actores] | Monitorear |

### Relaciones criticas entre actores

[Parrafo: Alianzas identificadas, tensiones potenciales, dependencias criticas.
Estrategias de gestion relacional. Min 150 palabras.]
```

## 5. Ejemplo

### Input (datos canonicos)

- **problema_texto**: "Reducida capacidad productiva y de comercializacion de pequenos productores agropecuarios del altiplano boliviano"
- **poblacion_directa**: "1,200 familias productoras (60% mujeres jefas de hogar) de 8 municipios del Departamento de Oruro"
- **organizacion_nombre**: "Fundacion Desarrollo Sostenible"
- **og_texto**: "Incrementada la capacidad productiva y de comercializacion de 1,200 pequenos productores agropecuarios del altiplano boliviano"

### Output (fragmento de tabla)

| Actor | Tipo | Rol en el proyecto | Intereses | Poder / Influencia | Estrategia de involucramiento |
|-------|------|-------------------|-----------|-------------------|-------------------------------|
| 1,200 familias productoras (60% mujeres jefas de hogar) de 8 municipios del Departamento de Oruro | Beneficiario directo | Participantes en capacitaciones, adopcion de tecnologias, comercializacion asociativa | Incrementar ingresos, acceder a mercados, mejorar produccion | Medio (organizados en asociaciones) | Participacion activa en planificacion, comites de seguimiento, retroalimentacion trimestral |
| Fundacion Desarrollo Sostenible | Ejecutor | Liderazgo tecnico y administrativo, coordinacion de socios, reporte al financiador | Cumplir objetivos, fortalecer presencia territorial, generar evidencia | Alto | Co-liderazgo en diseno, gestion adaptativa, rendicion de cuentas |
| Delegacion de la UE en Bolivia | Financiador | Financiamiento, supervision estrategica, aprobacion de informes | Impacto medible, visibilidad, alineacion con NDICI | Alto | Informes semestrales, visitas de campo, comunicacion proactiva |
| Intermediarios comerciales locales | Opositor potencial | Ninguno formal — actor externo afectado | Mantener control de cadena de comercializacion | Medio | Dialogo temprano, inclusion en ferias, esquemas ganar-ganar |

## 6. Reglas de Negocio

- El mapeo de actores es OBLIGATORIO en formulaciones EU, FAO, UNDP e IFAD.
- Minimo 6 actores identificados (al menos 1 por cada tipo principal).
- La tabla de actores es OBLIGATORIA con las 6 columnas definidas.
- Los beneficiarios directos se copian TEXTUALMENTE de datos canonicos (C18).
- La organizacion ejecutora se copia TEXTUALMENTE de datos canonicos (C18).
- Debe incluirse al menos 1 opositor potencial (no existen proyectos sin resistencia).
- La matriz Poder-Interes es OBLIGATORIA.
- Cada actor debe tener una estrategia de involucramiento CONCRETA (no generica).
- PROHIBIDO: actores genericos ("la comunidad"), estrategias vagas ("se coordinara").
- El analisis debe ser coherente con los OEs del proyecto.

## 7. Estandar de Calidad

- Extension minima: 1200 palabras (narrativa + tablas)
- Parrafos narrativos minimo 150 palabras con estructura: afirmacion - evidencia - analisis - conexion
- Datos cuantitativos concretos en cada parrafo
- Tono: consultor senior PCM/EuropeAid con 20+ anios de experiencia
- PROHIBIDO: frases genericas, actores sin estrategia concreta, parrafos menores a 3 oraciones
- PROHIBIDO: meta-comentarios del LLM (R8)
- Minimo 6 actores en la tabla, minimo 1 opositor potencial

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- NUNCA tablas de texto con "|" como separador en el documento final
