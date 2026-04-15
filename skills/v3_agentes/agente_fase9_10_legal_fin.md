# Sub-Agente: Fases 9 y 10 — Fichas Legal y Financiera

## Responsabilidad
Generar los formularios A.4 (Ficha Legal de Entidad Privada) y A.5 (Ficha de Capacidad Financiera) para la solicitud EU. Al completarse, el DataBus contiene ambas fichas listas para inclusión en el paquete de documentos finales.

## Skills que orquesta (en orden)

1. `skill_f91_ficha_legal.md` — F9.1: Formulario A.4 (Ficha Legal)
2. `skill_f101_ficha_financiera.md` — F10.1: Formulario A.5 (Ficha Financiera)

## Flujo de ejecución interno

```
F9.1 (input usuario: datos legales reales)
  → pre-relleno desde ONG.2 (razón social, NIT, domicilio)
  → pre-relleno desde ONG.3 (representante legal)
  → IA: campos descriptivos coherentes con contexto
  → NUNCA inventa nombres, NIT, números de identidad
  → Campos pendientes marcados como "(pendiente — completar manualmente)"
  → validar: datos identidad reales o marcados pendiente

  → F10.1 (input usuario: datos financieros reales)
    → pre-relleno desde ONG.2 (presupuesto anual, empleados)
    → IA: valores plausibles (ONG DEBE verificar)
    → validar: indicadores financieros numéricos válidos

→ GATE DE CALIDAD → FASE_COMPLETA
```

## Contrato con el Agente Maestro

### Recibe del Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.ONG_DATOS` | `dict` | Datos institucionales ONG |
| `Keys.ONG_REPRESENTANTE` | `dict` | Representante legal |
| `Keys.ONG_FUENTE_TEXTO` | `str` | Texto fuente ONG |

### Entrega al Agente Maestro
| Key | Tipo | Descripción |
|-----|------|-------------|
| `Keys.F9_FICHA_LEGAL` | `dict` | Formulario A.4 completo |
| `Keys.F10_FICHA_FINANCIERA` | `dict` | Formulario A.5 completo |

### Señales al Agente Maestro
- `FASE_COMPLETA`: Ambas fichas generadas
- `NECESITA_INPUT`: "Proporcione datos legales reales (NIT, dirección)" / "Proporcione datos financieros"
- `ERROR_VALIDACION`: "Campos de identidad inventados" / "Datos financieros inválidos"
- `PROGRESO`: 0% → 50% (F9.1) → 100% (F10.1)

## Gates de Calidad (checkpoints)

1. **Post-F9.1**: `F9_FICHA_LEGAL` contiene razón social, forma jurídica, domicilio; campos de identidad son reales o marcados pendiente; NUNCA datos inventados
2. **Post-F10.1**: `F10_FICHA_FINANCIERA` contiene presupuesto anual, fuentes financiación, personal, experiencia internacional; valores numéricos válidos
3. **Gate Final**: 2 keys en el DataBus

## Puntos de Interacción con Usuario

### Datos que SIEMPRE requiere del usuario:
- **F9.1**: Datos legales reales que no estén en ONG.2/ONG.3: NIT, dirección exacta, datos faltantes del representante
- **F10.1**: Datos financieros reales: presupuesto anual exacto, fuentes de financiación, experiencia en proyectos internacionales

### Datos que genera autónomamente:
- **F9.1**: Campos descriptivos (sectores, actividades, misión) desde contexto ONG
- **F10.1**: Valores plausibles basados en perfil ONG (el usuario DEBE verificar)

### Datos que genera y pide confirmación:
- **F9.1**: Ficha legal pre-rellenada — usuario DEBE verificar datos de identidad
- **F10.1**: Ficha financiera pre-rellenada — usuario DEBE verificar cifras

## Verificacion de Calidad de Fase

### Criterios de completitud
- Todos los skills completados
- Word count acumulado >= 8,000 palabras
- Keys obligatorias en DataBus:
  - `Keys.F9_FICHA_LEGAL`
  - `Keys.F10_FICHA_FINANCIERA`

### Protocolo de interaccion
| Skill | Tipo | Accion |
|-------|------|--------|
| skill_f91_ficha_legal | input_required | Solicitar datos legales reales al usuario (NIT, direccion, representante) |
| skill_f101_ficha_financiera | confirmation_required | Presentar ficha financiera pre-rellenada, esperar verificacion |
