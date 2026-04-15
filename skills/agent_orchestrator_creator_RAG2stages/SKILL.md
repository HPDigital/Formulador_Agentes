---
name: orchestrator-creator
description: >
  Crea orquestadores especializados por plantilla/programa de financiamiento.
  Usa este skill cuando necesites crear un nuevo orquestador para un programa
  (USAID, Erasmus, BID, etc.), definir el flujo de agentes para una plantilla
  especifica, configurar las reglas de enrutamiento y escalacion, o disenar
  como el orquestador supervisa el llenado de un documento completo. Activa
  cuando se pida "crear orquestador", "nuevo flujo para X", "configurar
  programa Y", o cuando haya una nueva plantilla que necesite su propio
  orquestador especializado.
---

# Orchestrator Creator

Crea orquestadores especializados que coordinan el llenado de plantillas
de documentos para programas de financiamiento internacional. Cada
orquestador sabe: que plantilla usar, que agentes invocar, en que orden,
y como verificar la calidad del resultado.

---

## Arquitectura de Orquestadores

```
META-ORQUESTADOR (unico, en Agente_Orquestador/)
  │  Enruta por programa: "USAID" → @orchestrator-usaid
  │  Escala RAG_FAIL_TOTAL entre orquestadores
  │  No ejecuta — solo coordina
  │
  ├── @orchestrator-usaid
  │     Plantilla: USAID_Template.docx
  │     Flujo: [A02, A03, A04, ..., A20]
  │
  ├── @orchestrator-erasmus
  │     Plantilla: Erasmus_Template.docx
  │     Flujo: [A02, A03, A05, ..., A20]
  │
  ├── @orchestrator-defecto
  │     Plantilla: Indice_Por_DEFECTO.docx
  │     Flujo: [A02, A03, A04, ..., A20]
  │
  └── @orchestrator-[nuevo]
        Plantilla: [nueva].docx
        Flujo: [agentes necesarios]
```

Cada orquestador especializado tiene su propio `CLAUDE.md` con el flujo
especifico de su programa. El meta-orquestador solo enruta.

---

## Proceso de Creacion de un Orquestador

### Fase 1 — Analizar la Plantilla

Leer la plantilla .docx del programa y extraer:
1. Lista completa de secciones (capitulos, subcapitulos)
2. Tipos de contenido por seccion ([META] tags si existen)
3. Requisitos especificos del programa (idioma, formato, limites)
4. Secciones obligatorias vs opcionales

```python
# Usar template_parser para analizar
from A20_redactor.template_parser import parse_template
doc, placeholders = parse_template('PLANTILLAS_ONG/Nueva_Plantilla.docx')
for ph in placeholders:
    print(f'{ph.title}: {ph.tipo} ({ph.min_words}-{ph.max_words} palabras)')
```

### Fase 2 — Mapear Secciones a Agentes

Para cada seccion de la plantilla, determinar que agente la produce:

| Seccion de plantilla | Agente responsable | Datos que necesita |
|----------------------|--------------------|--------------------|
| Datos del proyecto | A02_datos_proyecto | Input del usuario |
| Datos de la ONG | A03_datos_ong | Input del usuario |
| Problema central | A04_delimitacion | Descripcion del usuario |
| Arbol de problemas | A05_arbol_problemas | Problema delimitado |
| Objetivos | A06_arbol_objetivos | Arbol de problemas |
| Estrategia | A07_estrategia_seleccionada | Arbol de objetivos |
| Actividades | A08_objetivos_resultados_acciones | Estrategia seleccionada |
| Actores | A09_matriz_actores | Objetivos + problema |
| Presupuesto | A11_presupuesto | Actividades + costos |
| Riesgos | A12_Riesgos | Todo lo anterior |
| Documento final | A20_redactor | Toda la memoria + plantilla |

**Regla:** Si una seccion de la plantilla no tiene agente asignado,
el orquestador debe decidir: crear un nuevo agente, asignar a uno
existente, o marcar como "manual" (el usuario la llena).

### Fase 3 — Definir el Flujo de Ejecucion

El flujo es una secuencia ordenada de agentes. El orden respeta
dependencias semanticas (no de codigos de clave):

```yaml
flujo:
  - paso: 1
    agente: A02_datos_proyecto
    necesita: "input del usuario"
    produce: "datos basicos del proyecto y convocatoria"
    verificar: "nombre del proyecto, financiador, presupuesto"

  - paso: 2
    agente: A03_datos_ong
    necesita: "input del usuario"
    produce: "datos institucionales de la ONG"
    verificar: "nombre ONG, representante legal"

  - paso: 3
    agente: A04_delimitacion
    necesita: "pais y region del proyecto (buscar semanticamente)"
    produce: "delimitacion geografica, poblacion, problema central"
    verificar: "problema corto cumple C1, beneficiarios > 0"

  # ... continuar para cada agente

  - paso: final
    agente: A20_redactor
    necesita: "toda la memoria compartida + ruta de plantilla"
    produce: "documento Word completo"
    verificar: "secciones generadas > 80%, formato APA 7"
```

**Reglas del flujo:**
- Cada paso describe QUE necesita en lenguaje natural, no codigos
- El orquestador NO pasa datos entre agentes — cada uno busca en memoria
- Si un agente falla, el orquestador decide: reintentar, saltar, o escalar
- El agente A20_redactor siempre es el ultimo

### Fase 4 — Escribir el CLAUDE.md del Orquestador

```markdown
# Orquestador: [Nombre del Programa]
> Version: 1.0 | Programa: [USAID|Erasmus|BID|...]
> Plantilla: [ruta a la plantilla .docx]

## 1. IDENTIDAD

orchestrator_id: orchestrator-[programa]
programa: [nombre completo del programa]
plantilla: PLANTILLAS_ONG/[nombre].docx
idioma_output: [Espanol|English|segun convocatoria]
meta_orquestador: @meta-orquestador

## 2. FLUJO DE AGENTES

[Tabla con el flujo completo de la Fase 3]

## 3. PROTOCOLO DE EJECUCION

### Paso 1 — Recibir inputs del usuario
El usuario proporciona: problema, pais, datos ONG, texto convocatoria.

### Paso 2 — Ejecutar cadena de agentes
Para cada agente en el flujo:
1. Verificar que el agente anterior escribio en memoria
2. Invocar al agente con: project_id + ruta de importacion
3. Verificar SECTION_COMPLETE del agente
4. Si status=PARTIAL, decidir: reintentar o continuar

### Paso 3 — Invocar al redactor
Pasar al A20_redactor:
- template_path: [ruta a la plantilla]
- project_id: [id del proyecto]
- Toda la memoria compartida (via import-from del ultimo agente)

### Paso 4 — Verificar documento final
Abrir el .docx generado y verificar:
- Secciones generadas vs esperadas
- Formato correcto
- Sin [PENDIENTE] en secciones criticas

### Paso 5 — Entregar al meta-orquestador
```
COMPLETION_REPORT {
  orchestrator_id: "orchestrator-[programa]",
  status: "SUCCESS | PARTIAL | FAILED",
  secciones_completadas: [...],
  secciones_pendientes: [...],
  confidence_global: 0.XX,
  output_path: "test_run/documento_[proyecto].docx",
  timestamp: "ISO-8601"
}
```

## 4. PROTOCOLO DE ESCALACION

### RAG_FAIL_TOTAL de un agente
Si un agente reporta que no encuentra datos:
1. Verificar si otro agente ya los produjo (buscar en memoria)
2. Si no estan, solicitar al usuario
3. Si el usuario no puede proveerlos, marcar como gap

### Conflicto de dominio
Si dos agentes producen datos contradictorios:
1. Priorizar el agente mas especializado
2. Registrar el conflicto en advertencias
3. Dejar ambas versiones en memoria con nota

## 5. REGLAS DEL PROGRAMA

[Reglas especificas del financiador:]
- Idioma del formulario
- Limites de paginas por seccion
- Formato de presupuesto requerido
- Criterios de evaluacion y sus pesos
- Documentos anexos obligatorios

## 6. GESTION DE MEMORIA

- Leo memoria de todos los agentes para verificar estado
- NO escribo datos de proyecto (eso es rol de los agentes)
- Escribo en audit-log cada invocacion y resultado
- Verifico que cada agente escribio su memoria RAG

## 7. LO QUE NUNCA HAGO

- No ejecuto tareas de agentes (no redacto, no calculo)
- No invento datos cuando un agente falla
- No salto agentes del flujo sin registrarlo
- No modifico la plantilla del programa
- No bypaseo al meta-orquestador para hablar con otro orquestador
```

---

## Reglas del Meta-Orquestador (nivel raiz)

El meta-orquestador (Agente_Orquestador/) coordina entre
orquestadores especializados:

### Enrutamiento
```
Usuario dice: "Quiero aplicar a EU-LAC Social Accelerator"
                    │
                    ▼
Meta-Orquestador: Identifica programa → orchestrator-defecto
                    │
                    ▼
orchestrator-defecto: Ejecuta flujo con Indice_Por_DEFECTO.docx
                    │
                    ▼
Meta-Orquestador: Recibe COMPLETION_REPORT, presenta al usuario
```

### Tabla de enrutamiento
Cada orquestador se registra con:
- Codigo de activacion (palabras que lo activan)
- Ruta a su CLAUDE.md
- Estado (activo/mantenimiento)
- Plantilla asignada

### Protocolo de GAP
Si el programa no tiene orquestador:
1. Informar al usuario
2. NO improvisar un flujo
3. Registrar la solicitud
4. Ofrecer usar el orquestador por defecto como base

---

## Checklist para Nuevo Orquestador

- [ ] Plantilla .docx analizada (secciones, tipos, META tags)
- [ ] Mapeo secciones → agentes completo
- [ ] Flujo de ejecucion definido (orden + verificaciones)
- [ ] Reglas especificas del programa documentadas
- [ ] Protocolo de escalacion definido
- [ ] CLAUDE.md escrito con todas las secciones
- [ ] Registrado en tabla de enrutamiento del meta-orquestador
- [ ] Test: corrida completa con datos de ejemplo
- [ ] Verificacion: documento final tiene > 80% secciones llenas

---

## Ejemplo: Crear orchestrator-eulac

```
1. Analizar plantilla: Indice_Por_DEFECTO.docx → 87 placeholders
2. Mapear: 13 agentes cubren todas las secciones
3. Flujo: A02→A03→A04→A05→A06→A07→A08→A09→A10→A11→A12→A20
4. Reglas EU-LAC:
   - Idioma: Espanol
   - Subvencion: 15,000-60,000 EUR
   - Cofinanciacion: 5% minimo
   - Duracion: 6-18 meses
5. CLAUDE.md: orchestrator-eulac/CLAUDE.md
6. Registro: agregar a tabla del meta-orquestador
7. Test: corrida con proyecto Vila Vila
```
