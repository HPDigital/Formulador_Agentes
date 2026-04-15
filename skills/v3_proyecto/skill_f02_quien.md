---
name: skill-f02-quien
description: >
  Subfase F0.2 - Poblacion Objetivo (Con Quien / Que). Textarea unica para describir
  la poblacion beneficiaria del proyecto, incluyendo cuantificacion de beneficiarios
  directos e indirectos. Sin IA.
interaction_type: input_required
---

# Skill F0.2 — Con Quien / Que

## 1. Proposito

Definir la poblacion objetivo del proyecto y su cuantificacion. El usuario describe
quienes son los beneficiarios directos e indirectos, incluyendo datos numericos.
Es el segundo paso obligatorio de la Fase 0 y no utiliza inteligencia artificial.

## 2. Contrato de Datos

### Requires (inputs del DataBus)

Ninguno. `requires = []`. Sin embargo, logicamente depende de que F0.1 este completo
para un flujo coherente (el pipeline puede ejecutarlo independientemente).

### Provides (outputs al DataBus)

| Clave DataBus | Tipo | Descripcion |
|---|---|---|
| `Keys.QUIEN_QUE` (`datos.f0.quien_que`) | `str` | Texto descriptivo de la poblacion objetivo con cuantificacion |

## 3. Fuentes RAG

Ninguna. `rag_sources = []` y `build_rag_query()` retorna cadena vacia.

## 4. Prompt de IA

No aplica. `build_ai_prompt()` retorna cadena vacia. Este bloque es puramente formulario.

## 5. System Prompt

No aplica. No hay interaccion con IA en este bloque.

## 6. Logica de Validacion

En `on_complete()`:

1. **Longitud minima**: El texto debe tener al menos **10 caracteres** (`_MIN_CHARS = 10`). Si no cumple, lanza `ValueError`:
   `"La descripcion de poblacion debe tener al menos 10 caracteres."`
2. **Guardado al bus**: El texto limpio (`.strip()`) se guarda en `Keys.QUIEN_QUE`.
3. **Versionado**: Se ejecuta `bus.save_version(self.block_id, data)` y `self.mark_complete(bus)`.

No hay validacion anti-soluciones ni validacion de estructura.

## 7. Reglas de Negocio

- El bloque es **no opcional** (`optional = False`).
- El texto debe tener minimo 10 caracteres.
- Se espera que el usuario incluya **cuantificacion** (numeros de beneficiarios directos/indirectos), aunque esto no se valida programaticamente.
- El dato se almacena como texto libre (sin estructura JSON).

### Estándar de Calidad Ultra-Premium
- Extensión mínima: 800 palabras para el contenido narrativo de este skill
- Párrafos mínimo 150 palabras con estructura: afirmación → evidencia → análisis → conexión
- Datos cuantitativos concretos en cada párrafo
- Tono: consultor senior EuropeAid, nivel doctoral
- PROHIBIDO: frases genéricas, texto sin datos, párrafos <3 oraciones
- Referencias APA 7 cuando se citen estudios

## 8. Esquema JSON de Respuesta

No aplica (sin IA). Los datos provienen del textbox como diccionario simple:

```json
{
  "quien_que": "string (minimo 10 caracteres)"
}
```

## 9. Interaccion con Usuario

- **Tipo de UI**: `form` (formulario con un solo textbox)
- **Titulo mostrado**: "Paso 2 de 4 -- Poblacion Objetivo"
- **Instruccion al usuario**: "Describa la poblacion objetivo del proyecto, incluyendo cuantificacion (numero de beneficiarios directos/indirectos)."
- **Widget**: `CTkTextbox` con altura 150px, wrap word.
- **Pre-llenado**: Se carga desde `Keys.QUIEN_QUE` en el bus o desde draft guardado.
- **Sin boton de IA**: El usuario completa todo manualmente.

## 10. Dependencias de Servicios

Ninguna. No usa `AIService`, `RAGService`, ni `LLMService`.

Dependencias internas:
- `formulador.core.block_base.BlockBase` (clase padre)
- `formulador.core.schema.Keys` (constantes de clave)
