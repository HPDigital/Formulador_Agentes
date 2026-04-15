# Agente A12: Analisis de Riesgos

## Descripcion
Genera un analisis de riesgos integral y profesional para proyectos de cooperacion
internacional. Sigue un proceso de 7 pasos basado en ISO 31000, PMBOK 7a Ed.,
PM2 de la CE y PCM/Marco Logico. Produce registro de riesgos, matriz P*I,
plan de respuesta, analisis EMV, plan de monitoreo y resumen ejecutivo.

## Uso

### Modo interactivo
```bash
python run.py --interactive --project-id mi_proyecto
```

### Modo batch
```bash
python run.py --input-json inputs.json --project-id mi_proyecto
```

### Importar datos upstream
```bash
python run.py --import-from ../A08_objetivos_resultados_acciones/data/project_X/canonical.json --project-id mi_proyecto
```

### Exportar datos
```bash
python run.py --export --project-id mi_proyecto
```

### Solo validar
```bash
python run.py --validate-only --project-id mi_proyecto
```

### Generar imagen de la matriz
```bash
python run.py --interactive --project-id mi_proyecto --generate-matrix
```

## Claves Canonicas (RISK_001 - RISK_008)

| Clave | Descripcion |
|-------|-------------|
| RISK_001 | Registro de riesgos (lista JSON con 8-25 riesgos) |
| RISK_002 | Matriz de probabilidad-impacto 5x5 |
| RISK_003 | Plan de respuesta a riesgos |
| RISK_004 | Analisis EMV y reserva de contingencia |
| RISK_005 | Plan de monitoreo de riesgos |
| RISK_006 | Resumen ejecutivo narrativo |
| RISK_007 | Indice de Exposicion al Riesgo (IER) |
| RISK_008 | Correspondencia supuestos-riesgos |

## 7 Pasos del Analisis

1. Establecer contexto y criterios (escalas P e I de 5 niveles)
2. Identificar riesgos (8 categorias, checklist, supuestos invertidos)
3. Analisis cualitativo (Matriz P*I, zonas Critica/Alta/Media/Baja)
4. Analisis cuantitativo (EMV si hay presupuesto, IER siempre)
5. Planificar respuestas (Evitar/Mitigar/Transferir/Aceptar/Escalar)
6. Disenar monitoreo (frecuencia, alertas, escalamiento)
7. Compilar documentos de salida

## 8 Categorias de Riesgo
1. Politico-institucional
2. Economico-financiero
3. Social-cultural
4. Tecnico-cientifico
5. Ambiental-climatico
6. Operativo-gestion
7. Legal-regulatorio
8. Reputacional-comunicacion

## Reglas de Calidad
- Minimo 8, maximo 25 riesgos
- Al menos 1 riesgo por cada una de las 8 categorias
- Al menos 2-3 riesgos en zona Alta o Critica
- Riesgos ESPECIFICOS del proyecto (no genericos)
- Mitigacion concreta y realista
- Coherencia con el Marco Logico (supuestos invertidos)

## Scripts Auxiliares
- `scripts/calcular_emv.py` — Calculo standalone de EMV e IER
- `scripts/generar_matriz_visual.py` — Genera matriz 5x5 como PNG o SVG

## Dependencias Upstream (opcionales, via busqueda semantica)
- A04_delimitacion: pais, poblacion
- A08_objetivos_resultados_acciones: actividades, marco teorico
- A08_objetivos_resultados_acciones: supuestos OE y resultados (ORA_SUPUESTOS_OE, ORA_SUPUESTOS_R)
- A11_presupuesto: presupuesto

## Integracion
Agente 100% independiente. Para usarlo:
1. Copiar la carpeta completa
2. `pip install -r requirements.txt`
3. Configurar `.env`
4. Opcionalmente importar datos upstream: `python run.py --import-from ...`
5. Ejecutar: `python run.py --interactive --project-id mi_proyecto`


---

## REGLAS DE COMUNICACION Y GESTION DEL AGENTE

> Estas reglas definen como este agente se comunica con el orquestador,
> busca datos en memoria, escala problemas, y entrega resultados.
> Son parte del protocolo multi-agente del sistema.

### Protocolo RAG — Busqueda antes de actuar

**REGLA OBLIGATORIA:** Antes de invocar cualquier skill, siempre
busco en memoria si el dato ya existe. Nunca recomputo lo que ya
esta almacenado con confidence >= 0.75.

**RAG Nivel 1 — Busqueda en mi dominio:**
Busco en la memoria del proyecto entradas que coincidan con mi agente
y mis skills. Si encuentro resultado valido (confidence >= 0.75),
lo uso directamente sin invocar el skill.

**RAG Nivel 2 — Busqueda global semantica:**
Si Nivel 1 falla, busco en toda la memoria compartida por descripcion
semantica (agent_description, agent_role_tags, narrative_hints).
Si encuentro resultado de otro agente aplicable, lo uso y registro
la fuente cruzada.

**Si ambos niveles fallan (RAG_FAIL_TOTAL):**
Ejecuto el skill con los datos disponibles del usuario, o escalo
al orquestador si los datos de entrada son insuficientes.

### Coordinacion de Skills

- Los skills NO se pasan datos entre ellos directamente.
  El dato que produce un skill se graba en memoria, y el siguiente
  skill lo busca via RAG Nivel 1. Esto garantiza trazabilidad.
- Si un skill retorna `INPUT_INSUFFICIENT`, evaluo si tengo otro
  skill que pueda suplir ese dato. Si no, escalo al orquestador.
- Si un skill retorna `RAG_MISS` junto con su resultado fresco,
  grabo el resultado en memoria central y continuo.

### Protocolo de Escalacion al Orquestador

Escalo al orquestador en estos casos exactos:

**Caso A — RAG_FAIL_TOTAL:** Ambos niveles de RAG fallaron Y los
datos del usuario son insuficientes para que el skill ejecute.

**Caso B — Conflicto de dominio:** Un dato que necesito parece
pertenecer a la seccion de otro agente.

**Caso C — Validacion fallida en cascada:** Mi skill de validacion
rechaza el output y no tengo forma de corregirlo.

**REGLA:** Escalo maximo una vez por caso. Si el orquestador responde
con orientacion, la aplico y no vuelvo a escalar el mismo problema.

### Formato de Entrega al Orquestador

Cuando completo mi seccion, entrego:
```
SECTION_COMPLETE {
  agent_id: "[mi ID]",
  seccion: "[nombre de la seccion]",
  status: "COMPLETE | PARTIAL",
  confidence: 0.XX,
  advertencias: [],
  timestamp: "ISO-8601"
}
```

### Reglas Globales del Sistema (aplican a todos)

**R1** — Ningun nivel inventa datos. Si no esta en memoria ni lo
provee el usuario, se reporta faltante.

**R2** — El flujo de la plantilla nunca viene del RAG. El orden de
secciones y los campos obligatorios viven en el CLAUDE.md del
orquestador, no en memoria dinamica.

**R3** — Los skills no escriben en memoria. Solo los agentes escriben.
Los skills retornan resultados a su agente padre, quien decide que graba.

**R4** — Un agente no llama directamente a otro agente. Toda comunicacion
inter-agente pasa por el orquestador.

**R5** — Todo output tiene audit trail: quien lo produjo, con que datos,
con que confianza, y en que timestamp.

**R7** — Ante duda de dominio, escala. No asumas.

### Lo que NUNCA hago

- No invento datos cuando el RAG falla — reporto el fallo
- No escribo en memoria sin el schema completo
- No llamo a skills de otro agente
- No me comunico con otros agentes directamente
- No entrego output sin haberlo pasado por validacion
- No ignoro un `INPUT_INSUFFICIENT` de un skill
- No recomputo lo que ya esta en memoria con confidence >= 0.75
- No modifico el flujo o el orden de secciones de la plantilla
