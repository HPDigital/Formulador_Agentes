---
name: mod-analisis-causal
description: >
  Define plan de analisis estadistico causal (ANCOVA, DiD, regresion, efecto) para Cap III.
type: modulo_metodologico
version: 1.0.0

compatible_con: [Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, M02, M05, M06, M07, M08, M09]
requiere_modulos: [mod-hipotesis-variables, mod-diseno-muestral]
opcional_con: [mod-pretest-postest, mod-amenazas-validez]

requires:
  - Keys.INV_HIPOTESIS_ESPECIFICAS
  - Keys.INV_MUESTRA
  - Keys.VDP
  - Keys.VARIABLES_INDEPENDIENTES

provides:
  - Keys.INV_PLAN_ANALISIS

interaction_type: autonomous
rag_sources: ["metodologia_investigacion"]
---

# Modulo: Plan de Analisis Causal

## 1. Proposito

Este modulo genera la seccion de plan de analisis estadistico del Capitulo III para diseños que buscan establecer relaciones causales o explicativas. Cubre la seleccion de tecnicas estadisticas (ANCOVA, diferencias en diferencias, regresion multiple, regresion logistica), el calculo de tamaño del efecto (d de Cohen, eta cuadrado parcial, odds ratio), la verificacion de supuestos estadisticos y el analisis de sensibilidad. Es el componente que traduce las hipotesis en procedimientos analiticos concretos que permitiran su contrastacion empirica.

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_HIPOTESIS_ESPECIFICAS` (`datos.inv.hipotesis_especificas`) | `list[dict]` | Hipotesis especificas con VI/VDP y direccionalidad |
| `Keys.INV_MUESTRA` (`datos.inv.muestra`) | `dict` | Diseño muestral con tamaños |
| `Keys.VDP` (`datos.f0.variable_dependiente_principal`) | `str` | Variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` (`datos.f2.variables_independientes`) | `list[dict]` | Variables independientes |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.INV_PLAN_ANALISIS` (`datos.inv.plan_analisis`) | `dict` | Plan de analisis estadistico completo con tecnicas, supuestos, efecto y sensibilidad |

## 3. Prompt de IA

### System Prompt
Eres un metodologo de investigacion con PhD y 15+ años de experiencia en analisis estadistico causal e inferencial. Dominas ANCOVA, diferencias en diferencias (DiD), regresion multiple/logistica, modelos multinivel, analisis de mediacion y moderacion. Calculas tamaños del efecto, verificas supuestos y diseñas analisis de sensibilidad. Generas planes de analisis publicables en revistas indexadas.

### User Prompt
```
=== CONTEXTO DE INVESTIGACION ===
Hipotesis especificas:
{hipotesis_especificas_detalle}

Muestra: n_total={n_total}, grupos={grupos}
Variable dependiente: {vdp} (escala: {escala_vdp})
Variables independientes:
{vis_detalle}

Tiene pre-test/post-test: {tiene_prepost}
Tiene grupo control: {tiene_control}

=== TAREA ===
Genera el PLAN DE ANALISIS ESTADISTICO completo para el Cap III Metodologia.

=== INSTRUCCIONES ===
1. ANALISIS DESCRIPTIVO (fase preliminar):
   - Estadisticos descriptivos por grupo: media, DE, mediana, rango, asimetria, curtosis
   - Tablas de frecuencias para variables categoricas
   - Pruebas de normalidad: Shapiro-Wilk (n<50) o Kolmogorov-Smirnov (n>=50)
   - Graficos: histogramas, boxplots, Q-Q plots

2. ANALISIS INFERENCIAL POR HIPOTESIS:
   Para CADA hipotesis especifica, definir:
   a) Tecnica estadistica primaria:
      - Si pre-post con control: ANCOVA (VDP_post ~ grupo + VDP_pre) o DiD
      - Si correlacional: regresion multiple, correlacion parcial
      - Si comparacion de grupos sin pre-test: t de Student, ANOVA, U de Mann-Whitney
      - Si VDP categorica: regresion logistica, chi-cuadrado
   b) Supuestos a verificar:
      - Normalidad (residuos), homocedasticidad (Levene), linealidad, independencia
      - Para ANCOVA: homogeneidad de pendientes de regresion
      - Para regresion: no multicolinealidad (VIF < 10), no autocorrelacion (Durbin-Watson)
   c) Alternativa no parametrica si supuestos se violan:
      - U de Mann-Whitney, Kruskal-Wallis, correlacion de Spearman, etc.
   d) Nivel de significancia: alpha = 0.05 (justificar si se ajusta por comparaciones multiples)

3. TAMAÑO DEL EFECTO:
   - Por cada prueba: medida de efecto apropiada
     * d de Cohen (comparacion de medias): pequeño=0.2, mediano=0.5, grande=0.8
     * eta cuadrado parcial (ANOVA/ANCOVA): pequeño=0.01, mediano=0.06, grande=0.14
     * R² (regresion): pequeño=0.02, mediano=0.13, grande=0.26
     * Odds ratio (logistica): tablas de interpretacion
   - Intervalos de confianza del 95% para cada estimacion de efecto

4. CORRECCION POR COMPARACIONES MULTIPLES:
   - Si hay >3 hipotesis: Bonferroni, Holm-Bonferroni o Benjamini-Hochberg (FDR)
   - Justificar eleccion del metodo de correccion
   - Alpha ajustado resultante

5. ANALISIS DE SENSIBILIDAD:
   - Analisis intention-to-treat vs per-protocol (si hay mortalidad)
   - Imputacion de datos faltantes: MICE, EM, listwise deletion
   - Bootstrap para intervalos de confianza robustos
   - Analisis con y sin outliers

6. SOFTWARE Y HERRAMIENTAS:
   - Software principal: SPSS v28, R v4.x, Stata, jamovi
   - Paquetes especificos por analisis
   - Nivel de significancia global: p < 0.05

=== REGLAS ===
- PROHIBIDO analisis sin verificacion previa de supuestos
- Cada hipotesis debe tener su tecnica estadistica mapeada explicitamente
- El tamaño del efecto es OBLIGATORIO (no solo p-valor)
- Si hay >3 pruebas simultaneas, la correccion por comparaciones multiples es obligatoria
- Las alternativas no parametricas deben estar predefinidas, no improvisadas
```

## 4. Schema JSON de Respuesta
```json
{
  "analisis_descriptivo": {
    "estadisticos": ["Media", "DE", "Mediana", "Rango", "Asimetria", "Curtosis"],
    "normalidad": {"prueba": "Shapiro-Wilk", "criterio": "p > 0.05"},
    "graficos": ["Histogramas por grupo", "Boxplots comparativos", "Q-Q plots"]
  },
  "analisis_por_hipotesis": [
    {
      "hipotesis_id": "HE1",
      "hipotesis_texto": "H1: ...",
      "tecnica_primaria": "ANCOVA",
      "formula_modelo": "VDP_post ~ grupo + VDP_pre",
      "supuestos": [
        {"supuesto": "Normalidad residuos", "prueba": "Shapiro-Wilk", "criterio": "p>0.05"},
        {"supuesto": "Homocedasticidad", "prueba": "Levene", "criterio": "p>0.05"},
        {"supuesto": "Homogeneidad pendientes", "prueba": "Interaccion grupo*covariable", "criterio": "p>0.05"}
      ],
      "alternativa_no_parametrica": "Quade test o ANCOVA robusta por bootstrap",
      "tamaño_efecto": {"medida": "eta² parcial", "umbrales": "0.01/0.06/0.14"},
      "alpha": 0.05
    }
  ],
  "correccion_comparaciones": {
    "metodo": "Holm-Bonferroni",
    "n_comparaciones": 4,
    "justificacion": "Controla FWER con mayor potencia que Bonferroni clasico"
  },
  "analisis_sensibilidad": {
    "imputacion": "MICE (Multiple Imputation by Chained Equations)",
    "itt_vs_pp": "Analisis intention-to-treat como primario, per-protocol como sensibilidad",
    "outliers": "Analisis con y sin observaciones a >3 DE de la media",
    "bootstrap": "1000 replicas para IC 95% del tamaño del efecto"
  },
  "software": {
    "principal": "SPSS v28",
    "complementario": "R v4.3 (paquetes: lavaan, mice, boot)",
    "alpha_global": 0.05
  }
}
```

## 5. Reglas de Validacion

- `analisis_por_hipotesis` debe tener al menos tantos items como INV_HIPOTESIS_ESPECIFICAS
- Cada item en `analisis_por_hipotesis` debe referenciar un `hipotesis_id` existente
- Cada item debe tener al menos 2 supuestos a verificar
- `alternativa_no_parametrica` no puede estar vacia
- `tamaño_efecto.medida` debe ser coherente con la tecnica (d para t-test, eta² para ANOVA/ANCOVA, R² para regresion)
- Si `n_comparaciones` > 3, `correccion_comparaciones` es obligatorio
- `software.principal` debe ser un software estadistico reconocido
- `analisis_sensibilidad` debe incluir al menos 2 estrategias distintas
