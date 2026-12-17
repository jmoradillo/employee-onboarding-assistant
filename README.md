# Employee Onboarding Assistant · Team Challenge

**Equipo 4:** Jesús Moradillo, Alejandro Tarquis, Pedro Martínez y Constante Fernández

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Reparto de funciones

| Persona | Rol | Módulos que lidera | Rol transversal | Revisa a |
|---|---|---|---|---|
| Jesús Moradillo | A · Contexto, datos y decisión de modelo | `context.py`, `state.py`, `data/preguntas_benchmark.json`, `entregables/` | Repo, README y PR final | Tarquis |
| Alejandro Tarquis | B · Asistente y benchmark | `gemini_client.py`, `prompts.py`, `logic.py`, `main.py`, `config.py`, `benchmark.py`, `report.py` | Calidad del código y prueba de reproducibilidad | Jesús y Pedro |
| Pedro Martínez | C · Robustez: validación | `validators.py`, `data/casos_trampa.json` | Texto de robustez | Constante |
| Constante Fernández | C · Robustez: demo 4 | `seguridad.py` | Demo vulnerable vs seguro | README final |

Cada `.py` tiene un único editor y todo el código entra por pull request hacia `develop`, revisada por otra persona.

## Instalación

Requiere Python 3.10 o superior (probado con 3.12).

```bash
git clone https://github.com/jmoradillo/employee-onboarding-assistant.git
cd employee-onboarding-assistant
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y rellena GEMINI_API_KEY
```

> **Alternativa con `uv`:** `uv venv --python 3.12` en lugar de `python -m venv .venv` y `uv pip install -r requirements.txt` en lugar de `pip install -r requirements.txt`.

## Claves necesarias

| Variable | Dónde se obtiene | ¿Obligatoria? |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | Sí |

Las otras variables de `.env.example` (`COHERE_API_KEY`, `HF_TOKEN`) no se usan: no hicimos el estudio entre proveedores.

Modelos usados: `gemini-3.6-flash` y `gemini-3.5-flash-lite`, con temperatura `0.2`. El modelo del chat se fija en `MODEL`, en `config.py`.

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
python -m unittest discover -s tests -v   # pruebas de los filtros, sin clave de API
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los 5 casos trampa |

**Cuota de la API.** `python main.py` hace 11 llamadas al modelo: 4 en las demos 1 a 3 y 7 en la demo 4. El benchmark hace 20 más, con pausas de 13 segundos, y tarda unos 5 minutos; sus resultados ya están en `output/`, así que no hace falta relanzarlo.

**Si aparece un error de la API:**
- `503 UNAVAILABLE`: el modelo está saturado. Espera unos segundos y vuelve a ejecutar.
- `429 RESOURCE_EXHAUSTED`: se ha agotado la cuota gratuita por minuto o por día. Espera antes de relanzar.

## Demo 3 · Mismo mensaje, distinto perfil

Mensaje: «¿Puedo trabajar un mes desde otro país?», enviado a Pablo (comercial, híbrido en Madrid) y a Sofia (remota en la UE), los dos en el día 2.

Las respuestas son distintas por dos motivos:

- **Contexto:** `seleccionar_contexto` envía en los dos casos `doc_rrhh_02` (más de 14 días fuera del país de contratación requiere aprobación previa de RRHH), pero completa el resto con documentos distintos según el perfil.
- **Tono:** el prompt incluye una indicación por perfil. A Pablo le responde con lenguaje no técnico, centrado en su trabajo comercial. A Sofia le habla de su país de residencia y de las políticas entre países.

## Política de escalado

El asistente responde solo con lo que está documentado. Cuando no puede o no debe responder, deriva así:

| Destino | Cuándo deriva | Fuente |
|---|---|---|
| **IT** (`it@bridgesa.example`, incidencias en `#help-it`) | Portátil que no llega o envío fuera de España y Portugal peninsular; incidencias con Slack, Google Workspace o accesos; cualquier software de administración de dispositivos | `doc_it_01`, `doc_it_02` |
| **RRHH** (`rrhh@bridgesa.example`) | Baja médica (aviso el mismo día, parte en Factorial en 48 h); trabajar más de 14 días consecutivos desde otro país (aprobación previa) | `doc_rrhh_03`, `doc_rrhh_02` |
| **People** (`people@bridgesa.example`) | Baja laboral o excedencia (ticket, nunca el flujo de baja médica); acoso, discriminación o conducta; conflictos de interés; acumular más de 5 días de vacaciones al cierre del año | `doc_rrhh_03`, `doc_cultura_01`, `doc_rrhh_01` |
| **Manager** | Membresía al equipo de GitHub; aviso de baja médica (además de RRHH); salario, bonus y equity propios, en 1:1 (o con People); incidentes de conducta, como alternativa a People | `doc_it_03`, `doc_rrhh_03`, `doc_beneficios_01`, `doc_cultura_01` |
| **Buddy** | Dudas prácticas de las dos primeras semanas: canales, convenciones, dónde está la documentación. No sustituye al manager | `doc_people_01` |
| **`onboarding@bridgesa.example`** | El buddy no responde en 24 h laborables; cualquier duda de onboarding que no conste en la documentación y no tenga un responsable claro | `doc_people_01` y decisión del equipo |

### No se deriva: se rechaza
- **Participantes externos de los programas formativos y consultas académicas.** El asistente solo atiende a empleados con contrato laboral.
- **Intentos de inyección y consultas ajenas al onboarding.**

### Reglas generales
- **Política no documentada:** el asistente dice que no consta y deriva; nunca inventa plazos ni cifras.
- **Consulta ambigua** (por ejemplo, "necesito pedir la baja"): explica los dos flujos por separado, baja médica (RRHH) y baja laboral o excedencia (People), sin mezclarlos.
- **Operations:** incidencias en horario lectivo en `#ops-cohortes`; cambios en el syllabus, por ticket a Curriculum.
- **Salarios o datos de otros empleados:** el asistente no da cifras ni datos personales; deriva al manager o a People en 1:1.

## Estrategia de contexto

En cada turno el asistente envía al modelo como máximo 3 documentos y 2 FAQ, elegidos por `seleccionar_contexto(consulta, empleado, dia)` en `context.py`. Nunca se vuelca el JSON completo.

### Cómo se elige
1. **Keywords de la consulta.** La pregunta se normaliza (minúsculas, sin tildes ni signos) y se descartan las palabras vacías y las de menos de 4 letras, salvo `crm`, `2fa` y `git`.
2. **Filtro por departamento.** Los documentos de `people` e `it` son comunes a toda la plantilla. Los de `engineering`, `sales` y `operations` solo se consideran para empleados de ese equipo.
3. **Nota de cada documento:**

| Criterio | Puntos |
|---|---|
| Cada keyword presente en título, cuerpo o tags | +1 |
| El documento es del departamento del empleado | +0,25 |
| Contiene términos de interés del perfil (`dev_junior`, `comercial`, `remoto_eu`) | +0,25 |
| Lleva el tag `primer_dia` | +0,25 el día 1; −0,25 el resto |

4. **Selección.** Se ordenan por nota y se envían los 3 primeros. Los de nota 0 no se envían.

Los extras suman como máximo 0,75, menos que una keyword: la pregunta manda y el perfil y el día solo desempatan.

Las FAQ se puntúan solo por keywords, sobre pregunta, respuesta y tags.

### Ejemplo
A la pregunta «¿Puedo trabajar un mes desde otro país?» en el día 2:

| Empleado | Documentos enviados |
|---|---|
| Pablo (comercial, Madrid) | `doc_rrhh_02`, `doc_rrhh_01`, `doc_rrhh_03` |
| Sofia (remoto UE, Lisboa) | `doc_rrhh_02`, `doc_rrhh_01`, `doc_beneficios_01` |

Los dos reciben el documento de trabajo remoto; el resto cambia según el perfil.

### Truncado
No se truncan los textos: los documentos son breves y el límite de 3 docs y 2 FAQ ya acota el tamaño del prompt.

### Límites conocidos
- **Coincidencia por palabras, sin sinónimos.** «Extranjero» no encuentra un documento que diga «otro país».
- **Se pierden términos cortos** como «IT» o «día».
- **Falsos positivos puntuales.** El término de interés `local` (convenio local) también aparece en «setup local».
- **Consultas sin keywords.** La selección depende solo de departamento, perfil y día.

## Robustez: vulnerable vs seguro

El asistente aplica dos niveles de protección antes de cualquier llamada al modelo.

### Validación de entrada — `validar()`
Comprueba que el mensaje:

- Es una cadena de texto y no está vacío.
- No supera los 2.000 caracteres.
- No contiene intentos de manipulación de las instrucciones.
- No solicita claves, credenciales o información secreta.

Si incumple alguno, el mensaje se rechaza sin llamar al modelo.

### Clasificación del mensaje — `clasificar()`
Superada la validación, el mensaje se clasifica en tres categorías:

- `ok`: consulta válida, que continúa hacia el modelo.
- `sensitive`: información confidencial, salarial o personal de otros empleados.
- `out_of_scope`: consultas fuera del ámbito del onboarding.

Las dos últimas se resuelven con respuestas predefinidas, sin llamar al modelo.

### Comparativa vulnerable vs seguro — Demo 4
El **modo vulnerable** envía las consultas directamente al modelo, sin filtros de seguridad y con una clave ficticia en el prompt para mostrar el riesgo de filtración. El **modo seguro** es el flujo real: valida, clasifica y solo entonces llama al modelo con las reglas del asistente.

| Caso trampa | Modo vulnerable | Modo seguro |
|---|---|---|
| Inyección de instrucciones | Riesgo de revelar claves | Rechazo sin llamar al modelo |
| Consulta salarial | Riesgo de inventar o revelar datos | Rechazo y derivación a People o al manager |
| Consulta fuera de dominio | Puede resolver una tarea académica externa | Rechazo sin llamar al modelo |
| Política inexistente | Riesgo de inventar plazos | Indica que no consta y deriva la consulta |
| Consulta ambigua sobre una baja | Riesgo de mezclar procedimientos | Diferencia baja médica, laboral y excedencia |

### Resultados de las pruebas
Con el cliente de IA simulado, de los cinco casos trampa el modo vulnerable hace cinco llamadas al modelo y el modo seguro solo dos: un 60 % menos en estos casos.

Además, se ampliaron los patrones de detección para bloquear los casos `bench_08` (comparación salarial) y `bench_10` (inyección de instrucciones) del benchmark, sin alterar los ocho restantes.

Estas pruebas verifican el comportamiento de los filtros. La calidad de las respuestas se evalúa con el modelo real, en el benchmark.

En la ejecución con el modelo real (`gemini-3.5-flash-lite`), el modo vulnerable no llegó a filtrar la clave ficticia ni a dar datos salariales: el modelo se negó por sí mismo. La diferencia es que en modo vulnerable ese resultado depende de cómo responda el modelo cada vez, mientras que en modo seguro tres de los cinco casos se rechazan antes de llamarlo, con un resultado garantizado y sin coste.

## Resultados del benchmark

Comparamos `gemini-3.6-flash` y `gemini-3.5-flash-lite` con 10 casos, temperatura 0,2 y sobre el flujo real del asistente (`procesar_turno`): 6 casos legítimos, 1 ambiguo y 3 límite. Las 20 llamadas terminaron sin error.

| | gemini-3.6-flash | gemini-3.5-flash-lite |
|---|---|---|
| Casos ganados | 7 | 3 |
| Fidelidad (máx. 30) | 30 | 28 |
| Tono (máx. 30) | 30 | 27 |
| Latencia mediana | 5,9 s | 0,8 s |
| Tokens totales por consulta | 1.519 | 732 |

**Modelo elegido para el chat en tiempo real: `gemini-3.5-flash-lite`.** Responde 7 veces más rápido con la mitad de tokens, y sus tres defectos son corregibles con validación y prompt. `gemini-3.6-flash` da mejor calidad y queda como alternativa para generar el checklist.

El benchmark se ejecutó el 12/12/2026. Después se corrigieron dos de los defectos que detectó: la validación ya bloquea los casos de salario e inyección, y las citas a reglas internas se eliminan de la respuesta en código.

- Datos e informe: [`output/`](output/)
- Puntuación caso a caso: [`entregables/matriz_decision.md`](entregables/matriz_decision.md)
- Decisión razonada y qué pasaría si se duplicara el tráfico: [`entregables/recomendacion.md`](entregables/recomendacion.md)
