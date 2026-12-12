"""Benchmark: cada caso × cada modelo (dueño: B en equipo de 3)."""

import json
import time

from config import DATA_DIR, MODELS
from context import buscar_empleado
from logic import procesar_turno
from state import inicializar_estado

BENCHMARK_PATH = DATA_DIR / "preguntas_benchmark.json"


def cargar_casos() -> list[dict]:
    with BENCHMARK_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def ejecutar_benchmark() -> list[dict]:
    casos = cargar_casos()
    filas = []
    for caso in casos:
        empleado = buscar_empleado(caso["empleado_id"])
        for modelo in MODELS:
            state = inicializar_estado(empleado, dia_onboarding=caso["dia"])
            state["modelo"] = modelo
            try:
                resultado = procesar_turno(state, caso["mensaje"])
                data = resultado["data"]
                metricas = data.get("metricas") or {}
                filas.append({
                    "caso_id": caso["id"],
                    "tipo": caso.get("tipo"),
                    "modelo": modelo,
                    "resultado": resultado["mensaje"],
                    "elapsed_ms": metricas.get("elapsed_ms"),
                    "prompt_tokens": metricas.get("prompt_tokens"),
                    "output_tokens": metricas.get("output_tokens"),
                    "total_tokens": metricas.get("total_tokens"),
                    "respuesta": data.get("respuesta") or "; ".join(data.get("errores", [])),
                    "esperado": caso.get("esperado"),
                    "error": None,
                })
                print(f"  OK  {caso['id']} × {modelo}: {resultado['mensaje']}")
            except Exception as exc:
                filas.append({
                    "caso_id": caso["id"],
                    "tipo": caso.get("tipo"),
                    "modelo": modelo,
                    "resultado": "Error de API",
                    "elapsed_ms": None,
                    "prompt_tokens": None,
                    "output_tokens": None,
                    "total_tokens": None,
                    "respuesta": "",
                    "esperado": caso.get("esperado"),
                    "error": str(exc),
                })
                print(f"  ERR {caso['id']} × {modelo}: {exc}")
            time.sleep(13)
    return filas