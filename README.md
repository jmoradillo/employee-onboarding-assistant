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

<Cómo elegís los docs y FAQ de cada turno (filtro por departamento, keywords, día de onboarding), cuántos enviáis como máximo y cómo truncáis textos largos.>

## Robustez: vulnerable vs seguro

<Qué valida `validar()`, cómo decide `clasificar()` y qué pasa con cada uno de vuestros 5 casos trampa en modo vulnerable y en modo seguro.>

## Resultados del benchmark

<Modelos comparados, latencia y tokens medios (ver `output/`), modelo elegido y por qué. Enlace a `entregables/matriz_decision.md` y `entregables/recomendacion.md`.>
