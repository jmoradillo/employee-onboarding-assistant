"""Benchmark: cada caso × cada modelo (dueño: B en equipo de 3)."""

import json

from config import DATA_DIR, MODELS
from gemini_client import llamar_llm

BENCHMARK_PATH = DATA_DIR / "preguntas_benchmark.json"


def cargar_casos() -> list[dict]:
    with BENCHMARK_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def ejecutar_benchmark() -> list[dict]:
    casos = cargar_casos()
    filas = []
    for caso in casos:
        for modelo in MODELS:
            try:
                texto, metricas = llamar_llm(caso["prompt"], model=modelo)
                filas.append({
                    "caso_id": caso["id"],
                    "modelo": modelo,
                    "elapsed_ms": metricas["elapsed_ms"],
                    "prompt_tokens": metricas["prompt_tokens"],
                    "output_tokens": metricas["output_tokens"],
                    "total_tokens": metricas["total_tokens"],
                    "respuesta": texto,
                    "error": None,
                })
                print(f"  OK  {caso['id']} × {modelo} ({metricas['elapsed_ms']} ms)")
            except Exception as exc:
                filas.append({
                    "caso_id": caso["id"],
                    "modelo": modelo,
                    "elapsed_ms": None,
                    "prompt_tokens": None,
                    "output_tokens": None,
                    "total_tokens": None,
                    "respuesta": "",
                    "error": str(exc),
                })
                print(f"  ERR {caso['id']} × {modelo}: {exc}")
    return filas