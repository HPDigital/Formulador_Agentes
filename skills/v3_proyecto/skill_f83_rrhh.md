---
name: skill-f83-rrhh
description: >
  Subfase F8.3 - Recursos Humanos del Proyecto. Genera la tabla RRHH con roles,
  perfiles minimos, dedicacion, duracion y costos del equipo. Costos de referencia
  Bolivia (BOB a EUR). 6 categorias obligatorias de personal.
interaction_type: autonomous
---

# Skill F8.3 — Recursos Humanos

## 1. Proposito

Generar la tabla completa de Recursos Humanos del proyecto con roles, perfiles minimos
requeridos, porcentaje de dedicacion, duracion en meses y costos mensuales en EUR.
Los perfiles se derivan del cronograma Gantt y el presupuesto aprobado. El bloque
distingue personal directo (tecnico, coordinacion) de indirecto (administrativo) e
incluye 6 categorias obligatorias: Coordinacion, Personal Tecnico, Personal Administrativo,
Monitoreo y Evaluacion, Operaciones Transversales, Personal de Medicion. Los costos se
calculan con referencia a salarios reales de Bolivia (BOB a EUR con tipo de cambio).

## 2. Contrato de Datos

### Requires (inputs del DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F8_GANTT` (`datos.f8.gantt`) | `dict` | Cronograma Gantt de F8.2 |
| `Keys.F8_PRESUPUESTO` (`datos.f8.presupuesto`) | `dict` | Presupuesto A.3 de F8.1 |

Tambien lee del bus (sin ser dependencias formales):
- `Keys.DURACION_MESES` — horizonte maximo del proyecto (default: 24).
- `Keys.PAIS` — para la consulta RAG.

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.F8_RRHH` (`datos.f8.rrhh`) | `dict` | Tabla RRHH completa con personal, resumen y notas |

Estructura del dict guardado:
```json
{
  "personal": [...],
  "resumen_rrhh": {...},
  "notas_rrhh": [...]
}
```

## 3. Fuentes RAG

- `rag_sources = ["pcm_knowledge"]`
- Query RAG: `"recursos humanos equipo proyecto ONG roles perfiles dedicacion costos {pais}"`

## 4. Prompt de IA

Constante: `PROMPT_RRHH` de `formulador.prompts.fase7_11`.

```
Eres especialista en gestion de recursos humanos de proyectos de desarrollo.
Genera la TABLA DE RECURSOS HUMANOS con roles, perfiles y costos.

=== DATOS DEL PROYECTO ===
Horizonte del proyecto: {horizonte_meses} meses (plazo maximo de la convocatoria)
Gantt: {gantt}
Presupuesto A3: {presupuesto}

=== REGLAS ===
1. Cada perfil: cargo, dedicacion (%), duracion, salario mensual EUR, total
2. La duracion de NINGUN cargo puede exceder {horizonte_meses} meses
3. Distinguir personal directo vs indirecto
4. Incluir CVs requeridos (perfil minimo de cada puesto)
5. Costos coherentes con presupuesto aprobado
6. Calcular total RRHH y % del presupuesto total

Devuelve SOLO JSON:
{{
  "personal": [
    {{
      "cargo": "Coordinador de Proyecto",
      "tipo": "directo",
      "perfil_minimo": "Profesional con 5 anos de experiencia en...",
      "dedicacion_porcentaje": 100,
      "duracion_meses": {horizonte_meses},
      "salario_mensual_eur": 0.0,
      "total_eur": 0.0,
      "resultados_asignados": ["R1", "R2"]
    }}
  ],
  "resumen_rrhh": {{
    "total_personal_directo_eur": 0.0,
    "total_personal_indirecto_eur": 0.0,
    "total_rrhh_eur": 0.0,
    "porcentaje_presupuesto_total": 0.0,
    "n_puestos_directos": 0,
    "n_puestos_indirectos": 0
  }},
  "notas_rrhh": ["nota 1"]
}}
```

Placeholders inyectados por `build_ai_prompt()`:
- `{gantt}` — JSON serializado de `Keys.F8_GANTT`
- `{presupuesto}` — JSON serializado de `Keys.F8_PRESUPUESTO`
- `{horizonte_meses}` — entero de `Keys.DURACION_MESES` (default 24)

## 5. System Prompt

El V1 config (`_fase7_11.py`) contiene `FASE8_RRHH_PROMPT` con reglas detalladas:

**6 categorias obligatorias de personal** (al menos 1 rol por categoria):

1. **COORDINACION**: Coordinador/a general, responsable de la ejecucion global.
2. **PERSONAL TECNICO**: Tecnicos de campo, facilitadores comunitarios, especialistas sectoriales.
3. **PERSONAL ADMINISTRATIVO**: Administrador/a financiero, contador/a, logistico/a, conductor.
4. **MONITOREO Y EVALUACION (M&E)**: Especialista M&E, disena sistema de seguimiento, supervisa indicadores, reportes EU.
5. **OPERACIONES TRANSVERSALES**: Responsable de genero e inclusion, responsable de comunicacion y visibilidad UE, asistente de sistematizacion.
6. **PERSONAL DE MEDICION**: Encuestadores/as linea base/final, digitadores, supervisor de campo. Solo si volumen >200 encuestas y M&E no puede cubrir.

Reglas de costos:
- Costos de referencia reales de Bolivia (BOB a EUR).
- Campo `referencia_costo` indica que item de la tabla de referencia se uso.
- `total = coste_mensual_eur x meses`.
- `total_rrhh_eur = suma de todos los total_eur`.
- Tipo de cambio EUR/BOB: ~7.85.
- Funciones descritas en 1-2 oraciones concretas.

## 6. Logica de Validacion

En `on_complete()`:

1. **personal requerido**: Si `rrhh_data.get("personal")` esta vacio, lanza `ValueError("Se requiere al menos un puesto de personal en la tabla RRHH.")`.
2. **Guardado**: `bus.set(Keys.F8_RRHH, rrhh_data)`, versionado y marca completo.

## 7. Reglas de Negocio

- La duracion de ningun cargo puede exceder el horizonte del proyecto (`horizonte_meses`).
- Distinguir personal directo (tecnico, coordinacion) vs indirecto (administrativo).
- Costos coherentes con el presupuesto A.3 aprobado (categoria RRHH).
- Cada perfil incluye: cargo, tipo, perfil minimo, dedicacion %, duracion, salario mensual EUR, total EUR, resultados asignados.
- Costos de referencia: salarios reales de Bolivia, conversion BOB a EUR.
- El bloque es **no opcional** (`optional = False`).
- Se requiere al menos 1 puesto de personal para completar el bloque.

## 8. Esquema JSON de Respuesta

```json
{
  "personal": [
    {
      "cargo": "string",
      "tipo": "string (directo | indirecto)",
      "perfil_minimo": "string",
      "dedicacion_porcentaje": "integer (0-100)",
      "duracion_meses": "integer",
      "salario_mensual_eur": "number",
      "total_eur": "number",
      "resultados_asignados": ["string (ej: R1, R2)"]
    }
  ],
  "resumen_rrhh": {
    "total_personal_directo_eur": "number",
    "total_personal_indirecto_eur": "number",
    "total_rrhh_eur": "number",
    "porcentaje_presupuesto_total": "number",
    "n_puestos_directos": "integer",
    "n_puestos_indirectos": "integer"
  },
  "notas_rrhh": ["string"]
}
```

V1 schema alternativo (desde `FASE8_RRHH_PROMPT`):
```json
{
  "roles": [
    {
      "rol": "string",
      "categoria": "string (Coordinacion | Personal Tecnico | Personal Administrativo | Monitoreo y Evaluacion | Operaciones Transversales | Personal de Medicion)",
      "perfil": "string",
      "funciones": "string",
      "dedicacion_jornadas_mes": "integer",
      "meses": "integer",
      "coste_mensual_eur": "number",
      "coste_mensual_bob": "number",
      "total_eur": "number",
      "referencia_costo": "string"
    }
  ],
  "total_rrhh_eur": "number",
  "tipo_cambio_eur_bob": "number"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario con textboxes JSON editables)
- **Titulo mostrado**: "Recursos Humanos del Proyecto"
- **Subtitulo**: "Roles, perfiles minimos, dedicacion (%), duracion y costo mensual EUR"
- **Campos presentados**:

| Campo | Label | Tipo | Altura |
|---|---|---|---|
| `_tb_personal` | Personal del Proyecto (directo e indirecto) | textbox JSON | 300px |
| `_tb_resumen` | Resumen RRHH (totales y porcentaje del presupuesto) | textbox JSON | 140px |
| `_tb_notas` | Notas sobre el equipo | textbox JSON | 60px |

- **Pre-llenado**: Se carga desde `Keys.F8_RRHH` o desde draft guardado.
- **Boton IA**: Genera tabla RRHH completa basada en Gantt y presupuesto.

## 10. Dependencias de Servicios

- **AIService**: Para generar la tabla RRHH via LLM.
- **RAGService**: Consulta `pcm_knowledge` para contexto de RRHH en proyectos UE.

Archivos fuente:
- Bloque: `src/formulador/blocks/formulador/block_f8_rrhh.py`
- Prompt V2: `src/formulador/prompts/fase7_11.py` (`PROMPT_RRHH`)
- Prompt V1: `src/formulador/config/prompts/_fase7_11.py` (`FASE8_RRHH_PROMPT`)
- Schema key: `Keys.F8_RRHH` = `"datos.f8.rrhh"`
