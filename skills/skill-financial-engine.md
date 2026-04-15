---
name: skill-financial-engine
description: |
  Motor económico-financiero del proyecto. Construye UN SOLO presupuesto
  coherente desde las acciones de cada OE/RE. Genera estados financieros,
  flujo de caja, plan de adquisiciones, contrataciones y cuadros de RRHH.
  Todos los outputs financieros se derivan de la misma base de datos.
---

# Skill: Financial Engine — Motor Económico-Financiero

## Propósito

Construir un sistema presupuestario ÚNICO y coherente para el proyecto,
donde todos los datos financieros se derivan de una sola fuente de verdad:
las acciones definidas para cada Resultado Esperado de cada Objetivo Específico.

**Problema que resuelve**: En la primera prueba, el documento mostró 3 montos
de presupuesto diferentes (EUR 100K, 487K, 780K) porque cada sección generó
cifras independientemente. Este skill garantiza UN SOLO presupuesto.

## Principio fundamental

```
OE1 → RE1.1 → Acciones → Costos unitarios → Líneas presupuestarias
OE1 → RE1.2 → Acciones → Costos unitarios → Líneas presupuestarias
OE2 → RE2.1 → Acciones → Costos unitarios → Líneas presupuestarias
...
                                              ↓
                              PRESUPUESTO CONSOLIDADO (único)
                                              ↓
                    ┌─────────────┼──────────────┼──────────────┐
            Formato A.3    Flujo de caja    RRHH tabla    Adquisiciones
            (6 categorías)  (mensual)       (6 categorías)  (plan)
```

TODOS los outputs financieros son VISTAS del mismo dataset base.
Cambiar un costo en una acción se refleja automáticamente en todos.

## Inputs requeridos (datos inmutables)

Del sistema de datos canónicos (ContextMemory layer='base'):

| Dato | Fuente | Ejemplo |
|------|--------|---------|
| `canonical.duracion_meses` | gantt_cronograma | 24 meses |
| `canonical.presupuesto_total_eur` | convocatoria | EUR 350,000 |
| `canonical.pais` | donde_localizacion | Bolivia |
| Acciones por OE/RE | actividades (validada) | 15-25 acciones |
| Costos unitarios | costos_unitarios (validada) | EUR/unidad por acción |
| Indicadores | indicadores (validada) | 1 por acción |
| Logframe | logframe_marco_logico (validada) | 4 niveles |

## Outputs generados

### 1. Presupuesto consolidado (Formato A.3 UE)

Tabla con 6 categorías obligatorias UE:

| Categoría | Subcategorías | Regla |
|-----------|--------------|-------|
| **1. Recursos Humanos** | Salarios, honorarios, per diem | Max 50% del total |
| **2. Viajes** | Transporte, alojamiento, subsistencia | Realista para Bolivia |
| **3. Equipamiento y Suministros** | Compra, alquiler, materiales | Inventariable >EUR 500 |
| **4. Oficina Local** | Alquiler, servicios, comunicaciones | Max 10% del total |
| **5. Otros Costos Directos** | Capacitación, publicaciones, auditoría | Auditoría obligatoria |
| **6. Otros** | Evaluación, visibilidad, imprevistos | — |
| **Subtotal Costos Directos** | Suma 1-6 | — |
| **7. Costos Indirectos** | Administrativos | Max 7% de directos |
| **TOTAL** | Directos + Indirectos | = canonical.presupuesto_total_eur |

**Regla C17**: Imprevistos max 5% de costos directos.
**Regla C12**: Costos de referencia Bolivia, BOB→EUR TC 7.85.

### 2. Desglose por OE/RE (trazabilidad)

| OE | RE | Acción | Cat. UE | Unidad | Cant. | Precio Unit. EUR | Total EUR |
|----|----|----|---------|--------|-------|-----------------|-----------|
| OE1 | RE1.1 | A1.1.1 Talleres | 5 | taller | 12 | 450 | 5,400 |
| OE1 | RE1.1 | A1.1.2 Materiales | 3 | kit | 200 | 35 | 7,000 |
| ... | ... | ... | ... | ... | ... | ... | ... |

Cada línea se mapea a:
- Un Resultado Esperado
- Una categoría UE (1-6)
- Un indicador de ejecución (IND_EJ_VIXX_AYY)

### 3. Flujo de caja mensual

| Categoría | Mes 1 | Mes 2 | ... | Mes 24 | Total |
|-----------|-------|-------|-----|--------|-------|
| 1. RRHH | X | X | ... | X | — |
| 2. Viajes | — | X | ... | — | — |
| ... | ... | ... | ... | ... | — |
| **Total mensual** | — | — | ... | — | — |
| **Acumulado** | — | — | ... | — | — |

Distribución temporal basada en el Gantt:
- Acción en Mes 3-6 → costos distribuidos en esos meses
- RRHH distribuido uniformemente durante duración del cargo
- Equipamiento en mes de adquisición

### 4. Tabla de RRHH

| Cargo | Categoría UE | Tipo | Dedicación % | Meses | Salario/mes EUR | Total EUR |
|-------|-------------|------|-------------|-------|----------------|-----------|
| Coordinador General | Coordinación | Directo | 100 | 24 | 1,800 | 43,200 |
| Técnico Agrónomo | Personal Técnico | Directo | 100 | 24 | 1,200 | 28,800 |
| ... | ... | ... | ... | ... | ... | ... |

**Regla C11**: 6 categorías obligatorias.
**Regla C12**: Costos referencia Bolivia.

Costos de referencia Bolivia:
- Coordinador senior: BOB 14,000-18,000/mes (EUR 1,780-2,290)
- Técnico especialista: BOB 8,000-12,000/mes (EUR 1,020-1,530)
- Asistente administrativo: BOB 5,000-7,000/mes (EUR 640-890)
- Consultor externo: BOB 1,500-3,000/día (EUR 190-380)
- Chofer/logístico: BOB 4,000-5,500/mes (EUR 510-700)
- Encuestador/facilitador: BOB 200-400/día (EUR 25-50)

### 5. Plan de adquisiciones

| Item | Tipo | Categoría UE | Método | Monto EUR | Fecha estimada |
|------|------|-------------|--------|-----------|----------------|
| Equipos riego | Bien | 3 | Licitación | 25,000 | Mes 3 |
| Semillas certificadas | Insumo | 3 | Compra directa | 8,000 | Mes 4 |
| Estudio suelos | Servicio | 4 | Contratación | 5,000 | Mes 2 |
| ... | ... | ... | ... | ... | ... |

Método según PRAG:
- < EUR 20,000: Procedimiento negociado (compra directa)
- EUR 20,000-100,000: Licitación local competitiva
- > EUR 100,000: Licitación internacional

### 6. Plan de contrataciones

| Posición/Servicio | Tipo contrato | Duración | Monto EUR | Mes inicio | Perfil requerido |
|-------------------|--------------|----------|-----------|------------|-----------------|
| Coordinador | Laboral | 24 meses | 43,200 | Mes 1 | Ing. Agrónomo, 10+ años PCM |
| Consultor MEAL | Servicio | 6 meses | 10,800 | Mes 1 | Especialista M&E, 5+ años |
| ... | ... | ... | ... | ... | ... |

### 7. Previsión de estados financieros

#### 7.1 Estado de flujo de efectivo proyectado

| Concepto | Año 1 | Año 2 | Total |
|----------|-------|-------|-------|
| **Ingresos** | | | |
| Desembolso UE (80%) | X | X | — |
| Contrapartida ONG (10%) | X | X | — |
| Contrapartida local (10%) | X | X | — |
| **Total Ingresos** | — | — | — |
| **Egresos** | | | |
| Cat. 1 RRHH | X | X | — |
| Cat. 2 Viajes | X | X | — |
| Cat. 3 Equipamiento | X | X | — |
| Cat. 4 Oficina local | X | X | — |
| Cat. 5 Otros directos | X | X | — |
| Cat. 7 Indirectos | X | X | — |
| **Total Egresos** | — | — | — |
| **Saldo periodo** | — | — | — |
| **Saldo acumulado** | — | — | — |

#### 7.2 Cofinanciación

| Fuente | Monto EUR | % | Tipo | Estado |
|--------|-----------|---|------|--------|
| UE (financiador principal) | X | 80% | Subvención | Solicitado |
| ONG ejecutora | X | 10% | Especie/efectivo | Comprometido |
| Municipio | X | 5% | Especie | Carta compromiso |
| Beneficiarios | X | 5% | Mano de obra | Acta asamblea |
| **TOTAL** | — | 100% | | |

**Regla**: Cofinanciación mínima según convocatoria (típicamente 10-20%).

## Validaciones automáticas

El skill verifica automáticamente:

| Validación | Regla | Severidad |
|-----------|-------|-----------|
| Total = canonical.presupuesto_total_eur | Exacto ±1% | ERROR |
| Costos indirectos ≤ 7% directos | C17 | ERROR |
| Imprevistos ≤ 5% directos | C17 | ERROR |
| RRHH tiene 6 categorías | C11 | ERROR |
| Costos referencia Bolivia ±20% | C12 | WARNING |
| Cada acción tiene línea presupuestaria | C7 | ERROR |
| 100% acciones del logframe presentes | C7 | ERROR |
| Flujo mensual ≥ 0 (no déficit) | Financiero | WARNING |
| Cofinanciación ≥ mínimo convocatoria | EU | ERROR |
| Duración RRHH ≤ duración proyecto | C20 | ERROR |

## Algoritmo de construcción

```
1. LEER datos inmutables (canonical)
   - presupuesto_total_eur (techo)
   - duracion_meses
   - pais (para costos referencia)

2. LEER acciones validadas (de celda actividades)
   - Lista de acciones con: OE, RE, descripción, responsable, duración, mes_inicio, mes_fin

3. LEER costos unitarios (de celda costos_unitarios)
   - Costo por acción con: unidad, cantidad, precio_unitario

4. CONSTRUIR líneas presupuestarias
   Para cada acción:
     - Asignar categoría UE (1-6) según tipo de costo
     - Calcular total = cantidad × precio_unitario
     - Asignar meses según Gantt

5. CONSOLIDAR por categoría UE
   - Subtotal por categoría
   - Subtotal costos directos
   - Costos indirectos = 7% de directos
   - TOTAL

6. VERIFICAR contra techo presupuestario
   Si TOTAL > canonical.presupuesto_total_eur:
     - Señalar exceso
     - Sugerir ajustes (reducir cantidades, no eliminar acciones)
   Si TOTAL < 80% del techo:
     - Señalar subejecutado
     - Sugerir ampliaciones

7. GENERAR todas las vistas (flujo, RRHH, adquisiciones, contrataciones)

8. GUARDAR como datos inmutables
   canonical.presupuesto_total_eur = TOTAL calculado
```

## Archivos que usa este skill

**Lee:**
- `memory/services.py` → get_canonical_data() para datos inmutables
- Celda `actividades` (output_text) → lista de acciones
- Celda `costos_unitarios` (output_text) → costos por acción
- Celda `logframe_marco_logico` (output_text) → estructura lógica
- Celda `gantt_cronograma` (output_text) → temporalidad

**Escribe:**
- Celda `presupuesto` → Tabla consolidada formato A.3
- Celda `rrhh_recursos_humanos` → Tabla RRHH 6 categorías
- Celda `gantt_cronograma` → Gantt con costos mensuales
- ContextMemory → `canonical.presupuesto_total_eur` (actualizado)

**Valida:**
- Coherencia total vs techo
- Costos indirectos ≤ 7%
- Imprevistos ≤ 5%
- 100% acciones con línea presupuestaria
- RRHH duración ≤ proyecto duración

## Integración con el sistema V4

Este skill se implementará como:

1. **Servicio Python** (`apps/agents/services/financial_engine.py`)
   - Clase `FinancialEngine` con métodos para cada output
   - Recibe canonical + acciones + costos como input
   - Retorna tablas markdown listas para el LLM/export

2. **Celda especial** en el notebook
   - Cuando se ejecuta la celda `presupuesto`, el orchestrator llama a
     `FinancialEngine.build_consolidated_budget()` en vez del LLM genérico
   - El resultado es una tabla determinística (no alucinada por LLM)

3. **Validador post-generación**
   - Cada celda que mencione montos se valida contra canonical.presupuesto_total_eur
   - Si hay discrepancia → status = 'needs_review'

## Notas técnicas

- Moneda del proyecto: EUR (siempre)
- Moneda local: BOB (Bolivia)
- Tipo de cambio referencial: 1 EUR = 7.85 BOB
- Los costos unitarios se investigan para el contexto Bolivia
- El presupuesto UE formato A.3 es la vista oficial para el financiador
- El documento madre incluye versión narrativa + tabla resumen
- Los anexos incluyen versión detallada
