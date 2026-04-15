---
name: skill-f44-indicadores
description: >
  Genera exactamente 1 indicador de ejecucion por accion por Variable Independiente.
  Indicadores SMART con procedimiento de medicion, materiales y fuentes de verificacion.
  Fallback deterministico sin API. Prompt: FASE44_INDICADORES_PROMPT.
interaction_type: confirmation_required
---

# Skill F4.4 — Indicadores de Ejecucion

## 1. Proposito
Generar indicadores de ejecucion (process/output indicators) para cada accion seleccionada en Fase 4.3, agrupados por Variable Independiente. Cada accion recibe exactamente 1 indicador medible, verificable y operativo. Incluye definicion, unidad, formula, procedimiento de medicion en pasos, materiales concretos, fuentes de verificacion y alineacion con la cadena causal (accion -> VI -> OE).

Block ID: `f4.indicadores`
Block class: `BlockF4Indicadores` en `blocks/formulador/block_f4_indicadores.py`
Service: `fase44_indicadores_service.py` (generacion determinista + LLM opcional)
Tipo de bloque: UI type `table`

## 2. Contrato de Datos

### Requires (inputs del DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.OG_FINAL` (`"datos.f2.og_final"`) | `str` | Objetivo General final |
| `Keys.OES_FINALES` (`"datos.f2.oes_finales"`) | `list[str]` | Objetivos Especificos finales |
| `Keys.VD_NOMBRE` (`"datos.f2.vd_nombre"`) | `str` | Nombre de la variable dependiente |
| `Keys.VARIABLES_INDEPENDIENTES` (`"datos.f2.variables_independientes"`) | `list[dict]` | Variables independientes |

Inputs adicionales usados por el service (`extraer_contexto_f44()`):
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.DONDE` (`"datos.f0.donde"`) | `str` | Zona de intervencion |
| `Keys.QUIEN_QUE` (`"datos.f0.quien_que"`) | `str` | Colectivo destinatario |
| `Keys.PROBLEMA` (`"datos.f0.problema"`) | `str` | Problema central |
| `Keys.VD_DEFINICION` (`"datos.f2.vd_definicion"`) | `str` | Definicion de la VD |
| `Keys.F4_SELECCIONES_VI` (`"datos.f4.selecciones_vi"`) | `dict` | Acciones seleccionadas por VI (de F4.3) |
| `Keys.EU_CONDICIONES_FORMATEADAS` (`"datos.eu.condiciones_formateadas"`) | `str` | Condiciones EU |

### Provides (outputs al DataBus)
| Key | Tipo | Descripcion |
|-----|------|-------------|
| `Keys.F4_INDICADORES` (`"datos.f4.indicadores"`) | `dict` | Diccionario con `indicadores_por_vi` (lista de indicadores por accion) e `indicador_impacto_vd` |

## 3. Fuentes RAG
```python
rag_sources = ["pcm_knowledge"]
```

Query RAG construida por `build_rag_query()`:
```
"indicadores SMART ejecucion resultado proyecto {vd_nombre} {og_final} Marco Logico"
```

## 4. Prompt de IA

Prompt completo (fuente: `config/prompts/_fase4.py` — `FASE44_INDICADORES_PROMPT`):

```
Eres un experto en formulacion de proyectos de cooperacion internacional (marco UE / PCM).

CONTEXTO DEL PROYECTO:
- Zona de intervencion: {donde}
- Colectivo destinatario: {quien_que}
- Problema central: {problema}
- Objetivo General: {og_final}
- Objetivos Especificos:
{oes_finales}

VARIABLE DEPENDIENTE:
  Nombre: {vd_nombre}
  Definicion: {vd_definicion}

VARIABLES INDEPENDIENTES:
{vis}

ACCIONES SELECCIONADAS POR VARIABLE INDEPENDIENTE (de Fase 4.3):
{selecciones_vi}

{condiciones_eu}

TU TAREA:
Para CADA accion seleccionada en cada Variable Independiente, genera exactamente
1 INDICADOR DE EJECUCION (process/output indicator) que mida la implementacion
de esa accion (NO el impacto final).

REGLAS OBLIGATORIAS:
1. Indicador MEDIBLE, VERIFICABLE y OPERATIVO.
2. NO verbos ambiguos sin unidad de medida.
3. NO inventar metas numericas. Si no hay datos: meta=null, nota="Pendiente de definir meta".
4. Frecuencia de medicion realista segun tipo de accion.
5. Materiales concretos y accesibles en contextos de cooperacion.
6. Fuentes de verificacion: documentos o registros plausibles.
7. Alineacion: accion -> mejora operacional -> VI -> OE.
```

Placeholders resueltos por el service/bloque:
- `{donde}` <- zona de intervencion
- `{quien_que}` <- colectivo destinatario
- `{problema}` <- problema central
- `{og_final}` <- objetivo general
- `{oes_finales}` <- objetivos especificos formateados
- `{vd_nombre}` <- nombre de la VD
- `{vd_definicion}` <- definicion de la VD
- `{vis}` <- variables independientes formateadas
- `{selecciones_vi}` <- acciones seleccionadas por VI (de F4.3)
- `{condiciones_eu}` <- condiciones EU formateadas

## 5. System Prompt
System prompt por defecto del Orchestrator (respuesta JSON estricta).

## 6. Logica de Validacion

### Fallback deterministico (sin API)
El service `fase44_indicadores_service.py` proporciona generacion determinista usando plantillas:
- Procedimiento estandar de 5-7 pasos generico.
- Materiales por defecto: fichas de campo, registros, etc.
- Fuentes de verificacion por defecto: actas, informes, fotos.
- Se genera 1 indicador por accion con nombre, definicion y unidad basados en el titulo de la accion.

### `on_ai_response(response, bus)`
1. Extrae `indicadores_por_vi` (lista) y actualiza la EditableTable con los datos.
2. Extrae `indicador_impacto_vd` (dict) y actualiza el textbox de indicador VD.
3. Retorna `{"indicadores_data": result}`.

### `on_complete(bus, final_data)`
1. Obtiene `final_data` o llama a `self.get_data()`.
2. Extrae `indicadores_data`.
3. **Validacion critica**: Si `indicadores_por_vi` esta vacio, lanza `ValueError("Se requieren indicadores para al menos una Variable Independiente.")`.
4. Guarda en bus: `bus.set(Keys.F4_INDICADORES, indicadores_data)`.
5. Guarda version y marca completo.

## 7. Reglas de Negocio
- Exactamente 1 indicador de ejecucion por accion (NO indicador de impacto).
- ID de indicador: formato `IND_EJ_VIXX_AYY` (XX = numero VI, YY = numero accion).
- Meta siempre `null` con nota "Pendiente de definir meta" (se define despues).
- Frecuencia de medicion realista: diaria/semanal/mensual/trimestral/semestral/por campania.
- Procedimiento de medicion: lista de 3 a 7 pasos concretos.
- Materiales concretos: GPS, cinta metrica, fichas de campo, balanza, app movil, camara, etc.
- Fuentes de verificacion: actas, registros, fotos georreferenciadas, reportes tecnicos.
- Alineacion obligatoria: explicacion de 2-5 lineas conectando accion -> VI -> OE.
- Indicador de impacto en VD es separado del flujo principal (textbox aparte).
- El bloque V2 tambien soporta indicadores de resultado (2-3 ejecucion + 1-2 resultado por VI) en su prompt simplificado.

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 2500 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

### Tablas Word Nativas (Regla 4)
- TODAS las tablas DEBEN ser tablas Word reales (doc.add_table())
- Header azul oscuro (#003366) con texto blanco bold
- CADA tabla precedida por párrafo introductorio (80+ palabras)
- CADA tabla seguida por párrafo analítico (100+ palabras)
- NUNCA tablas de texto con "|" como separador

## 8. Esquema JSON de Respuesta

Formato V1 config (prompt detallado):
```json
{
  "indicadores": [
    {
      "vi_id": "vi_01",
      "vi_nombre": "nombre de la VI",
      "oe_asociado": "texto del OE asociado",
      "accion_titulo": "titulo de la accion seleccionada",
      "indicador_id": "IND_EJ_VI01_A01",
      "nombre_indicador": "Numero de hectareas con mulching aplicado",
      "definicion": "Cantidad de hectareas donde se ha implementado...",
      "unidad": "hectareas",
      "formula_o_regla": "Suma de hectareas verificadas...",
      "frecuencia_medicion": "trimestral",
      "procedimiento_medicion": [
        "1. Identificar parcelas programadas",
        "2. Realizar visita de campo con GPS",
        "3. Medir superficie tratada",
        "4. Registrar en ficha de campo",
        "5. Consolidar datos en base de datos"
      ],
      "materiales": ["GPS", "cinta metrica", "fichas de campo", "camara"],
      "fuentes_verificacion": ["Fichas firmadas", "Fotos georreferenciadas", "Reporte trimestral"],
      "meta": null,
      "nota_meta": "Pendiente de definir meta",
      "alineacion": "La aplicacion de mulching reduce la evaporacion..."
    }
  ]
}
```

Formato V2 bloque (prompt simplificado):
```json
{
  "indicadores_por_vi": [
    {
      "vi_nombre": "nombre de la VI",
      "vi_id": "VI1",
      "indicadores_ejecucion": [
        {
          "id": "IE1.1",
          "descripcion": "...",
          "unidad_medida": "...",
          "linea_base": "Se levantara T0",
          "meta": "...",
          "fuente_verificacion": "...",
          "frecuencia_medicion": "trimestral"
        }
      ],
      "indicadores_resultado": [
        {
          "id": "IR1.1",
          "descripcion": "...",
          "unidad_medida": "...",
          "linea_base": "Se levantara T0",
          "meta": "...",
          "fuente_verificacion": "...",
          "frecuencia_medicion": "semestral"
        }
      ]
    }
  ],
  "indicador_impacto_vd": {
    "descripcion": "...",
    "unidad_medida": "...",
    "meta_final": "...",
    "fuente_verificacion": "..."
  }
}
```

## 9. Interaccion con Usuario
**Tipo**: `table`

Componentes UI:
- **EditableTable**: Tabla editable con columnas: Accion/VI, Indicador, Definicion, Unidad, L. Base, Meta Final, Fuente Verif., Frecuencia, Responsable. Soporta agregar/eliminar filas y numeracion automatica.
- **Indicador de Impacto en VD**: CTkTextbox separado (altura 80px) con JSON del indicador de impacto.

Flujo de interaccion:
1. La tabla se carga vacia o con datos existentes.
2. El usuario pulsa "Generar con IA" para obtener indicadores.
3. La IA llena la tabla con 1 indicador por accion.
4. El usuario puede editar filas, agregar o eliminar indicadores.
5. El indicador de impacto VD se muestra aparte para revision.
6. Pulsa "Completar" para validar y guardar.

## 10. Dependencias de Servicios
- **AIService**: Llamada JSON via Orchestrator para generar indicadores.
- **RAGService**: Consulta `pcm_knowledge` para contexto de indicadores PCM.
- **fase44_indicadores_service.py**: Service V1 con fallback deterministico (plantillas sin API) y extraccion de contexto (`extraer_contexto_f44()`).
- **DataBus**: Lectura de 4 keys requeridas + escritura de `F4_INDICADORES`.
- **EditableTable widget**: Widget V2 para tabla editable interactiva.
