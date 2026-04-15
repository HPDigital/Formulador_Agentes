---
name: skill-f22-objetivos
description: >
  Subfase F2.2 - Objetivos (OG + OEs). El OG se DERIVA del OBJ_CENTRAL del arbol
  de objetivos. Los OEs se DERIVAN de los MEDIO_D1..D5 del arbol de objetivos.
  NO se formulan independientemente. Regla C18: copiar textualmente.
interaction_type: confirmation_required
---

# Skill F2.2 — Objetivos

## 1. Proposito

Definir el Objetivo General (OG) y los Objetivos Especificos (OEs) del proyecto.

**REGLA CRITICA DE DERIVACION:**
- El OG se DERIVA del `canonical.obj_central` (OBJ_CENTRAL) del arbol de objetivos — NO se inventa aparte.
- Los OEs se DERIVAN de los `canonical.medio_d1`..`canonical.medio_d5` (MEDIO_D1..D5) del arbol de objetivos — NO se inventan aparte.
- Los OEs son RESULTADOS medibles (no actividades). Se valida que no contengan verbos de actividad
  (implementar, construir, ejecutar, etc.) y que haya entre 3 y 5 OEs.
- Regla C18: Los textos canonicos se copian TEXTUALMENTE, con refinamiento tecnico minimo si es necesario.

**Cadena de derivacion:**
```
Arbol de Problemas → Arbol de Objetivos → Formulacion de Objetivos
     PC                  OBJ_CENTRAL         → OG
     CD1..CD5            MEDIO_D1..D5        → OE1..OE5
```

## 2. Contrato de Datos

### Requires (inputs del DataBus / ContextMemory)

| Clave | Tipo | Descripcion |
|---|---|---|
| `canonical.obj_central` | `str` | **Objetivo central del arbol de objetivos — fuente del OG** |
| `canonical.medio_d1`..`canonical.medio_d5` | `str` | **Medios directos del arbol de objetivos — fuente de los OEs** |
| `Keys.SOLUCION_FINAL_TEXTO` (`datos.f2.solucion_final_texto`) | `str` | Solucion seleccionada en F2.1 |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable Dependiente Principal operacionalizada |

Adicionalmente consume (para los prompts):
- `Keys.UNIDAD_MEDIDA` (`datos.f0.unidad_medida`) - Unidad de medida de la VDP
- `Keys.OG_HUMANO` (`datos.f2.og_humano`) - OG propuesto por el usuario (si existe)
- `Keys.OES_HUMANO` (`datos.f2.oes_humano`) - OEs propuestos por el usuario (si existen)
- `Keys.EU_CONDICIONES_FORMATEADAS` (`datos.eu.condiciones_formateadas`) - Condiciones EU (opcional)
- `Keys.PROBLEMA` (`datos.f0.problema`) - Para prompts extendidos
- `Keys.PROBLEMA_AMPLIADO` (`datos.f0.problema_ampliado`) - Para prompts extendidos

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.OG_FINAL` (`datos.f2.og_final`) | `str` | Objetivo General final aprobado |
| `Keys.OES_FINALES` (`datos.f2.oes_finales`) | `list[str]` | Lista de 3-5 Objetivos Especificos finales |
| `Keys.OES_JUSTIFICACION` (`datos.f2.oes_justificacion`) | `str` | Justificacion de la cadena de objetivos |
| `Keys.OES_TRAZABILIDAD` (`datos.f2.oes_trazabilidad`) | `dict` | Mapa OE -> causas (ej: {"OE1": ["D1", "E1"]}) |

Nota: Tambien escribe `Keys.OG_HUMANO` al bus con el valor del OG ingresado.

## 3. Fuentes RAG

- `pcm_knowledge` - Conocimiento PCM / Marco Logico

Query RAG: `"objetivos proyecto Marco Logico {PROBLEMA} PCM"`

## 4. Estandares Internacionales para Formulacion de Objetivos

### 4.1 Estandar para el Objetivo General (OG)

El OG segun los estandares PCM (UE), OECD-DAC, y PNUD se formula asi:

**FORMULA OBLIGATORIA:**
```
OG = "Contribuir a" + [ESTADO POSITIVO DESEADO] + "en" + [POBLACION] + "de" + [TERRITORIO]
```

**Reglas estrictas:**

1. **El OG es el FIN SUPERIOR al que el proyecto CONTRIBUYE** — no es lo que el proyecto LOGRA directamente.
   El proyecto contribuye al OG, no lo garantiza. Por eso se usa "Contribuir a".

2. **El OG se COPIA del OBJ_CENTRAL del arbol de objetivos** (canonical.obj_central).
   NO se inventa, NO se reformula, NO se mezcla con la solucion.

3. **El OG es un ESTADO, no una ACCION:**
   - MAL: "Reducir la explotacion economica mediante programas de proteccion"
   - MAL: "Implementar un modelo de proteccion integral"
   - BIEN: "Contribuir a la proteccion integral y restitucion de derechos de niños y niñas trabajadores del cementerio de Cochabamba"

4. **El OG NO incluye la estrategia/solucion** ("mediante...", "a traves de...", "por medio de..."):
   - MAL: "Mejorar X mediante capacitacion y asistencia tecnica"
   - BIEN: "Contribuir a mejorar X en la poblacion Y de la zona Z"

5. **El OG NO incluye verbos de actividad** (implementar, construir, ejecutar, realizar, capacitar):
   - Verbos permitidos: contribuir, mejorar, fortalecer, incrementar, reducir

6. **El OG tiene maximo 25 palabras** — una sola oracion clara.

7. **El OG NO tiene supuestos** (regla C14) — es el fin ultimo.

8. **Formato estandar UE:**
   ```
   "Contribuir a [estado deseado positivo] en [grupo meta] de [territorio/contexto]"
   ```

### 4.2 Estandar para Objetivos Especificos (OEs)

Los OEs segun PCM/UE se formulan asi:

**FORMULA OBLIGATORIA:**
```
OE = [VERBO EN INFINITIVO] + [CAMBIO MEDIBLE] + "en" + [BENEFICIARIOS] + [PLAZO IMPLICITO]
```

**Reglas estrictas:**

1. **Los OEs se DERIVAN de los MEDIO_D del arbol de objetivos** (canonical.medio_d1..d5).
   Cada MEDIO_D se convierte en un OE con refinamiento tecnico minimo.

2. **Los OEs son lo que el proyecto LOGRA DIRECTAMENTE** (a diferencia del OG que es contributivo).

3. **Cada OE debe ser INDEPENDIENTE** — si uno falla, los otros siguen siendo validos.

4. **Cada OE es MEDIBLE** — tiene al menos un indicador verificable.

5. **Verbos permitidos para OEs:**
   - De cambio: incrementar, reducir, mejorar, fortalecer, ampliar
   - De estado: garantizar, asegurar, establecer
   - PROHIBIDOS: implementar, construir, ejecutar, realizar, capacitar, elaborar

6. **Max 3-5 OEs** por proyecto. Si hay mas, el proyecto es demasiado ambicioso.

7. **Cada OE se traza a un MEDIO_D** del arbol de objetivos y a al menos una causa directa.

### 4.3 Errores Frecuentes que el LLM DEBE Evitar

| Error | Ejemplo MAL | Ejemplo BIEN |
|-------|-------------|-------------|
| OG como actividad | "Implementar programa de proteccion" | "Contribuir a la proteccion integral de NNA" |
| OG con solucion | "Reducir X mediante Y" | "Contribuir a reducir X en poblacion Z" |
| OG demasiado largo | 50+ palabras con multiples clausulas | Max 25 palabras, una oracion |
| OE como actividad | "Capacitar a 200 productores" | "Incrementar capacidades tecnicas de 200 productores" |
| OE sin medicion | "Mejorar la situacion" | "Incrementar ingresos familiares en 30%" |
| OE no derivado | Inventado sin relacion al arbol | Derivado de MEDIO_D con trazabilidad |

### PROMPT_F2_OES_FORMULAR (formulacion detallada de OEs)

```
Eres experto en Marco Logico (UE/PCM).

- PROBLEMA: {problema}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- SOLUCION: {solucion}
- OBJETIVO GENERAL: {og_borrador}
- CAUSAS DIRECTAS: {causas_directas}
- CAUSAS ESTRUCTURALES: {causas_estructurales}

Formula 3-5 Objetivos Especificos (OEs) trazables a causas.

REGLAS:
- OEs son RESULTADOS, no actividades
- EVITA: implementar, construir, ejecutar, realizar, capacitar
- USA: aumentar, reducir, mejorar, fortalecer, disminuir
- Cada OE traza a al menos una causa
- La suma de OEs explica COMO se logra el OG

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "oes": ["OE1...", "OE2...", "OE3..."],
    "trazabilidad": {{"OE1": ["D1", "E1"], "OE2": ["D2"]}},
    "nota": "Como los OEs conducen al OG"
}}
```

### PROMPT_F2_OG_REFINAR (refinamiento final del OG)

```
- PROBLEMA: {problema}
- VDP: {variable_dependiente_principal}
- UNIDAD DE MEDIDA: {unidad_medida}
- SOLUCION: {solucion}
- OG BORRADOR: {og_borrador}
- OEs DEFINIDOS: {oes_texto}

Refina el OG a su VERSION FINAL, asegurando coherencia con los OEs.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "og_final": "OG final coherente con OEs y VDP...",
    "ajustes": "Descripcion de cambios realizados"
}}
```

### PROMPT_F2_JUSTIFICACION_OBJ (justificacion de la cadena de objetivos)

```
- PROBLEMA: {problema}
- PROBLEMA AMPLIADO: {problema_ampliado}
- VDP: {variable_dependiente_principal}
- SOLUCION: {solucion}
- OG FINAL: {og_final}
- OEs: {oes_texto}

Redacta la JUSTIFICACION de la cadena de objetivos (4-6 oraciones).
Explica por que el OG responde al problema, como los OEs conducen al OG,
y el impacto esperado en la poblacion.

{condiciones_eu}
Devuelve SOLO JSON:
{{
    "justificacion": "Parrafo completo de justificacion..."
}}
```

## 5. System Prompt

```
Eres un asistente experto en metodologia de formulacion de proyectos.

CONTEXTO: Estamos en la FASE 2, donde SE REQUIEREN soluciones.

REGLAS:
1. Las soluciones DEBEN trazarse a las causas identificadas
2. Los objetivos especificos deben ser RESULTADOS, no actividades
3. Las variables deben ser MEDIBLES con indicadores claros
4. SIEMPRE responde SOLO con JSON valido
5. Frases cortas y precisas (maximo 20 palabras)
6. Usa verbos de resultado: reducir, aumentar, mejorar, disminuir
7. EVITA verbos de actividad en OEs: implementar, realizar, construir, ejecutar
```

## 6. Logica de Validacion

En `on_complete()`:

1. **OG minimo 10 caracteres**: El Objetivo General debe tener al menos 10 caracteres. Si no, lanza `ValueError("El Objetivo General debe tener al menos 10 caracteres.")`.
2. **Minimo 3 OEs**: Se filtran los OEs con contenido no vacio. Si hay menos de 3, lanza `ValueError("Se requieren al menos 3 Objetivos Especificos.")`.
3. **Maximo 5 OEs**: Si hay mas de 5 OEs con contenido, lanza `ValueError("Maximo 5 Objetivos Especificos permitidos.")`.
4. **OEs son resultados, NO actividades**: Se ejecuta `validate_oes_are_results(filled)` que busca verbos de actividad prohibidos (implementar, construir, ejecutar, realizar, capacitar, instalar, desarrollar). Si encuentra alguno, lanza `ValueError("Los OEs deben ser resultados, no actividades. Verbos de actividad encontrados: {verbos}")`.
5. **Guardado al bus**: OG_HUMANO, OG_FINAL, OES_FINALES, OES_JUSTIFICACION, OES_TRAZABILIDAD.
6. **Versionado**: `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

Metodo estatico `validate_oes_are_results(oes)`:
- ACTIVITY_VERBS = ["implementar", "construir", "ejecutar", "realizar", "capacitar", "instalar", "desarrollar"]
- Recorre cada OE, tokeniza por espacios y busca coincidencias exactas con la lista de verbos.
- Retorna lista de verbos de actividad encontrados.

## 7. Reglas de Negocio

### 7.1. Derivación del OG (Estándar UE/OECD-DAC)

**IMPORTANTE**: El OG se deriva del **OBJ_CENTRAL del Árbol de Objetivos**, NO de la VDP.

**Cadena de derivación obligatoria**:
```
Problema Central (PC) → [invertir a positivo] → OBJ_CENTRAL
OBJ_CENTRAL → [agregar prefijo] → OG = "Contribuir a" + OBJ_CENTRAL
```

**Estructura del OG**:
- Prefijo obligatorio: **"Contribuir a"** (estándar UE/EuropeAid)
- Contenido: Copia TEXTUAL del OBJ_CENTRAL del árbol de objetivos
- Máximo 25 palabras
- NO incluye estrategia de intervención ni actividades
- NO usa verbos de actividad (implementar, construir, ejecutar, etc.)

**Ejemplo correcto**:
> OBJ_CENTRAL: "la protección integral y el ejercicio efectivo de derechos de NNA trabajadores del Cementerio de Cochabamba"
> OG: "Contribuir a la protección integral y el ejercicio efectivo de derechos de NNA trabajadores del Cementerio de Cochabamba"

### 7.2. Derivación de OEs (Estándar UE/OECD-DAC)

**Cadena de derivación obligatoria**:
```
Causa Directa 1 (CD1) → [invertir] → MEDIO_D1 → [operacionalizar] → OE1
Causa Directa 2 (CD2) → [invertir] → MEDIO_D2 → [operacionalizar] → OE2
...
```

- Los OEs son **RESULTADOS**, nunca actividades.
- **Verbos prohibidos en OEs** (C4): implementar, construir, ejecutar, realizar, capacitar, instalar, desarrollar.
- **Verbos permitidos en OEs**: Reducir, incrementar, aumentar, disminuir, ampliar (verbos de CAMBIO medible).
- Mínimo **3 OEs**, máximo **5 OEs**.
- Cada OE se **traza 1:1 a un MEDIO DIRECTO** del Árbol de Objetivos.
- La **suma de OEs** explica CÓMO se logra el OG (cadena de resultados).
- Máximo **25 palabras** cada uno.
- Los OEs deben ser coherentes con sectores temáticos prioritarios EU (si aplica).

### 7.3. Regla C18 — Inmutabilidad

Una vez definidos, el OG y los OEs se copian TEXTUALMENTE en toda mención posterior del documento. Cero paráfrasis, cero reformulación. Si el canonical dice "Contribuir a X", TODAS las menciones deben decir "Contribuir a X".

- Bloque **no opcional** (`optional = False`).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 1300 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

### Respuesta PROMPT_OBJETIVOS_PROPONER:
```json
{
  "og": "string (OG formulado desde VDP)",
  "oes": ["string (3-5 OEs como resultados)"],
  "trazabilidad": {
    "OE1": ["D1", "E1"],
    "OE2": ["D2"],
    "OE3": ["D3", "E2"]
  }
}
```

### Respuesta PROMPT_OBJETIVOS_MEJORAR:
```json
{
  "og_mejorado": "string",
  "oes_mejorados": ["string", "string", "string"]
}
```

### Respuesta PROMPT_F2_OG_FORMULAR:
```json
{
  "og": "string (OG como puente problema-solucion)",
  "coherencia_problema": "string",
  "coherencia_solucion": "string",
  "razonamiento": "string"
}
```

### Respuesta PROMPT_F2_OES_FORMULAR:
```json
{
  "oes": ["string", "string", "string"],
  "trazabilidad": {
    "OE1": ["D1", "E1"],
    "OE2": ["D2"]
  },
  "nota": "string"
}
```

### Respuesta PROMPT_F2_OG_REFINAR:
```json
{
  "og_final": "string",
  "ajustes": "string"
}
```

### Respuesta PROMPT_F2_JUSTIFICACION_OBJ:
```json
{
  "justificacion": "string (4-6 oraciones)"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario custom con textboxes)
- **Tipo de interaccion**: **Confirmacion** - el usuario aprueba OG y OEs
- **Campos presentados**:

| Campo | Tipo | Descripcion |
|---|---|---|
| Objetivo General (OG) | `CTkTextbox` (h=60) | OG editable por el usuario |
| OE1 a OE5 | `CTkTextbox` (h=50) x5 | Objetivos Especificos (min 3 rellenados) |
| Justificacion | `CTkTextbox` (h=60) | Justificacion de la cadena de objetivos |

- **Flujo de confirmacion**:
  1. El usuario puede escribir su OG y OEs directamente
  2. La IA genera/mejora OG y OEs segun el caso (proponer o mejorar)
  3. Los campos se pre-llenan con la respuesta de IA
  4. El usuario revisa, edita si necesario, y confirma
  5. La validacion verifica que no haya verbos de actividad

- **Pre-llenado**: Se carga desde draft, o desde el bus (OG_FINAL, OG_HUMANO, OES_FINALES).
- **Respuesta IA**: Acepta claves `og` u `og_mejorado` para el OG, `oes` u `oes_mejorados` para los OEs.

## 10. Dependencias de Servicios

- `AIService` - Para generar/mejorar OG y OEs, formular, refinar y justificar
- `RAGService` - Consulta conocimiento PCM

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
- `formulador.prompts.fase2` (PROMPT_OBJETIVOS_PROPONER, PROMPT_OBJETIVOS_MEJORAR)
- `formulador.config.prompts._fase2` (PROMPT_F2_OG_FORMULAR, PROMPT_F2_OES_FORMULAR, PROMPT_F2_OG_REFINAR, PROMPT_F2_JUSTIFICACION_OBJ)
- `formulador.ui.theme` (COLORS, FONTS, PADDING - solo en build_ui)
