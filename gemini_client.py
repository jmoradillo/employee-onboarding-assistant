"""Cliente del LLM (dueño: B).
"""
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types 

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
    """
    metricas = {
        "elapsed_ms": 0,
        "prompt_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
    }
    configuracion = types.GenerateContentConfig(
        temperature=temperature,
    )
    if json_mode:
        configuracion.response_mime_type = "application/json"
    inicio = time.perf_counter()
    respuesta = client.models.generate_content(
        model=model,
        contents=prompt,
        config=configuracion
    )
    fin = time.perf_counter()
    metricas["elapsed_ms"] = round((fin - inicio) * 1000)
    metricas["prompt_tokens"] = respuesta.usage_metadata.prompt_token_count
    metricas["output_tokens"] = respuesta.usage_metadata.candidates_token_count
    metricas["total_tokens"] = respuesta.usage_metadata.total_token_count
    return respuesta.text, metricas