# Employee Onboarding Assistant · Team Challenge

> Renombrad este fichero a `README.md` y completad las partes entre `<...>`.

**Equipo:** <nombre 1>, <nombre 2>, <nombre 3>, <nombre 4>

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Reparto de funciones

| Persona | Rol | Módulos que lidera | Rol transversal | Revisa |
|---|---|---|---|---|
| <nombre> | A · Contexto y datos | `context.py`, `state.py`, `data/` | Repo, README, PR final | B |
| <nombre> | B · Asistente | `gemini_client.py`, `prompts.py`, `logic.py`, `main.py`, `config.py` | Calidad del código | C |
| <nombre> | C · Robustez | `validators.py`, `seguridad.py`, `data/casos_trampa.json` | Claves y `.env.example` | D |
| <nombre> | D · Benchmark | `benchmark.py`, `report.py`, `data/preguntas_benchmark.json`, `entregables/` | QA de reproducibilidad | A |

## Instalación

```bash
git clone <URL del repo>
cd <carpeta>
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y rellenad las claves
```

> **Alternativa con `uv`:** `uv venv --python 3.12` en lugar de `python -m venv .venv` y `uv pip install -r requirements.txt` en lugar de `pip install -r requirements.txt` (ver el taller de entornos virtuales).

## Claves necesarias

| Variable | Dónde se obtiene | ¿Obligatoria? |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | Sí |
| `COHERE_API_KEY` | dashboard.cohere.com → API keys | Solo para el estudio entre proveedores |
| `HF_TOKEN` | huggingface.co → Settings → Access Tokens | Solo para el estudio entre proveedores |

Modelos usados: `<modelo del chat>` y `<modelo alternativo>` (temperatura `<0.2>`).

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |

## Política de escalado

<Cuándo deriva el asistente a People, a IT, al manager/buddy o a onboarding@bridgesa.example (Parte 1).>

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

<Qué valida `validar()`, cómo decide `clasificar()` y qué pasa con cada uno de vuestros 5 casos trampa en modo vulnerable y en modo seguro.>

## Resultados del benchmark

<Modelos comparados, latencia y tokens medios (ver `output/`), modelo elegido y por qué. Enlace a `entregables/matriz_decision.md` y `entregables/recomendacion.md`.>
