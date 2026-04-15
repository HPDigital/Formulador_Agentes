---
name: skill-analisis-actores
description: >
  Mapea todos los actores (stakeholders) involucrados en el proyecto: beneficiarios
  directos e indirectos, ejecutores, financiadores, opositores y aliados. Genera
  tabla de actores con doble clasificacion (naturaleza institucional + rol), problemas
  percibidos vinculados al arbol, recursos/capacidades, poder/interes (escala 1-5),
  actitud, vinculacion a OEs y estrategia de involucramiento. Produce relaciones
  inter-actores, riesgos de conflicto, supuestos candidatos para el ML, y narrativa
  completa para el documento del proyecto.
interaction_type: autonomous
---

# Skill — Analisis de Actores (Stakeholder Mapping)

## 1. Proposito

Realizar el mapeo sistematico de todos los actores (stakeholders) involucrados en
el proyecto, clasificandolos por naturaleza institucional Y por rol en el proyecto,
analizando sus problemas percibidos, intereses, recursos, poder/influencia, actitud
y definiendo estrategias de involucramiento coherentes con su posicion en la Matriz
Poder-Interes. Este analisis es un requisito estandar en formulaciones EU (EuropeAid/
PRAG), FAO, UNDP, IFAD, NORAD, ASDI, APC-Colombia y cooperacion espanola.

El analisis de actores cumple 3 funciones criticas en la cadena EML:

1. **Identificar QUIEN se beneficia, QUIEN ejecuta, QUIEN financia y QUIEN podria
   oponerse** — cada actor tiene problemas percibidos que se vinculan con las causas
   del Arbol de Problemas (A04) y contribuye o se beneficia de los Objetivos
   Especificos del Arbol de Objetivos (A05).

2. **Evaluar riesgos de conflicto** entre actores con intereses divergentes y generar
   supuestos candidatos para el Marco Logico (A09) derivados del comportamiento
   esperado de actores clave.

3. **Definir estrategias de involucramiento** que maximicen el apoyo y minimicen
   resistencias, basadas en el cuadrante poder-interes de cada actor.

**Posicion en la cadena EML:** El Analisis de Actores (A06) se ejecuta DESPUES de
los arboles (A04 Problemas, A05 Objetivos) y ALIMENTA directamente a:
- A07 (Operacionalizacion) — actividades vinculadas a actores
- A09 (Marco Logico) — supuestos derivados de actores
- A10 (Presupuesto) — contrapartidas de actores

**DATOS CANONICOS REFERENCIADOS:**

| Dato Canonico | Clave Pipeline | Uso en este Skill |
|---------------|----------------|-------------------|
| Problema central | `PROB_PC` | Contexto del mapeo, vinculacion de problemas percibidos |
| Problema central ampliado | `PROB_PC_AMPLIADO` | Descripcion extendida del problema |
| Causas directas | `PROB_CD_01..05` | Problemas percibidos por actores |
| Causas estructurales | `PROB_CSD_01..05` | Problemas percibidos por actores |
| Consecuencias directas | `PROB_CE_01..05` | Efectos que afectan a actores |
| Consecuencias indirectas | `PROB_CSI_01..05` | Efectos que afectan a actores |
| Objetivo general | `OBJ_OG` | Marco de referencia para intereses |
| Objetivos especificos | `OBJ_OE_01..05` | Vinculacion actores-resultados |
| Medios directos | `OBJ_MD_01..05` | Contribuciones de actores |
| Supuestos del arbol | `OBJ_SUPUESTO_01..05` | Complementar con supuestos de actores |
| Trazabilidad OE | `OBJ_TRAZA_OE_01..05` | Coherencia OE-medio-actor |
| Zona de intervencion | `DEL_005` | Contexto territorial |
| Poblacion meta | `DEL_007` | Actor beneficiario directo |
| Poblacion indirecta | `DEL_008` | Actor beneficiario indirecto |
| Diagnostico del problema | `DEL_014` | Contexto del analisis |
| Contexto socioeconomico | `DEL_015` | Contexto del analisis |
| Pais | `PROY_005` | Contexto geografico |
| Region | `PROY_006` | Contexto geografico |
| Sector tematico | `PROY_007` | Contexto sectorial |
| Titulo del proyecto | `PROY_001` | Referencia del proyecto |
| Nombre de la ONG | `ONG_001` | Actor ejecutor |
| Descripcion de la ONG | `ONG_002` | Capacidades del ejecutor |

**REGLA C18:** Los datos canonicos (problema central, beneficiarios, OG, OEs, nombre
de la ONG) se copian TEXTUALMENTE en el analisis. Cero parafraseo.

## 2. Contrato de Datos

### Requires (inputs del pipeline canonico)

| Key | Tipo | Obligatorio | Descripcion |
|-----|------|-------------|-------------|
| `DEL_005` | `str` | Si | Zona de intervencion |
| `DEL_007` | `str` | Si | Poblacion meta (beneficiarios directos) |
| `PROB_PC` | `str` | Si | Problema central |
| `OBJ_OG` | `str` | Si | Objetivo general |
| `OBJ_OE_01` | `str` | Si | Al menos OE1 |
| `PROY_005` | `str` | Si | Pais |

### Optional (inputs que enriquecen el analisis)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `DEL_008` | `str` | Poblacion indirecta |
| `DEL_014` | `str` | Diagnostico del problema |
| `DEL_015` | `str` | Contexto socioeconomico |
| `PROY_006` | `str` | Region |
| `PROY_007` | `str` | Sector tematico |
| `PROB_PC_AMPLIADO` | `str` | Problema central ampliado |
| `PROB_CD_01..05` | `str` | Causas directas (hasta 5) |
| `PROB_CE_01..05` | `str` | Consecuencias directas (hasta 5) |
| `PROB_CSD_01..05` | `str` | Causas estructurales directas (hasta 5) |
| `PROB_CSI_01..05` | `str` | Causas estructurales indirectas (hasta 5) |
| `OBJ_OE_02..05` | `str` | Objetivos especificos 2-5 |
| `OBJ_MD_01..05` | `str` | Medios directos |
| `OBJ_SUPUESTO_01..05` | `str` | Supuestos del arbol |
| `OBJ_TRAZA_OE_01..05` | `str` | Trazabilidad OE-medio |
| `ONG_001` | `str` | Nombre de la organizacion ejecutora |
| `ONG_002` | `str` | Descripcion de la organizacion |
| `PROY_001` | `str` | Titulo del proyecto |

### Provides (outputs — claves canonicas de salida)

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `ACT_LISTA` | `list[dict]` | Lista completa de actores con todas las dimensiones |
| `ACT_MAPA_PI` | `dict` | Mapa poder-interes con actores por cuadrante |
| `ACT_RELACIONES` | `list[dict]` | Relaciones inter-actores par-a-par |
| `ACT_VINC_OE` | `dict` | Mapeo OE a actores vinculados |
| `ACT_RIESGOS` | `list[dict]` | Riesgos derivados de tensiones entre actores |
| `ACT_SUPUESTOS` | `list[dict]` | Supuestos candidatos para el Marco Logico |
| `ACT_NARRATIVA` | `str` | Texto narrativo completo para el documento |

## 3. Metodologia de Formulacion

### 3.1. Tipologia de actores (DOBLE clasificacion obligatoria)

Todo actor identificado debe clasificarse en DOS dimensiones ortogonales:

**Dimension 1: NATURALEZA INSTITUCIONAL** (que tipo de organizacion es)

| Tipo | Definicion | Ejemplos |
|------|-----------|----------|
| `gobierno_nacional` | Entidades del gobierno central, ministerios, agencias | Ministerio de Desarrollo Rural, SENASAG, INE |
| `gobierno_local` | Gobiernos subnacionales, municipios, gobernaciones | Gobierno Autonomo Municipal, Gobernacion departamental |
| `sociedad_civil` | ONGs, fundaciones, asociaciones civiles | ONGs locales, redes de defensa de derechos, iglesias |
| `sector_privado` | Empresas, camaras de comercio, gremios productivos | Empresas acopiadoras, cooperativas con fin de lucro |
| `academia` | Universidades, centros de investigacion | Universidad publica local, INIAF, centros tecnologicos |
| `cooperacion_internacional` | Agencias bilaterales, multilaterales, ONGs internacionales | Delegacion UE, FAO, GIZ, COSUDE |
| `organizacion_base` | Organizaciones comunitarias, sindicatos, asociaciones de base | Sindicatos agrarios, asociaciones de productores, juntas vecinales |

**Dimension 2: ROL EN EL PROYECTO** (que funcion cumple respecto al proyecto)

| Rol | Definicion | Relacion con el proyecto |
|-----|-----------|--------------------------|
| `beneficiario_directo` | Poblacion meta que recibe beneficios directos | Participa en actividades, adopta cambios promovidos |
| `beneficiario_indirecto` | Poblacion que se beneficia por efecto derrame | Se beneficia sin participar directamente |
| `ejecutor` | Organizacion responsable de implementar | Lidera la ejecucion, rinde cuentas al financiador |
| `co_ejecutor` | Socio implementador con responsabilidades parciales | Ejecuta componentes especificos del proyecto |
| `financiador` | Entidad que aporta recursos financieros | Provee fondos, supervisa el uso de recursos |
| `facilitador` | Entidad que habilita condiciones para la intervencion | Otorga permisos, articula con otros actores |
| `regulador` | Entidad con autoridad normativa sobre el ambito del proyecto | Define normas, fiscaliza cumplimiento |
| `opositor_potencial` | Actor que podria resistir u obstaculizar | Tiene intereses divergentes con el proyecto |
| `aliado_estrategico` | Actor con intereses alineados sin rol operativo directo | Puede aportar legitimidad, conocimiento, redes |

Un actor puede tener multiples roles (ej: un gobierno local puede ser `facilitador` Y
`co_ejecutor`). En ese caso, registrar el rol PRIMARIO.

### 3.2. Dimensiones del analisis por actor (AMPLIADAS)

Para CADA actor identificado se deben evaluar las siguientes 8 dimensiones:

1. **Problemas percibidos** — vinculados a causas del Arbol de Problemas (PROB_CD_xx,
   PROB_CSD_xx, PROB_CE_xx). Cada actor percibe uno o mas problemas del arbol como
   relevantes desde su perspectiva. NO inventar problemas nuevos; referenciar las
   claves canonicas reales del arbol upstream.

2. **Intereses y expectativas** — que espera obtener, que teme perder, que necesidades
   tiene respecto al proyecto. Descripcion concreta y especifica, no generica.

3. **Recursos y capacidades** — que aporta o podria aportar al proyecto:
   - Financieros: presupuesto, cofinanciamiento, contrapartida
   - Tecnicos: conocimiento especializado, equipos, tecnologia
   - Humanos: personal, voluntarios, extensionistas
   - Legales: autoridad normativa, permisos, habilitaciones
   - Territoriales: presencia local, infraestructura, logistica

4. **Poder/Influencia** — escala 1-5:
   - 1 = Muy bajo: sin capacidad de afectar al proyecto
   - 2 = Bajo: influencia marginal en aspectos puntuales
   - 3 = Medio: puede influir significativamente en resultados especificos
   - 4 = Alto: puede bloquear o habilitar componentes del proyecto
   - 5 = Muy alto: puede bloquear o habilitar el proyecto completo

5. **Interes** — escala 1-5:
   - 1 = Muy bajo: indiferente al proyecto
   - 2 = Bajo: conoce el proyecto pero no se involucra
   - 3 = Medio: interes moderado, participa si se le invita
   - 4 = Alto: activamente interesado, busca participar
   - 5 = Muy alto: el proyecto es prioritario para el actor

6. **Actitud probable** — hacia el proyecto:
   - `favorable`: apoya activamente o se beneficia
   - `neutral`: no tiene posicion definida, puede cambiar
   - `resistente`: se opone o tiene intereses divergentes

7. **OE vinculados** — lista de OBJ_OE_xx a los que el actor contribuye o de los que
   se beneficia. DEBEN ser OEs reales del arbol upstream. NO inventar OEs.

8. **Estrategia de involucramiento** — derivada del cuadrante poder-interes + actitud.
   Accion concreta, no generica.

### 3.3. Matriz Poder-Interes

Escala 1-5 para ambos ejes. Umbral de cuadrante: >= 3 = Alto, < 3 = Bajo.

| | Interes ALTO (>= 3) | Interes BAJO (< 3) |
|---|---|---|
| **Poder ALTO (>= 3)** | `gestionar_de_cerca` — Consulta frecuente, co-decision, alianza estrategica. Estos actores son criticos. | `mantener_satisfecho` — Informar proactivamente, no sobrecargar. Evitar que se conviertan en opositores. |
| **Poder BAJO (< 3)** | `mantener_informado` — Participacion, retroalimentacion, empoderamiento progresivo. | `monitorear` — Vigilar cambios de posicion. Minimo esfuerzo de gestion. |

**VALIDACION OBLIGATORIA:** La estrategia asignada DEBE ser coherente con el cuadrante:
- poder >= 3 AND interes >= 3 → `gestionar_de_cerca`
- poder >= 3 AND interes < 3 → `mantener_satisfecho`
- poder < 3 AND interes >= 3 → `mantener_informado`
- poder < 3 AND interes < 3 → `monitorear`

Un actor con poder=5, interes=5 y estrategia="monitorear" es un ERROR de coherencia
que DEBE ser rechazado por la validacion.

### 3.4. Analisis de relaciones inter-actores

Tabla de relaciones par-a-par con los siguientes campos:

| Campo | Valores posibles | Descripcion |
|-------|-----------------|-------------|
| `actor_a` | ID del actor (ACT_xx) | Primer actor de la relacion |
| `actor_b` | ID del actor (ACT_xx) | Segundo actor de la relacion |
| `tipo` | alianza, tension, dependencia, competencia, subordinacion | Naturaleza de la relacion |
| `descripcion` | texto libre | Descripcion concreta de la relacion |
| `intensidad` | alta, media, baja | Fuerza de la relacion |

Minimo 5 relaciones identificadas. Deben incluir al menos:
- 1 alianza estrategica
- 1 tension o competencia
- 1 dependencia critica

### 3.5. Analisis de riesgos vinculados a actores

Para cada tension o conflicto potencial identificado:

| Campo | Valores | Descripcion |
|-------|---------|-------------|
| `descripcion` | texto | Descripcion concreta del riesgo |
| `actores_involucrados` | lista de IDs | Actores en conflicto |
| `probabilidad` | alta, media, baja | Probabilidad de materializacion |
| `impacto` | alto, medio, bajo | Impacto en el proyecto si se materializa |
| `mitigacion` | texto | Estrategia concreta de mitigacion |

Incluir al menos:
- Riesgo de no-cooperacion de actores clave (poder >= 4)
- Riesgo de oposicion activa de opositores potenciales
- Riesgo de cambio de actitud de actores neutrales

### 3.6. Generacion de supuestos candidatos para el Marco Logico

Derivar supuestos del tipo:
- "El [actor] mantiene su [compromiso/cooperacion/financiamiento/apoyo politico]"
- "El [actor] no [bloquea/retira/modifica] su [participacion/normativa/recursos]"

Cada supuesto candidato debe incluir:

| Campo | Valores | Descripcion |
|-------|---------|-------------|
| `texto` | texto | Formulacion del supuesto |
| `nivel_ml` | resultado, proposito, fin, actividad | Nivel del ML donde aplica |
| `actor_origen` | ID del actor | Actor del que se deriva el supuesto |
| `criticidad` | alta, media, baja | Importancia para la logica causal |

Minimo 3 supuestos candidatos. Al menos 1 debe ser de criticidad alta.

### 3.7. Analisis de genero en el mapeo de actores

Para el analisis de genero se debe evaluar:
- Participan equitativamente mujeres y hombres en las estructuras de decision de cada actor?
- Hay actores especificos que representen intereses de genero?
- Existen barreras de genero en la participacion de los actores identificados?
- Al menos 1 actor debe representar intereses especificos de genero (organizaciones de
  mujeres, unidades de genero, etc.)

## 4. Formato de Salida

El agente A06 produce DOS salidas complementarias:

### 4.1. Salida JSON (para pipeline canonico)

Bloque JSON con el schema exacto de cada clave canonica. El LLM debe producir este
bloque entre marcadores ```json ... ```.

**Schema de ACT_LISTA (cada actor):**
```json
{
  "id": "ACT_01",
  "nombre": "string — nombre de la organizacion o grupo",
  "tipo_institucional": "gobierno_nacional|gobierno_local|sociedad_civil|sector_privado|academia|cooperacion_internacional|organizacion_base",
  "rol_proyecto": "beneficiario_directo|beneficiario_indirecto|ejecutor|co_ejecutor|financiador|facilitador|regulador|opositor_potencial|aliado_estrategico",
  "problemas_percibidos": ["PROB_CD_01", "PROB_CSD_02"],
  "intereses": "string descriptivo concreto",
  "recursos_capacidades": "string descriptivo: financieros, tecnicos, humanos, legales, territoriales",
  "poder": 4,
  "interes": 5,
  "actitud": "favorable|neutral|resistente",
  "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_03"],
  "estrategia": "gestionar_de_cerca|mantener_satisfecho|mantener_informado|monitorear",
  "descripcion": "string — relacion con el proyecto"
}
```

**Schema de mapa_poder_interes:**
```json
{
  "gestionar_de_cerca": ["ACT_01", "ACT_02"],
  "mantener_satisfecho": ["ACT_03"],
  "mantener_informado": ["ACT_04", "ACT_05"],
  "monitorear": ["ACT_06"]
}
```

**Schema de relaciones:**
```json
{
  "actor_a": "ACT_01",
  "actor_b": "ACT_03",
  "tipo": "alianza|tension|dependencia|competencia|subordinacion",
  "descripcion": "string concreto",
  "intensidad": "alta|media|baja"
}
```

**Schema de vinculacion_oe:**
```json
{
  "OBJ_OE_01": ["ACT_01", "ACT_04"],
  "OBJ_OE_02": ["ACT_02", "ACT_05"]
}
```

**Schema de riesgos_conflicto:**
```json
{
  "descripcion": "string concreto",
  "actores_involucrados": ["ACT_01", "ACT_06"],
  "probabilidad": "alta|media|baja",
  "impacto": "alto|medio|bajo",
  "mitigacion": "string concreto"
}
```

**Schema de supuestos_candidatos_ml:**
```json
{
  "texto": "El gobierno local mantiene su compromiso politico con el proyecto",
  "nivel_ml": "resultado|proposito|fin|actividad",
  "actor_origen": "ACT_03",
  "criticidad": "alta|media|baja"
}
```

**JSON completo que debe producir el LLM:**
```json
{
  "actores": [ ... ],
  "mapa_poder_interes": { ... },
  "relaciones": [ ... ],
  "vinculacion_oe": { ... },
  "riesgos_conflicto": [ ... ],
  "supuestos_candidatos_ml": [ ... ]
}
```

### 4.2. Salida Narrativa (para documento del proyecto)

Template markdown con headings obligatorios. El LLM debe producir este bloque entre
marcadores ```markdown ... ```.

```markdown
## Analisis de Actores

### Contexto del analisis

[Parrafo introductorio que presenta el problema central TEXTUALMENTE (C18), la zona de
intervencion, los beneficiarios directos, el sector tematico y el alcance del mapeo de
actores. Debe contextualizar por que es necesario el analisis de actores para este proyecto
especifico. Min 200 palabras.]

### Tabla principal de actores

| # | Actor | Naturaleza Institucional | Rol en el Proyecto | Problemas Percibidos | Intereses | Recursos y Capacidades | Poder (1-5) | Interes (1-5) | Actitud | OE Vinculados | Estrategia |
|---|-------|--------------------------|-------------------|---------------------|-----------|----------------------|-------------|---------------|---------|---------------|------------|
| 1 | [nombre] | [tipo] | [rol] | [causas del arbol] | [intereses] | [recursos] | [1-5] | [1-5] | [actitud] | [OEs] | [estrategia] |
| ... | ... | ... | ... | ... | ... | ... | ... | ... | ... | ... | ... |

### Analisis narrativo por tipo de actor

#### Beneficiarios directos e indirectos

[Parrafo analitico: Caracterizacion de los beneficiarios directos (COPIA TEXTUAL de
DEL_007 — Regla C18). Datos cuantitativos (cantidad, porcentaje mujeres, distribucion
geografica). Intereses y expectativas. Capacidad de participacion. Problemas percibidos
desde su perspectiva. Min 200 palabras.]

#### Ejecutores y aliados estrategicos

[Parrafo analitico: Capacidades de la organizacion ejecutora (COPIA TEXTUAL de ONG_001
— Regla C18). Red de socios. Experiencia previa. Complementariedad de competencias.
Recursos que aportan. Min 200 palabras.]

#### Financiadores y facilitadores institucionales

[Parrafo analitico: Rol del financiador. Condiciones y expectativas. Articulacion con
gobierno local/nacional. Marco regulatorio. Recursos y capacidades institucionales.
Min 200 palabras.]

#### Opositores potenciales y actores resistentes

[Parrafo analitico: Identificacion de actores con intereses divergentes. Causas de la
resistencia. Evaluacion del riesgo. Estrategias de mitigacion y conversion. Min 200
palabras.]

### Tabla resumen Poder-Interes

| Cuadrante | Actores | Estrategia | Acciones clave |
|-----------|---------|------------|----------------|
| Alto poder / Alto interes (gestionar de cerca) | [lista] | Consulta frecuente, co-decision | [acciones] |
| Alto poder / Bajo interes (mantener satisfecho) | [lista] | Informar proactivamente | [acciones] |
| Bajo poder / Alto interes (mantener informado) | [lista] | Participacion, retroalimentacion | [acciones] |
| Bajo poder / Bajo interes (monitorear) | [lista] | Vigilar cambios | [acciones] |

### Tabla de relaciones criticas

| Relacion | Tipo | Actores | Intensidad | Implicaciones para el proyecto |
|----------|------|---------|------------|-------------------------------|
| [descripcion] | [tipo] | [actor_a] - [actor_b] | [intensidad] | [implicaciones] |
| ... | ... | ... | ... | ... |

### Vinculacion actores - Objetivos Especificos

| Objetivo Especifico | Actores que contribuyen | Actores que se benefician |
|---------------------|------------------------|--------------------------|
| OE1: [texto TEXTUAL] | [lista] | [lista] |
| OE2: [texto TEXTUAL] | [lista] | [lista] |
| ... | ... | ... |

### Supuestos candidatos derivados del analisis de actores

| Supuesto | Nivel ML | Actor de origen | Criticidad |
|----------|----------|-----------------|------------|
| [texto del supuesto] | [nivel] | [actor] | [criticidad] |
| ... | ... | ... | ... |

### Consideraciones de genero en el mapeo de actores

[Parrafo analitico: Participacion de mujeres en estructuras de decision de los actores.
Actores que representan intereses de genero. Barreras identificadas. Recomendaciones.
Min 100 palabras.]

### Conclusiones del analisis de actores

[Parrafo de sintesis: Principales hallazgos del analisis. Actores criticos que requieren
gestion prioritaria. Riesgos principales derivados de las relaciones entre actores.
Recomendaciones para la estrategia de involucramiento. Min 150 palabras.]
```

Extension minima total de la narrativa: 2000 palabras.

## 5. Ejemplo Completo

### Input (datos canonicos de un proyecto boliviano)

- `PROB_PC`: "Reducida capacidad productiva y de comercializacion de pequenos productores agropecuarios del altiplano boliviano"
- `PROB_CD_01`: "Practicas agricolas tradicionales con baja productividad"
- `PROB_CD_02`: "Limitado acceso a mercados formales"
- `PROB_CD_03`: "Deficiente infraestructura de riego"
- `PROB_CD_04`: "Escasa asistencia tecnica especializada"
- `PROB_CD_05`: "Debil organizacion productiva asociativa"
- `PROB_CSD_01`: "Perdida de conocimientos ancestrales sin integracion tecnologica"
- `PROB_CSD_02`: "Intermediarios controlan cadena de comercializacion"
- `PROB_CSD_03`: "Degradacion de suelos por monocultivo"
- `OBJ_OG`: "Incrementada la capacidad productiva y de comercializacion de 1,200 pequenos productores agropecuarios del altiplano boliviano"
- `OBJ_OE_01`: "Mejoradas las practicas agricolas de 1,200 productores mediante asistencia tecnica integral"
- `OBJ_OE_02`: "Fortalecidos los canales de comercializacion directa en 8 municipios"
- `OBJ_OE_03`: "Rehabilitada la infraestructura de riego comunitario en 15 comunidades"
- `DEL_005`: "8 municipios del Departamento de Oruro, altiplano central boliviano"
- `DEL_007`: "1,200 familias productoras (60% mujeres jefas de hogar) de 8 municipios del Departamento de Oruro"
- `DEL_008`: "4,800 personas de familias extendidas y proveedores locales de insumos"
- `PROY_005`: "Bolivia"
- `PROY_006`: "Oruro"
- `PROY_007`: "Desarrollo agropecuario y seguridad alimentaria"
- `ONG_001`: "Fundacion Desarrollo Sostenible (FDS)"
- `ONG_002`: "ONG boliviana con 15 anios de experiencia en desarrollo rural, seguridad alimentaria y fortalecimiento organizativo en el altiplano"
- `PROY_001`: "Fortalecimiento productivo y comercial de pequenos agricultores del altiplano de Oruro"

### Output JSON (fragmento de ACT_LISTA con 12 actores)

```json
{
  "actores": [
    {
      "id": "ACT_01",
      "nombre": "1,200 familias productoras (60% mujeres jefas de hogar) de 8 municipios del Departamento de Oruro",
      "tipo_institucional": "organizacion_base",
      "rol_proyecto": "beneficiario_directo",
      "problemas_percibidos": ["PROB_CD_01", "PROB_CD_02", "PROB_CD_03"],
      "intereses": "Incrementar rendimientos agricolas, acceder a mercados formales con mejores precios, contar con riego seguro para sus parcelas",
      "recursos_capacidades": "Humanos: mano de obra familiar y comunitaria. Territoriales: parcelas productivas y conocimiento del terreno. Organizativos: asociaciones de productores preexistentes en 5 de 8 municipios",
      "poder": 2,
      "interes": 5,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_02", "OBJ_OE_03"],
      "estrategia": "mantener_informado",
      "descripcion": "Poblacion meta del proyecto. Participan en capacitaciones, adoptan tecnologias mejoradas y comercializan a traves de canales fortalecidos por el proyecto"
    },
    {
      "id": "ACT_02",
      "nombre": "Fundacion Desarrollo Sostenible (FDS)",
      "tipo_institucional": "sociedad_civil",
      "rol_proyecto": "ejecutor",
      "problemas_percibidos": ["PROB_CD_04", "PROB_CD_05"],
      "intereses": "Cumplir objetivos del proyecto, fortalecer presencia institucional en Oruro, generar evidencia para futuras intervenciones",
      "recursos_capacidades": "Tecnicos: equipo de 12 profesionales en agronomia, veterinaria y desarrollo rural. Humanos: red de 25 promotores comunitarios. Financieros: capacidad de cofinanciamiento del 15%. Territoriales: 3 oficinas regionales en el departamento",
      "poder": 4,
      "interes": 5,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_02", "OBJ_OE_03"],
      "estrategia": "gestionar_de_cerca",
      "descripcion": "Organizacion ejecutora principal. Lidera la implementacion, coordina con socios, rinde cuentas al financiador"
    },
    {
      "id": "ACT_03",
      "nombre": "Delegacion de la Union Europea en Bolivia",
      "tipo_institucional": "cooperacion_internacional",
      "rol_proyecto": "financiador",
      "problemas_percibidos": ["PROB_CD_01", "PROB_CD_02"],
      "intereses": "Impacto medible en reduccion de pobreza rural, visibilidad de la cooperacion europea, alineacion con NDICI Global Europe",
      "recursos_capacidades": "Financieros: financiamiento principal del proyecto (85% del presupuesto). Tecnicos: asistencia tecnica de EuropeAid. Legales: marco normativo PRAG para ejecucion",
      "poder": 5,
      "interes": 4,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_02"],
      "estrategia": "gestionar_de_cerca",
      "descripcion": "Financiador principal. Aprueba informes, desembolsa fondos, supervisa cumplimiento de indicadores"
    },
    {
      "id": "ACT_04",
      "nombre": "Gobierno Autonomo Departamental de Oruro",
      "tipo_institucional": "gobierno_local",
      "rol_proyecto": "facilitador",
      "problemas_percibidos": ["PROB_CD_03", "PROB_CSD_03"],
      "intereses": "Mejorar indicadores de desarrollo rural del departamento, cumplir Plan Departamental de Desarrollo, visibilidad politica",
      "recursos_capacidades": "Legales: competencia en desarrollo productivo departamental. Financieros: presupuesto de inversion publica para riego. Territoriales: infraestructura departamental de caminos y riego",
      "poder": 4,
      "interes": 3,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_03"],
      "estrategia": "gestionar_de_cerca",
      "descripcion": "Gobierno subnacional con competencias en desarrollo productivo. Facilita permisos, cofinancia infraestructura de riego"
    },
    {
      "id": "ACT_05",
      "nombre": "Gobiernos Autonomos Municipales de los 8 municipios",
      "tipo_institucional": "gobierno_local",
      "rol_proyecto": "co_ejecutor",
      "problemas_percibidos": ["PROB_CD_03", "PROB_CD_04", "PROB_CD_05"],
      "intereses": "Mejorar servicios a productores, cumplir Planes de Desarrollo Municipal, acceder a recursos de cooperacion",
      "recursos_capacidades": "Legales: competencia municipal en desarrollo economico local. Financieros: contrapartida municipal (5-10% del componente local). Territoriales: infraestructura municipal, salones comunales para capacitaciones",
      "poder": 3,
      "interes": 4,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_02", "OBJ_OE_03"],
      "estrategia": "gestionar_de_cerca",
      "descripcion": "Gobiernos locales que co-ejecutan actividades en su jurisdiccion. Aportan contrapartida, facilitan logistica territorial"
    },
    {
      "id": "ACT_06",
      "nombre": "Servicio Nacional de Sanidad Agropecuaria (SENASAG)",
      "tipo_institucional": "gobierno_nacional",
      "rol_proyecto": "regulador",
      "problemas_percibidos": ["PROB_CD_01", "PROB_CSD_01"],
      "intereses": "Asegurar cumplimiento de normas fitosanitarias, registrar productores, certificar calidad de productos",
      "recursos_capacidades": "Legales: autoridad de registro sanitario y fitosanitario obligatorio. Tecnicos: laboratorios de analisis, normativa de certificacion. Humanos: inspectores regionales",
      "poder": 4,
      "interes": 2,
      "actitud": "neutral",
      "oe_vinculados": ["OBJ_OE_02"],
      "estrategia": "mantener_satisfecho",
      "descripcion": "Ente regulador cuya normativa condiciona la comercializacion formal. Debe aprobar registros sanitarios para productos comercializados"
    },
    {
      "id": "ACT_07",
      "nombre": "Universidad Tecnica de Oruro (UTO) — Facultad de Agronomia",
      "tipo_institucional": "academia",
      "rol_proyecto": "aliado_estrategico",
      "problemas_percibidos": ["PROB_CD_04", "PROB_CSD_01"],
      "intereses": "Generar investigacion aplicada, vincular estudiantes con practicas de campo, publicar resultados academicos",
      "recursos_capacidades": "Tecnicos: investigadores en agronomia altiplanica, laboratorio de suelos. Humanos: estudiantes de ultimo anio para pasantias. Conocimiento: investigacion en cultivos andinos resistentes a heladas",
      "poder": 2,
      "interes": 4,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01"],
      "estrategia": "mantener_informado",
      "descripcion": "Aliado academico para investigacion aplicada y formacion de extensionistas. Aporta conocimiento tecnico en agronomia altiplanica"
    },
    {
      "id": "ACT_08",
      "nombre": "Asociacion de Productores Ecologicos de Oruro (AOPEB-Oruro)",
      "tipo_institucional": "organizacion_base",
      "rol_proyecto": "aliado_estrategico",
      "problemas_percibidos": ["PROB_CD_02", "PROB_CSD_02"],
      "intereses": "Ampliar base de productores certificados, consolidar canales de comercializacion ecologica, fortalecer el movimiento agroecologico",
      "recursos_capacidades": "Territoriales: red de ferias y puntos de venta en Oruro y La Paz. Tecnicos: sistema de certificacion participativa (SPG). Humanos: promotores agroecologicos en 4 municipios",
      "poder": 2,
      "interes": 5,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_02"],
      "estrategia": "mantener_informado",
      "descripcion": "Red de productores ecologicos que puede facilitar canales de comercializacion y certificacion para los beneficiarios"
    },
    {
      "id": "ACT_09",
      "nombre": "Empresa Acopiadora Regional ALTIPRO S.R.L.",
      "tipo_institucional": "sector_privado",
      "rol_proyecto": "opositor_potencial",
      "problemas_percibidos": ["PROB_CSD_02"],
      "intereses": "Mantener el control de la cadena de acopio y comercializacion, preservar margenes de intermediacion, evitar perdida de proveedores",
      "recursos_capacidades": "Financieros: capital de trabajo para compra de cosechas. Territoriales: almacenes y transporte en la region. Comerciales: contratos con mayoristas en La Paz y Cochabamba",
      "poder": 3,
      "interes": 3,
      "actitud": "resistente",
      "oe_vinculados": ["OBJ_OE_02"],
      "estrategia": "gestionar_de_cerca",
      "descripcion": "Intermediario comercial que podria verse afectado por la comercializacion directa de productores. Riesgo de boicot a los canales nuevos"
    },
    {
      "id": "ACT_10",
      "nombre": "Organizacion de Mujeres Productoras Bartolina Sisa — Oruro",
      "tipo_institucional": "organizacion_base",
      "rol_proyecto": "beneficiario_directo",
      "problemas_percibidos": ["PROB_CD_01", "PROB_CD_05"],
      "intereses": "Fortalecer liderazgo de mujeres productoras, acceder a capacitacion diferenciada, mejorar ingresos familiares controlados por mujeres",
      "recursos_capacidades": "Humanos: red de lideresas en 6 de 8 municipios. Territoriales: espacios organizativos comunitarios. Politicos: representacion en concejos municipales",
      "poder": 2,
      "interes": 5,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_02"],
      "estrategia": "mantener_informado",
      "descripcion": "Organizacion de mujeres que representa intereses de genero. Canal clave para asegurar participacion equitativa del 60% de mujeres beneficiarias"
    },
    {
      "id": "ACT_11",
      "nombre": "Ministerio de Desarrollo Rural y Tierras (MDRyT)",
      "tipo_institucional": "gobierno_nacional",
      "rol_proyecto": "facilitador",
      "problemas_percibidos": ["PROB_CD_01", "PROB_CD_03", "PROB_CSD_03"],
      "intereses": "Alinear el proyecto con la politica nacional de soberania alimentaria, contribuir a metas del PDES, articular con programas nacionales",
      "recursos_capacidades": "Legales: politica sectorial y normativa agraria. Financieros: programas nacionales complementarios (EMPODERAR, PAR). Tecnicos: sistema de extension INIAF",
      "poder": 4,
      "interes": 2,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_03"],
      "estrategia": "mantener_satisfecho",
      "descripcion": "Rector sectorial nacional. Su aval politico legitima la intervencion. Sus programas pueden ser complementarios o competitivos"
    },
    {
      "id": "ACT_12",
      "nombre": "GIZ — Cooperacion Alemana (Programa ProAgro)",
      "tipo_institucional": "cooperacion_internacional",
      "rol_proyecto": "aliado_estrategico",
      "problemas_percibidos": ["PROB_CD_04", "PROB_CD_03"],
      "intereses": "Complementar intervenciones en la zona, generar sinergias, evitar duplicacion de esfuerzos, compartir lecciones aprendidas",
      "recursos_capacidades": "Tecnicos: metodologias de extension agricola validadas en el altiplano. Financieros: programa ProAgro activo en Oruro. Humanos: asesores tecnicos especializados",
      "poder": 3,
      "interes": 3,
      "actitud": "favorable",
      "oe_vinculados": ["OBJ_OE_01", "OBJ_OE_03"],
      "estrategia": "gestionar_de_cerca",
      "descripcion": "Cooperacion bilateral con programa activo en la zona. Aliado para coordinacion, intercambio de metodologias y cobertura territorial complementaria"
    }
  ],
  "mapa_poder_interes": {
    "gestionar_de_cerca": ["ACT_02", "ACT_03", "ACT_04", "ACT_05", "ACT_09", "ACT_12"],
    "mantener_satisfecho": ["ACT_06", "ACT_11"],
    "mantener_informado": ["ACT_01", "ACT_07", "ACT_08", "ACT_10"],
    "monitorear": []
  },
  "relaciones": [
    {
      "actor_a": "ACT_02",
      "actor_b": "ACT_03",
      "tipo": "dependencia",
      "descripcion": "FDS depende de la UE para el financiamiento del 85% del presupuesto. Los desembolsos condicionan el ritmo de ejecucion",
      "intensidad": "alta"
    },
    {
      "actor_a": "ACT_01",
      "actor_b": "ACT_09",
      "tipo": "tension",
      "descripcion": "Los productores buscan comercializacion directa (OE2), lo que desplaza a ALTIPRO como intermediario. Riesgo de boicot o presion sobre productores",
      "intensidad": "alta"
    },
    {
      "actor_a": "ACT_02",
      "actor_b": "ACT_05",
      "tipo": "alianza",
      "descripcion": "FDS y los municipios co-ejecutan actividades. Convenios interinstitucionales definen responsabilidades y contrapartidas",
      "intensidad": "alta"
    },
    {
      "actor_a": "ACT_07",
      "actor_b": "ACT_02",
      "tipo": "alianza",
      "descripcion": "La UTO aporta investigacion aplicada y pasantes; FDS provee acceso a territorio y datos de campo para publicaciones",
      "intensidad": "media"
    },
    {
      "actor_a": "ACT_04",
      "actor_b": "ACT_11",
      "tipo": "subordinacion",
      "descripcion": "La Gobernacion de Oruro opera bajo las politicas sectoriales del MDRyT. Cambios en politica nacional afectan la cooperacion departamental",
      "intensidad": "media"
    },
    {
      "actor_a": "ACT_02",
      "actor_b": "ACT_12",
      "tipo": "alianza",
      "descripcion": "FDS y GIZ-ProAgro coordinan cobertura territorial para evitar duplicacion en asistencia tecnica e infraestructura de riego",
      "intensidad": "media"
    }
  ],
  "vinculacion_oe": {
    "OBJ_OE_01": ["ACT_01", "ACT_02", "ACT_05", "ACT_07", "ACT_10", "ACT_11", "ACT_12"],
    "OBJ_OE_02": ["ACT_01", "ACT_02", "ACT_05", "ACT_06", "ACT_08", "ACT_09", "ACT_10"],
    "OBJ_OE_03": ["ACT_01", "ACT_02", "ACT_04", "ACT_05", "ACT_11", "ACT_12"]
  },
  "riesgos_conflicto": [
    {
      "descripcion": "Intermediarios comerciales (ALTIPRO) sabotean canales de comercializacion directa presionando a transportistas o compradores",
      "actores_involucrados": ["ACT_09", "ACT_01"],
      "probabilidad": "media",
      "impacto": "alto",
      "mitigacion": "Dialogo temprano con intermediarios, inclusion en ferias como co-comercializadores, esquemas mixtos de comercializacion"
    },
    {
      "descripcion": "Cambio de autoridades municipales en elecciones subnacionales interrumpe convenios y contrapartidas",
      "actores_involucrados": ["ACT_05", "ACT_02"],
      "probabilidad": "media",
      "impacto": "alto",
      "mitigacion": "Convenios interinstitucionales vinculantes a 5 anios, independientes del ciclo politico. Clausula de continuidad en acuerdos"
    },
    {
      "descripcion": "SENASAG retrasa aprobacion de registros sanitarios por sobrecarga administrativa, bloqueando la comercializacion formal",
      "actores_involucrados": ["ACT_06", "ACT_01"],
      "probabilidad": "media",
      "impacto": "medio",
      "mitigacion": "Iniciar tramites en el mes 3 del proyecto. Asignar un gestor dedicado para seguimiento de tramites ante SENASAG"
    },
    {
      "descripcion": "El MDRyT lanza un programa nacional paralelo que compite por los mismos beneficiarios, generando confusion y duplicacion",
      "actores_involucrados": ["ACT_11", "ACT_02"],
      "probabilidad": "baja",
      "impacto": "medio",
      "mitigacion": "Firmar carta de entendimiento con MDRyT desde el inicio. Participar en mesas de coordinacion sectorial departamental"
    }
  ],
  "supuestos_candidatos_ml": [
    {
      "texto": "Los Gobiernos Municipales mantienen su compromiso de cofinanciamiento y facilitan la logistica territorial durante toda la ejecucion",
      "nivel_ml": "resultado",
      "actor_origen": "ACT_05",
      "criticidad": "alta"
    },
    {
      "texto": "La Delegacion de la UE mantiene los desembolsos segun el cronograma acordado sin recortes presupuestarios",
      "nivel_ml": "actividad",
      "actor_origen": "ACT_03",
      "criticidad": "alta"
    },
    {
      "texto": "SENASAG mantiene los requisitos actuales de registro sanitario sin cambios normativos que encarezcan la certificacion",
      "nivel_ml": "resultado",
      "actor_origen": "ACT_06",
      "criticidad": "media"
    },
    {
      "texto": "Los intermediarios comerciales no ejercen represalias contra productores que comercializan directamente",
      "nivel_ml": "proposito",
      "actor_origen": "ACT_09",
      "criticidad": "alta"
    },
    {
      "texto": "La Gobernacion de Oruro mantiene la prioridad de inversion en infraestructura de riego en el Plan Departamental",
      "nivel_ml": "resultado",
      "actor_origen": "ACT_04",
      "criticidad": "media"
    }
  ]
}
```

## 6. Reglas de Negocio

### Reglas de cantidad y cobertura
- **Minimo 10 actores** identificados (no 6). Un proyecto de cooperacion internacional
  involucra multiples niveles institucionales.
- **Al menos 1 actor por tipo institucional**: gobierno_nacional, gobierno_local,
  sociedad_civil, sector_privado, academia, cooperacion_internacional, organizacion_base.
- **Al menos 1 opositor potencial**: no existen proyectos sin resistencia. Si no hay un
  opositor evidente, identificar actores cuyo interes sea divergente con el proyecto.
- **TODOS los OEs deben tener al menos 1 actor vinculado**: un OE sin actor asociado
  indica un problema de diseno del proyecto.
- **TODAS las causas directas del Arbol (PROB_CD_xx) deben tener al menos 1 actor que
  las percibe**: esto garantiza la coherencia con el arbol de problemas.
- **Minimo 5 relaciones** inter-actores identificadas.
- **Minimo 3 supuestos candidatos** para el Marco Logico, con al menos 1 de criticidad alta.

### Reglas de coherencia
- La **estrategia DEBE ser coherente con el cuadrante** poder-interes:
  - poder >= 3 AND interes >= 3 → gestionar_de_cerca
  - poder >= 3 AND interes < 3 → mantener_satisfecho
  - poder < 3 AND interes >= 3 → mantener_informado
  - poder < 3 AND interes < 3 → monitorear
- Los **problemas percibidos** DEBEN referenciar claves reales del arbol (PROB_CD_xx,
  PROB_CSD_xx, PROB_CE_xx). NO inventar problemas que no estan en el arbol.
- Los **OE vinculados** DEBEN ser OEs reales del arbol (OBJ_OE_xx). NO inventar OEs.
- Las **escalas poder/interes** son 1-5. Valores fuera de rango son errores.

### Reglas de calidad
- **PROHIBIDO**: actores genericos ("la comunidad", "el gobierno"), estrategias vagas
  ("se coordinara", "se informara"), escalas inconsistentes.
- Los beneficiarios directos se copian TEXTUALMENTE de DEL_007 (Regla C18).
- La organizacion ejecutora se copia TEXTUALMENTE de ONG_001 (Regla C18).
- Cada actor debe tener una estrategia de involucramiento CONCRETA y especifica.
- Los actores deben ser realistas para el pais, territorio y sector del proyecto.
- No sobrerrepresentar cooperacion internacional si el proyecto es local.
- Ajustar categorias al ecosistema institucional del pais del proyecto.

### Reglas de portabilidad
- No asumir lista fija de actores ni instituciones de un pais especifico.
- Adaptar la tipologia institucional al contexto real del proyecto.
- Los nombres de instituciones deben ser verosimiles para el pais y sector.

## 7. Estandar de Calidad

- Extension minima narrativa: 2000 palabras
- Cada parrafo narrativo minimo 3 oraciones con estructura: afirmacion — evidencia — analisis — conexion
- Datos cuantitativos concretos en cada parrafo (cantidades, porcentajes, escalas)
- Tono: consultor senior PCM/EuropeAid con 20+ anios de experiencia en formulacion para UE, FAO, UNDP, IFAD
- La tabla principal de actores es OBLIGATORIA con las 11 columnas definidas
- La tabla resumen Poder-Interes es OBLIGATORIA
- La tabla de relaciones es OBLIGATORIA (minimo 5 relaciones)
- La tabla de vinculacion actores-OE es OBLIGATORIA
- La tabla de supuestos candidatos es OBLIGATORIA (minimo 3 supuestos)
- PROHIBIDO: meta-comentarios del LLM ("Como modelo de lenguaje...", "A continuacion presento...")
- PROHIBIDO: frases genericas, parrafos menores a 3 oraciones, actores sin estrategia concreta
- PROHIBIDO: actores duplicados o redundantes
- Referencias metodologicas cuando se citen marcos (PCM, PRAG, NORAD) pero sin formato APA — solo mencion en texto

### Tablas Word Nativas (Regla R6)
- TODAS las tablas DEBEN ser tablas Word reales en la exportacion DOCX
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por parrafo introductorio
- CADA tabla seguida por parrafo analitico
- NUNCA tablas de texto con "|" como separador en el documento final
