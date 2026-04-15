# Formatos de Salida — Documentos del Análisis de Riesgos

> Este archivo define los templates exactos para cada documento generado en el PASO 7.

---

## Documento 1: Registro de Riesgos (Risk Register)

### Formato de tabla completa

```
| ID | Categoría | Riesgo | Causa Raíz | Consecuencia | Nivel ML | Fase | P | I | Severidad | Zona | Estrategia | Acciones Mitigación | Responsable | Indicador Alerta | P_res | I_res | Sev_res | Estado |
```

### Campos detallados

| Campo | Tipo | Descripción |
|-------|------|-------------|
| ID | String | R-001, R-002... secuencial |
| Categoría | Enum | Una de las 8 categorías del skill |
| Riesgo | Texto | Descripción específica del evento incierto |
| Causa Raíz | Texto | Factor(es) que originan el riesgo |
| Consecuencia | Texto | Impacto concreto si se materializa |
| Nivel ML | Enum | Actividad / Resultado / Obj. Específico / Obj. General |
| Fase | Enum | Inicio / Ejecución / Cierre / Transversal |
| P | Int 1-5 | Probabilidad |
| I | Int 1-5 | Impacto |
| Severidad | Int 1-25 | P × I |
| Zona | Enum | Crítica / Alta / Media / Baja |
| Estrategia | Enum | Evitar / Mitigar / Transferir / Aceptar / Escalar |
| Acciones Mitigación | Lista | 1-3 acciones concretas |
| Responsable | Texto | Rol o persona responsable |
| Indicador Alerta | Texto | Señal temprana de materialización |
| P_res | Int 1-5 | Probabilidad residual post-mitigación |
| I_res | Int 1-5 | Impacto residual post-mitigación |
| Sev_res | Int 1-25 | Severidad residual |
| Estado | Enum | Activo / En monitoreo / Mitigado / Materializado / Cerrado |

---

## Documento 2: Matriz de Probabilidad-Impacto (Visualización)

### Estructura de la matriz 5×5

```
                        IMPACTO
              1        2        3        4        5
          Muy Bajo   Bajo    Medio    Alto   Muy Alto
    ┌────────┬────────┬────────┬────────┬────────┐
  5 │  5 🟡  │ 10 🟠  │ 15 🔴  │ 20 🔴  │ 25 🔴  │ Casi Seguro
    ├────────┼────────┼────────┼────────┼────────┤
P 4 │  4 🟢  │  8 🟡  │ 12 🟠  │ 16 🔴  │ 20 🔴  │ Probable
R   ├────────┼────────┼────────┼────────┼────────┤
O 3 │  3 🟢  │  6 🟡  │  9 🟡  │ 12 🟠  │ 15 🔴  │ Posible
B   ├────────┼────────┼────────┼────────┼────────┤
. 2 │  2 🟢  │  4 🟢  │  6 🟡  │  8 🟡  │ 10 🟠  │ Improbable
    ├────────┼────────┼────────┼────────┼────────┤
  1 │  1 🟢  │  2 🟢  │  3 🟢  │  4 🟢  │  5 🟡  │ Muy Improbable
    └────────┴────────┴────────┴────────┴────────┘
```

Cada celda debe listar los IDs de riesgos que caen en esa posición.
Si se genera como imagen (script), usar colores: rojo (#E74C3C), naranja (#F39C12),
amarillo (#F1C40F), verde (#27AE60).

---

## Documento 3: Plan de Respuesta a Riesgos

### Formato tabla

| ID | Riesgo (resumen) | Estrategia | Acciones de Mitigación | Responsable | Plazo | Costo Estimado | Indicador de Efectividad | Severidad Residual |
|----|-------------------|------------|------------------------|-------------|-------|----------------|--------------------------|-------------------|

### Reglas de llenado

- **Riesgos zona Crítica (🔴):** Obligatorio tener al menos 2 acciones de mitigación
- **Riesgos zona Alta (🟠):** Obligatorio tener al menos 1 acción de mitigación
- **Riesgos zona Media (🟡):** Plan de contingencia documentado
- **Riesgos zona Baja (🟢):** Basta con "Aceptar + monitoreo pasivo"

---

## Documento 4: Resumen Ejecutivo de Riesgos

### Estructura narrativa (1-2 páginas)

```markdown
# Resumen Ejecutivo — Análisis de Riesgos
## [Nombre del Proyecto]

### 1. Panorama General de Riesgos
[Párrafo: N riesgos identificados, distribución por zona y categoría,
Índice de Exposición al Riesgo = X%]

### 2. Perfil de Riesgo del Proyecto
[Párrafo: Interpretación del IER. El proyecto presenta un nivel de
riesgo [bajo/moderado/alto/muy alto]. Las áreas de mayor exposición
son [categorías principales]. ]

### 3. Riesgos Críticos (Top 5)
[Tabla resumida de los 5 riesgos de mayor severidad con su
estrategia de respuesta]

### 4. Reserva de Contingencia
[Si hay datos financieros: EMV total, % del presupuesto recomendado
como contingencia. Si no hay datos: declaración cualitativa.]

### 5. Recomendaciones
[3-5 recomendaciones priorizadas para la gestión de riesgos del proyecto]

### 6. Conclusión
[Párrafo: El proyecto es viable con la implementación del plan de
mitigación propuesto. Los riesgos identificados son gestionables
siempre que se mantenga el monitoreo activo y se asignen los
recursos de contingencia.]
```

---

## Documento 5: Plan de Monitoreo de Riesgos

### Formato

```markdown
# Plan de Monitoreo de Riesgos — [Nombre del Proyecto]

## 1. Gobernanza del Riesgo
- **Responsable principal:** [Cargo]
- **Comité de riesgos:** [Composición]
- **Frecuencia de revisión:** [Semanal/Quincenal/Mensual]
- **Herramienta de seguimiento:** [Spreadsheet/Software/Otro]

## 2. Proceso de Monitoreo
1. Revisar estado de cada riesgo activo
2. Verificar indicadores de alerta temprana
3. Evaluar efectividad de acciones de mitigación
4. Identificar nuevos riesgos emergentes
5. Actualizar severidades si el contexto cambió
6. Reportar al comité directivo/financiador

## 3. Indicadores de Alerta Temprana
[Tabla: ID Riesgo | Indicador | Umbral de Alerta | Fuente de Datos]

## 4. Protocolo de Escalamiento
- Severidad ≤ 9: Gestión del equipo técnico
- Severidad 10-14: Informar al coordinador del proyecto
- Severidad ≥ 15: Escalar al comité directivo + financiador
- Riesgo materializado: Activar plan de contingencia + informe de incidente

## 5. Formato de Reporte de Estado
[Tabla: ID | Riesgo | Estado Anterior | Estado Actual | Tendencia ↑↓→ |
 Acciones Realizadas | Próximas Acciones]
```

---

## Documento 6 (Opcional): Formato Horizon Europe

### Tabla CE estándar

| WP | No | Description of Risk | Likelihood (L/M/H) | Impact (L/M/H) | Risk Mitigation Measures |
|----|:--:|---------------------|:-------------------:|:---------------:|--------------------------|

**Reglas específicas CE:**
- 5-10 riesgos máximo
- Distribuir en: managerial, technical, business
- Likelihood evaluada DESPUÉS de considerar las medidas de mitigación
- No poner todo en "Low" — mínimo 2-3 en "Medium"
- Incluir un riesgo ético si el proyecto involucra datos/personas

---

## Documento 7 (Opcional): Supuestos Actualizados — Marco Lógico

### Tabla de correspondencia

| Nivel ML | Supuesto Original | Riesgo Asociado | ID Riesgo | Severidad | Validación del Supuesto |
|----------|-------------------|-----------------|-----------|:---------:|------------------------|

**Regla:** Por cada supuesto del marco lógico, debe existir al menos un riesgo
en el registro que represente su inversión. Si un supuesto no tiene riesgo
asociado, o se crea uno o se justifica por qué el supuesto se mantiene sin riesgo.
