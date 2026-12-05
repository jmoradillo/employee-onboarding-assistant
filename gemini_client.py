"""Cliente del LLM (dueño: B).

STUB del día 1: devuelve datos de prueba sin llamar a la API, para que el resto
del equipo pueda trabajar desde el primer día. Mantened la firma.
"""
import time

from dotenv import load_dotenv
from google import genai

from config import MODEL, TEMPERATURE

load_dotenv()
client = genai.Client()     

def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True el texto debe ser un JSON válido.

    TODO (B, D2): sustituir el stub por la llamada real a Gemini (google-genai),
    con la clave cargada desde .env y midiendo latencia y tokens.
    """
    metricas = {
        "elapsed_ms": 0,
        "prompt_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
    }
    inicio = time.perf_counter()
    respuesta = client.models.generate_content(
        model=model,
        contents=prompt,
    )
    fin = time.perf_counter()
    metricas["elapsed_ms"] = round((fin - inicio) * 1000)
    metricas["prompt_tokens"] = respuesta.usage_metadata.prompt_token_count
    metricas["output_tokens"] = respuesta.usage_metadata.candidates_token_count
    metricas["total_tokens"] = respuesta.usage_metadata.total_token_count
    return respuesta.text, metricas