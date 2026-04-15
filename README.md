# FORMULADOR CLAUDE AGENTES ONG

13 agentes independientes para formulacion de proyectos de desarrollo, cooperacion, investigacion aplicada e intervencion social.

Sistema modular basado en metodologia de marco logico y gestion por resultados, adaptable a distintos financiadores,
donde cada agente es un paquete Python autonomo que produce datos canonicos en formato JSON.

---

## Arquitectura del Sistema

```
                    +-----------------+     +--------------+
                    | A01 Datos Proy  |     | A02 Datos ONG|
                    |   (35 claves)   |     |  (31 claves) |
                    +--------+--------+     +------+-------+
                             |                     |
                             +----------+----------+
                                        |
                                        v
                              +---------+---------+
                              | A03 Delimitacion  |
                              |   (15 claves)     |
                              +---------+---------+
                                        |
                                        v
                              +---------+---------+
                              | A04 Arbol Problem.|
                              |   (22 claves)     |
                              +---------+---------+
                                        |
                                        v
                              +---------+---------+
                              | A05 Arbol Objetiv.|
                              |   (32 claves)     |
                              +---------+---------+
                                        |
                         +--------------+--------------+
                         |                             |
                         v                             v
               +---------+---------+     +-------------+-------+
               | A06 Matriz Consis.|     | A07 Operacional.    |
               |   (12 claves)     |     |   (11 claves)       |
               +---------+---------+     +-------------+-------+
                         |                             |
                         +----------+------------------+
                                    |
                                    v
                          +---------+---------+
                          | A08 Marco Teorico |
                          |   (8 claves)      |
                          +---------+---------+
                                    |
                         +----------+----------+
                         |                     |
                         v                     v
               +---------+---------+  +--------+--------+
               | A09 Marco Logico  |  | A10 Presupuesto |
               |   (8 claves)      |  |  (15 claves)    |
               +---------+---------+  |  DETERMINISTICO |
                         |            +--------+--------+
                         |                     |
                         +----------+----------+
                                    |
                         +----------+----------+
                         |                     |
                         v                     v
               +---------+---------+  +--------+---------+
               | A11 Justificac.   |  | A12 Matriz Actor.|
               |   (6 claves)      |  |   (2 claves)     |
               +---------+---------+  +--------+---------+
                         |                     |
                         +----------+----------+
                                    |
                                    v
                          +---------+---------+
                          | A13 Redactor      |
                          | (documento final) |
                          +-------------------+
```

---

## Tabla de Agentes

| ID  | Nombre               | LLM | User Input | Claves | Descripcion                                                  |
|-----|----------------------|-----|------------|--------|--------------------------------------------------------------|
| A01 | Datos del Proyecto   | Si  | Si         | 35     | Datos basicos del proyecto + parametros de convocatoria EU   |
| A02 | Datos de la ONG      | Si  | Si         | 31     | Datos institucionales de la ONG ejecutora                    |
| A03 | Delimitacion         | Si  | Si         | 15     | Alcance geografico, poblacion meta, problema central         |
| A04 | Arbol de Problemas   | Si  | No         | 22     | Causas directas/estructurales y consecuencias (5+5+5+5)     |
| A05 | Arbol de Objetivos   | Si  | No         | 32     | Inversion del arbol: medios, fines, OG y OEs                |
| A06 | Matriz Consistencia  | Si  | No         | 12     | Preguntas principales y vinculacion OE-problema-solucion    |
| A07 | Operacionalizacion   | Si  | Opcional   | 11     | Variables dependientes e independientes por OE               |
| A08 | Marco Teorico        | Si  | No         | 8      | Acciones y antecedentes por objetivo especifico              |
| A09 | Marco Logico         | Si  | No         | 8      | Logframe 4 niveles adaptable al financiador + resultados esperados         |
| A10 | Presupuesto          | No  | No         | 15     | Motor financiero deterministico (sin LLM)                    |
| A11 | Justificaciones      | Si  | No         | 6      | 6 justificaciones: tecnica, social, economica, ambiental...  |
| A12 | Matriz de Actores    | Si  | No         | 2      | Analisis de stakeholders con mapeo poder-interes             |
| A13 | Redactor             | Si  | No         | 0*     | Lee TODOS los datos canonicos y genera documento final       |

*A13 no produce claves canonicas; produce el documento de proyecto final.

---

## Flujo de Datos

Todos los agentes se comunican mediante **datos canonicos** almacenados en archivos JSON.

```
Agente A  --[export]--> canonical.json --[import]--> Agente B
```

Cada agente tiene:
- `canonical_keys.py` - Define las claves que produce (`ALL_KEYS`) y las que necesita (`REQUIRES`)
- `data_store.py` - Lee/escribe el archivo `canonical.json` del proyecto
- `agent.py` - Logica principal del agente
- `ai_service.py` - Comunicacion con el LLM (si aplica)
- `run.py` - Punto de entrada CLI

### Principios del flujo de datos

1. **Inmutabilidad**: Una clave canonica, una vez escrita, no se modifica
2. **Trazabilidad**: Cada agente declara que claves necesita (`REQUIRES`) y que produce (`ALL_KEYS`)
3. **Validacion**: Antes de ejecutar, el agente verifica que todos los `REQUIRES` esten presentes
4. **Independencia**: Cada agente es un paquete Python autonomo, sin dependencias de framework

---

## Quick Start

### Requisitos

- Python 3.10+
- Clave API de Anthropic (Claude) o OpenAI
- pip

### Instalacion

```bash
# Clonar o copiar el proyecto
cd FORMULADOR_CLAUDE_AGENTES_ONG

# Instalar dependencias de un agente especifico
cd A01_datos_proyecto
pip install -r requirements.txt

# Configurar API key
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
```

### Ejecucion de un agente individual

```bash
# Modo interactivo (para agentes con input de usuario)
python run.py --interactive --project-id mi_proyecto

# Modo batch (con datos pre-cargados)
python run.py --input-json inputs.json --project-id mi_proyecto

# Solo validar datos existentes
python run.py --validate-only --project-id mi_proyecto

# Exportar datos canonicos
python run.py --export --project-id mi_proyecto
```

---

## Encadenamiento de Agentes (Import/Export)

Para pasar datos de un agente al siguiente:

```bash
# 1. Exportar datos del agente anterior
cd A01_datos_proyecto
python run.py --export --project-id demo

# 2. Importar en el siguiente agente
cd ../A03_delimitacion
python run.py --import-from ../A01_datos_proyecto/data/demo/canonical.json --project-id demo

# 3. Ejecutar el agente
python run.py --interactive --project-id demo
```

---

## Ejemplo: Ejecucion Secuencial Completa

```bash
PROJECT="mi_proyecto_ong"

# === FASE 1: Datos de entrada ===
cd A01_datos_proyecto
python run.py --interactive --project-id $PROJECT
python run.py --export --project-id $PROJECT

cd ../A02_datos_ong
python run.py --interactive --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 2: Delimitacion ===
cd ../A03_delimitacion
python run.py --import-from ../A01_datos_proyecto/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --import-from ../A02_datos_ong/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --interactive --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 3: Arbol de problemas ===
cd ../A04_arbol_problemas
python run.py --import-from ../A03_delimitacion/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 4: Arbol de objetivos ===
cd ../A05_arbol_objetivos
python run.py --import-from ../A04_arbol_problemas/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 5: Consistencia + Operacionalizacion ===
cd ../A06_matriz_consistencia
python run.py --import-from ../A05_arbol_objetivos/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
python run.py --export --project-id $PROJECT

cd ../A07_operacionalizacion
python run.py --import-from ../A05_arbol_objetivos/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 6: Marco Teorico ===
cd ../A08_marco_teorico
python run.py --import-from ../A06_matriz_consistencia/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --import-from ../A07_operacionalizacion/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 7: Matriz de Actores ===
cd ../A09_matriz_actores
python run.py --import-from ../A08_objetivos_resultados_acciones/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
python run.py --export --project-id $PROJECT

# === FASE 9: Redaccion final ===
cd ../A13_redactor
python run.py --import-from ../A11_justificaciones/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --import-from ../A12_matriz_actores/data/$PROJECT/canonical.json --project-id $PROJECT
python run.py --project-id $PROJECT
```

---

## Estructura de Cada Agente

```
A0X_nombre/
  __init__.py            # Paquete Python
  agent.py               # Logica principal
  ai_service.py          # Comunicacion con LLM
  canonical_keys.py      # Claves canonicas (ALL_KEYS, REQUIRES)
  data_store.py          # Lectura/escritura JSON
  run.py                 # CLI entry point
  requirements.txt       # Dependencias Python
  CLAUDE.md              # Documentacion del agente
  skills/                # Skills operativos del agente (metodologia adaptable)
  data/                  # Datos por proyecto (generado en runtime)
    {project_id}/
      canonical.json     # Datos canonicos del proyecto
```

---

## Total de Claves Canonicas por Dominio

| Dominio          | Prefijo    | Cantidad | Agente |
|-----------------|------------|----------|--------|
| Proyecto        | PROY_      | 10       | A01    |
| Convocatoria    | CONV_      | 25       | A01    |
| ONG             | ONG_       | 31       | A02    |
| Delimitacion    | DEL_       | 15       | A03    |
| Problemas       | PROB_      | 22       | A04    |
| Objetivos       | OBJ_       | 32       | A05    |
| Consistencia    | MC_        | 12       | A06    |
| Variables       | VAR_       | 11       | A07    |
| Marco Teorico   | MT_        | 8        | A08    |
| Obj/Res/Acciones| ORA_       | 63       | A08    |
| Presupuesto     | PRES_      | 15       | A10    |
| Justificaciones | JUST_      | 6        | A11    |
| Actores         | ACT_       | 2        | A12    |
| **TOTAL**       |            | **197**  |        |

---

## Requisitos del Sistema

| Componente       | Version / Detalle                          |
|-----------------|--------------------------------------------|
| Python          | 3.10+                                      |
| API LLM         | Anthropic Claude o OpenAI GPT              |
| Dependencias    | requests, python-dotenv, jsonschema        |
| Framework       | Ninguno (Python puro)                      |
| Base de datos   | Ninguna (archivos JSON)                    |
| SO              | Windows, Linux, macOS                      |

---

## Licencia

Uso interno para formulacion de proyectos de cooperacion internacional.
