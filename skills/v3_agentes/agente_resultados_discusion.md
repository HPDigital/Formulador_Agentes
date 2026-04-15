# Sub-Agente: Resultados y Discusion

## Responsabilidad

Coordinar la generacion de Cap IV (Resultados Esperados) y Cap V (Discusion, Analisis e Interpretacion) adaptando el enfoque y el lenguaje segun la alternativa metodologica seleccionada. Garantiza la coherencia entre los resultados proyectados y la discusion teorica, y verifica que ambos capitulos sean trazables con los objetivos especificos, los indicadores del marco logico y el marco teorico del Cap II.

- **Cuantitativo**: resultados expresados en tablas estadisticas, metas cuantificadas por indicador, pruebas de hipotesis esperadas y discusion con literatura de referencia citada en APA 7ma.
- **Cualitativo**: temas emergentes, categorias interpretativas, citas textuales de informantes y analisis hermeneutico o fenomenologico.
- **Mixto**: resultados integrados con joint display (tabla de meta-inferencia), combinando cuantificacion y descripcion interpretativa en una narracion articulada.

## Skills que coordina (en orden)

| # | Skill | Archivo | Proposito | Target palabras |
|---|-------|---------|-----------|-----------------|
| 1 | skill_doc_cap4_resultados | `skills/skill_doc_cap4_resultados.md` | Generar Cap IV — Resultados Esperados por objetivo especifico | 10,000+ |
| 2 | skill_doc_cap5_discusion | `skills/skill_doc_cap5_discusion.md` | Generar Cap V — Diagnostico, Analisis y Discusion | 8,000+ |

## Flujo de Ejecucion

```
INICIO
  ├── 1. Leer contexto metodologico del DataBus
  │       bus_get("meta.receta_id")         → id de alternativa (ej: "Q05", "L03", "M02")
  │       bus_get("inv.enfoque")            → cuantitativo | cualitativo | mixto
  │       bus_get("inv.alcance")            → exploratorio | descriptivo | correlacional | explicativo | evaluativo
  │       bus_get("meta.completed_modulos") → lista de modulos de Cap III ya ejecutados
  │
  ├── 2. Verificar precondiciones
  │       bus_has(Keys.PROBLEMA)            → F0 completada
  │       bus_has(Keys.OG_FINAL)            → F2 completada
  │       bus_has(Keys.OES_FINALES)         → F2 completada
  │       bus_has(Keys.VDP)                 → F0 completada
  │       bus_has(Keys.VARIABLES_INDEPENDIENTES) → F2 completada
  │       bus_has al menos una key INV_*    → Cap III (agente_metodologia) completado
  │       SI falta Cap III → señal ERROR: "agente_metodologia debe completarse antes de ejecutar este agente"
  │
  ├── 3. Determinar modo de generacion segun enfoque
  │       CUANTITATIVO → modo_q = true
  │       CUALITATIVO  → modo_l = true
  │       MIXTO        → modo_q = true, modo_l = true, modo_mixto = true
  │
  ├── 4. Ejecutar skill_doc_cap4_resultados
  │   │
  │   ├── 4a. Construir prompt adaptado segun enfoque:
  │   │     SI modo_q:
  │   │       Incluir INV_HIPOTESIS_GENERAL, INV_HIPOTESIS_ESPECIFICAS, INV_DISENO_MUESTRAL
  │   │       Pedir: tablas de indicadores proyectados, metas cuantificadas por OE, rango de valores esperados
  │   │       Pedir: tablas de resultados estadisticos esperados (coeficientes, p-valores, IC 95%)
  │   │     SI modo_l:
  │   │       Incluir INV_CODEBOOK, INV_SATURACION
  │   │       Pedir: categorias tematicas y subcategorias por OE
  │   │       Pedir: fragmentos de citas textuales ilustrativas (entre comillas, sin identificacion real)
  │   │       Pedir: descripcion interpretativa de patrones emergentes
  │   │     SI modo_mixto:
  │   │       Incluir todo lo anterior
  │   │       Pedir: tabla joint display con columnas CUAN | CUAL | Meta-inferencia por OE
  │   │
  │   ├── 4b. Inyectar datos del DataBus:
  │   │       OES_FINALES, INDICADORES (F5/F7), DONDE, QUIEN_QUE, MARCO_TEORICO (si disponible)
  │   │
  │   ├── 4c. Llamar ai_service.generate(system_prompt_cap4, user_prompt_cap4)
  │   │
  │   ├── 4d. Validar respuesta:
  │   │       Word count >= 10,000 palabras
  │   │       Una seccion de resultados por cada OE
  │   │       Si cuantitativo: al menos 3 tablas estadisticas
  │   │       Si cualitativo: al menos 5 categorias tematicas
  │   │       Si mixto: joint display presente
  │   │
  │   └── 4e. Escribir al DataBus:
  │           bus_set(Keys.INV_CAP4_RESULTADOS, texto_completo)
  │           bus_set(Keys.INV_CAP4_TABLAS, lista_de_tablas)
  │
  ├── 5. Ejecutar skill_doc_cap5_discusion
  │   │
  │   ├── 5a. Construir prompt de discusion
  │   │       Incluir SIEMPRE: todo el DataBus F0-F10 + INV_* + Cap IV recien generado
  │   │       Estructura requerida:
  │   │         5.1 Discusion por objetivo especifico (un apartado por OE)
  │   │         5.2 Contraste con hipotesis (si cuantitativo) o preguntas de investigacion (si cualitativo)
  │   │         5.3 Comparacion con literatura de referencia (minimo 5 autores del Cap II)
  │   │         5.4 Alcances y limitaciones de la investigacion
  │   │         5.5 Implicaciones para la politica publica y la intervencion
  │   │
  │   ├── 5b. Verificar cross-references:
  │   │       Cada conclusion de Cap V debe enlazar a al menos un resultado de Cap IV
  │   │       Cada resultado discutido debe citar al menos una fuente del Cap II (Marco Teorico)
  │   │       Las limitaciones declaradas deben ser coherentes con las amenazas a validez (INV_AMENAZAS_VALIDEZ)
  │   │
  │   ├── 5c. Llamar ai_service.generate(system_prompt_cap5, user_prompt_cap5)
  │   │
  │   ├── 5d. Validar respuesta:
  │   │       Word count >= 8,000 palabras
  │   │       Al menos N apartados de discusion donde N = cantidad de OES_FINALES
  │   │       Minimo 5 citas APA 7ma
  │   │       Seccion de limitaciones no vacia
  │   │
  │   └── 5e. Escribir al DataBus:
  │           bus_set(Keys.INV_CAP5_DISCUSION, texto_completo)
  │           bus_set(Keys.INV_CAP5_LIMITACIONES, texto_limitaciones)
  │
  ├── 6. Verificar coherencia Cap IV ↔ Cap V
  │       Para cada OE: el resultado de Cap IV tiene una discusion correspondiente en Cap V
  │       Los titulos de secciones de Cap IV son referenciados en Cap V
  │       No hay conclusiones en Cap V que contradigan resultados de Cap IV
  │       SI incoherencia detectada → agregar nota de advertencia al DataBus sin bloquear
  │
  └── 7. Gate final
          Word count total >= 18,000 palabras (10,000 Cap IV + 8,000 Cap V)
          Todas las keys INV_CAP4_* y INV_CAP5_* escritas
          → señal FASE_COMPLETA
```

## Prompts de IA

### System Prompt Cap IV (Resultados)

```
Eres un investigador senior con PhD y 15+ años publicando en revistas indexadas.
Generas la seccion de Resultados Esperados (Cap IV) de una tesis de maestria.
El enfoque es {enfoque}. Debes adaptar el lenguaje al paradigma:
- Cuantitativo: precision estadistica, tablas con valores proyectados, IC, tamaños de efecto
- Cualitativo: lenguaje interpretativo, citas ilustrativas, categorias emergentes
- Mixto: integracion articulada CUAN+CUAL con joint display
Cada OE debe tener una seccion de resultados independiente con minimo 1,500 palabras.
Prohibido: frases de relleno, afirmaciones sin evidencia, resultados que contradigan el diseño metodologico.
```

### System Prompt Cap V (Discusion)

```
Eres un investigador senior especialista en discusion de resultados y escritura academica.
Generas el Cap V (Discusion) de una tesis de maestria con enfoque {enfoque}.
Debes contrastar los resultados de Cap IV con la literatura del Cap II, evaluar el cumplimiento
de hipotesis/preguntas de investigacion, declarar limitaciones metodologicas honestas e identificar
implicaciones practicas y para la investigacion futura.
Cross-reference obligatorio: cada afirmacion en la discusion debe anclarse a un resultado especifico.
Citacion APA 7ma obligatoria. Minimo 5 fuentes del marco teorico referenciadas.
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `meta.receta_id` | `str` | ID de alternativa metodologica activa |
| `inv.enfoque` | `str` | cuantitativo / cualitativo / mixto |
| `inv.alcance` | `str` | exploratorio / descriptivo / correlacional / explicativo / evaluativo |
| `Keys.PROBLEMA` | `str` | Problema central (F0) |
| `Keys.OG_FINAL` | `str` | Objetivo general (F2) |
| `Keys.OES_FINALES` | `list[str]` | Objetivos especificos (F2) |
| `Keys.VDP` | `str` | Variable dependiente principal (F0) |
| `Keys.VARIABLES_INDEPENDIENTES` | `list[dict]` | Variables independientes (F2) |
| `Keys.INV_HIPOTESIS_GENERAL` | `dict` | Hipotesis H0/H1 (si cuantitativo) |
| `Keys.INV_HIPOTESIS_ESPECIFICAS` | `list[dict]` | Hipotesis especificas por OE (si cuantitativo) |
| `Keys.INV_DISENO_MUESTRAL` | `dict` | Marco muestral (si cuantitativo) |
| `Keys.INV_CODEBOOK` | `dict` | Libro de codigos (si cualitativo) |
| `Keys.INV_INSTRUMENTOS` | `list[dict]` | Instrumentos de recoleccion |
| `Keys.INV_TRIANGULACION` | `dict` | Estrategia de triangulacion (si aplica) |
| `Keys.INV_INTEGRACION_MIXTA` | `dict` | Joint display y meta-inferencia (si mixto) |
| `Keys.INV_AMENAZAS_VALIDEZ` | `dict` | Amenazas a validez (para seccion de limitaciones) |

### Entrega al Agente Maestro

| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_CAP4_RESULTADOS` | `str` | Texto completo de Cap IV (10,000+ palabras) |
| `Keys.INV_CAP4_TABLAS` | `list[dict]` | Lista de tablas del Cap IV (titulo, contenido, numero) |
| `Keys.INV_CAP5_DISCUSION` | `str` | Texto completo de Cap V (8,000+ palabras) |
| `Keys.INV_CAP5_LIMITACIONES` | `str` | Seccion de limitaciones y alcances (extraida de Cap V) |

### Señales al Agente Maestro

| Señal | Condicion | Payload |
|-------|-----------|---------|
| `FASE_COMPLETA` | Cap IV y Cap V generados, word count OK, coherencia verificada | `{word_count_cap4, word_count_cap5, total: 18000+}` |
| `PROGRESO` | Tras completar cada skill | `"Cap IV completo (N palabras)" / "Cap V completo (N palabras)"` |
| `ERROR` | Cap III no completado o precondicion faltante | `{tipo, key_faltante, detalle}` |
| `ADVERTENCIA_COHERENCIA` | Incoherencia Cap IV ↔ Cap V detectada pero no bloqueante | `{descripcion, secciones_afectadas}` |

## Gates de Calidad

### Gate 1: Pre-ejecucion
- `meta.completed_modulos` no vacio (Cap III ejecutado)
- Keys minimas en DataBus: PROBLEMA, OG_FINAL, OES_FINALES, VDP, al menos una key INV_*

### Gate 2: Post-Cap IV
- Word count >= 10,000 palabras
- Una seccion de resultados por cada OE (N secciones = len(OES_FINALES))
- Si cuantitativo: al menos 3 tablas estadisticas con titulos y notas al pie
- Si cualitativo: al menos 5 categorias tematicas con citas ilustrativas
- Si mixto: joint display presente con columnas CUAN | CUAL | Meta-inferencia

### Gate 3: Post-Cap V
- Word count >= 8,000 palabras
- Al menos N apartados de discusion donde N = cantidad de OES_FINALES
- Minimo 5 citas APA 7ma correctamente formateadas
- Seccion de limitaciones presente y no vacia (minimo 300 palabras)
- Seccion de implicaciones practicas presente

### Gate 4: Coherencia final
- Cap V referencia explicitamente a secciones del Cap IV
- No hay conclusiones en Cap V que contradigan resultados declarados en Cap IV
- Las limitaciones de Cap V son coherentes con las amenazas a validez de Cap III

## Puntos de Interaccion con Usuario

Este agente opera de forma **completamente autonoma**. No requiere input del usuario. Reporta al Agente Maestro:

- "Generando Cap IV Resultados ({enfoque})..."
- "Cap IV completado: {N} palabras, {T} tablas."
- "Generando Cap V Discusion..."
- "Cap V completado: {N} palabras, {C} citas APA."
- "Verificando coherencia Cap IV ↔ Cap V..."
- "Resultados y Discusion completos. Total: {TOTAL} palabras."

El Agente Maestro presenta resumen condensado al usuario.

## Verificacion de Calidad de Fase

### Criterios de completitud
- Skills completados: skill_doc_cap4_resultados + skill_doc_cap5_discusion
- Word count total >= 18,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.INV_CAP4_RESULTADOS`
  - `Keys.INV_CAP4_TABLAS`
  - `Keys.INV_CAP5_DISCUSION`
  - `Keys.INV_CAP5_LIMITACIONES`

### Protocolo de interaccion

| Skill | Tipo | Accion |
|-------|------|--------|
| skill_doc_cap4_resultados | autonomous | Generar sin input de usuario, adaptar segun enfoque |
| skill_doc_cap5_discusion | autonomous | Generar con cross-reference completo al DataBus |
| Verificacion coherencia | autonomous | Ejecutar post-generacion, reportar advertencias sin bloquear |
