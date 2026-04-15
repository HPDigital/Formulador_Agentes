# Catalogo de formatos de tabla por tipo de seccion

## Principio

Las tablas en una plantilla de proyecto NUNCA son volcados genericos de memoria.
Cada tabla tiene un formato tematico definido por su seccion.

## Ancho util

A4 con margenes de 1 pulgada = 9026 DXA de ancho util.

---

## Tablas de 2 columnas (50/50)

Anchos: 4513 + 4513

| Seccion | Col 1 | Col 2 | Filas min |
|---|---|---|---|
| Presentacion proyecto | Dato | Valor | 8-12 |
| Glosario | Sigla / Termino | Definicion | 20+ |
| Preguntas investigacion | OE | Pregunta secundaria | 4 |
| Muestreo por grupo | Grupo | Detalle | 2 |

---

## Tablas de 3 columnas

| Seccion | Col 1 | Col 2 | Col 3 | Anchos | Filas |
|---|---|---|---|---|---|
| Arbol problemas | Nivel | ID | Enunciado | 2000+800+6226 | 15-22 |
| Stakeholders | Actor | Interes | Influencia | 3009+3009+3008 | 5-10 |

---

## Tablas de 4 columnas

| Seccion | Col 1 | Col 2 | Col 3 | Col 4 | Anchos | Filas |
|---|---|---|---|---|---|---|
| OEs con indicadores | OE | Enunciado | IOV | Meta | 800+4026+2200+2000 | 4 |
| Resultados por OE | RE | Indicador | Linea base | Meta | 3000+2826+1600+1600 | 2-3 per OE |
| Instrumentos | Instrumento | Variable | Fuente | Frecuencia | 2500+2526+2000+2000 | 4+ |

---

## Tablas de 5 columnas

| Seccion | Columnas | Anchos | Filas |
|---|---|---|---|
| Acciones por OE | Accion - Indicador - Recurso - Responsable - Plazo | 2400+2026+1600+1500+1500 | 3+ per OE |
| Operacionalizacion | Variable - Tipo - Dimensiones - Indicadores - Escala | 2000+1200+2026+2000+1800 | 6+ |
| Resumen OE-RE-FdV | OE - RE - IOV - FdV - Frecuencia | 1000+1200+2826+2500+1500 | 8+ |

---

## Tablas de 6 columnas

| Seccion | Columnas | Anchos | Filas |
|---|---|---|---|
| Hipotesis/consistencia | Problema-Objetivo-Hipotesis-Variable-Indicador-Metodo | 1500+1500+1526+1500+1500+1500 | 4+ |
| Resumen acciones | OE-RE-Accion-Recursos-Responsable-Plazo | 800+1000+2426+1800+1500+1500 | 12+ |
| Presupuesto | Rubro-Unidad-Cantidad-Costo unit.-Total-Financiador | 2500+1000+1026+1500+1500+1500 | 10+ |

---

## Tabla de riesgos (4 columnas)

Anchos: 2500 + 1263 + 1263 + 4000

| Riesgo | Probabilidad | Impacto | Medida de mitigacion |
|---|---|---|---|
| [descripcion] | Alta/Media/Baja | Alto/Medio/Bajo | [accion] |

Minimo 5 riesgos, maximo 10.

---

## Reglas de estilo para tablas

1. **Header**: fondo azul oscuro (#2E5090), texto blanco, bold
2. **Celdas**: bordes grises (#999999), padding interno (60+100 DXA)
3. **Ancho total**: SIEMPRE = 9026 DXA (A4 con margenes)
4. **columnWidths + cell width**: AMBOS deben coincidir (regla dual de docx-js)
5. **ShadingType**: SIEMPRE usar CLEAR, nunca SOLID
6. **Filas alternas**: opcional, usar fill="#F2F6FA" cada 2 filas
