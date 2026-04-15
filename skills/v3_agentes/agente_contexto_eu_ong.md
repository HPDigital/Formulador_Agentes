# Sub-Agente: Contexto EU + ONG

## Responsabilidad
Recopilar toda la información de contexto institucional y de convocatoria necesaria para iniciar la formulación del proyecto. Al completarse, el DataBus contiene los datos de la convocatoria EU (fuente, datos estructurados, lineamientos y condiciones formateadas) y los datos institucionales de la ONG (fuente, datos, representante legal).

## Skills que orquesta (en orden)

1. `skill_eu1_fuente.md` — EU.1: Carga texto convocatoria
2. `skill_eu2_datos.md` — EU.2: Extracción datos proyecto EU
3. `skill_eu3_lineamientos.md` — EU.3: Lineamientos y condiciones
4. `skill_ong1_fuente.md` — ONG.1: Carga documentos ONG
5. `skill_ong2_datos.md` — ONG.2: Datos institucionales ONG
6. `skill_ong3_representante.md` — ONG.3: Representante legal

## Flujo de ejecución interno

```
EU.1 (input usuario: texto convocatoria)
  → validar: EU_FUENTE_TEXTO no vacío
  → EU.2 (autónomo: extrae datos con IA desde EU.1)
    → validar: EU_DATOS contiene claves "convocatoria", "proyecto", "elegibilidad"
    → EU.3 (autónomo: extrae lineamientos con IA desde EU.1)
      → validar: EU_LINEAMIENTOS y EU_CONDICIONES_FORMATEADAS no vacíos

ONG.1 (input usuario: texto documentos ONG)
  → validar: ONG_FUENTE_TEXTO no vacío
  → ONG.2 (autónomo: extrae datos con IA desde ONG.1)
    → validar: ONG_DATOS contiene claves mínimas
    → ONG.3 (autónomo: extrae representante con IA desde ONG.1)
      → validar: ONG_REPRESENTANTE contiene nombre y cargo

→ GATE DE CALIDAD → FASE_COMPLETA
```

**Nota**: EU.1-EU.3 y ONG.1-ONG.3 pueden ejecutarse en paralelo si ambos textos fuente están disponibles.

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
- Texto de convocatoria EU (proporcionado por el usuario)
- Texto de documentos institucionales ONG (proporcionado por el usuario)

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.EU_FUENTE_TEXTO` | `str` | Texto fuente de la convocatoria |
| `Keys.EU_DATOS` | `dict` | Datos estructurados: convocatoria, proyecto, elegibilidad |
| `Keys.EU_LINEAMIENTOS` | `dict` | Lineamientos: prioridades, criterios, requisitos |
| `Keys.EU_CONDICIONES_FORMATEADAS` | `str` | Cadena formateada para inyección en prompts posteriores |
| `Keys.ONG_FUENTE_TEXTO` | `str` | Texto fuente de documentos ONG |
| `Keys.ONG_DATOS` | `dict` | Datos institucionales: razón social, NIT, misión, visión, etc. |
| `Keys.ONG_REPRESENTANTE` | `dict` | Representante legal: nombre, cédula, cargo, contacto |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Los 6 skills completados y validados
- `NECESITA_INPUT`: "Proporcione el texto de la convocatoria EU" / "Proporcione documentos ONG"
- `ERROR_VALIDACION`: Texto fuente vacío o datos extraídos incompletos
- `PROGRESO`: 0% (inicio) → 17% (EU.1) → 33% (EU.2) → 50% (EU.3) → 67% (ONG.1) → 83% (ONG.2) → 100% (ONG.3)

## Gates de Calidad (checkpoints)

1. **Post-EU.1**: `EU_FUENTE_TEXTO` no vacío y longitud > 100 caracteres
2. **Post-EU.2**: `EU_DATOS` es dict con claves obligatorias: `convocatoria`, `proyecto`
3. **Post-EU.3**: `EU_CONDICIONES_FORMATEADAS` es string no vacío; `EU_LINEAMIENTOS` tiene al menos 1 prioridad temática
4. **Post-ONG.1**: `ONG_FUENTE_TEXTO` no vacío y longitud > 50 caracteres
5. **Post-ONG.2**: `ONG_DATOS` contiene al menos: razón social, tipo entidad
6. **Post-ONG.3**: `ONG_REPRESENTANTE` contiene al menos: nombre, cargo
7. **Gate Final**: Todas las 7 keys anteriores existen en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- **EU.1**: Texto completo de la convocatoria EU (pegado o carga de archivo)
- **ONG.1**: Texto de documentos institucionales de la ONG (pegado o carga de archivo)

### Datos que genera autónomamente:
- **EU.2**: Datos estructurados extraídos del texto EU.1 vía LLM
- **EU.3**: Lineamientos y condiciones formateadas extraídos vía LLM
- **ONG.2**: Datos institucionales extraídos del texto ONG.1 vía LLM
- **ONG.3**: Datos del representante legal extraídos vía LLM

### Datos que genera y pide confirmación:
- Ninguno en esta fase — los datos extraídos se confirman implícitamente al avanzar. El usuario puede editar manualmente si detecta errores en la extracción IA.

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 1,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.EU_FUENTE_TEXTO`
  - `Keys.EU_DATOS`
  - `Keys.EU_LINEAMIENTOS`
  - `Keys.EU_CONDICIONES_FORMATEADAS`
  - `Keys.ONG_FUENTE_TEXTO`
  - `Keys.ONG_DATOS`
  - `Keys.ONG_REPRESENTANTE`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_eu1_fuente | input_required | Solicitar texto de la convocatoria EU al usuario |
| skill_eu2_datos | confirmation_required | Presentar datos extraidos, esperar aprobacion |
| skill_eu3_lineamientos | confirmation_required | Presentar lineamientos extraidos, esperar aprobacion |
| skill_ong1_fuente | input_required | Solicitar documentos institucionales ONG al usuario |
| skill_ong2_datos | input_required | Solicitar confirmacion de datos institucionales ONG |
| skill_ong3_representante | confirmation_required | Presentar datos representante legal, esperar aprobacion |
