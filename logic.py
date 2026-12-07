"""Orquestación: turno de chat y checklist (dueño: B).

Orquesta el chat (validación, contexto, prompt y modelo) y el checklist.
"""
import json

from config import MAX_HISTORY
from context import seleccionar_contexto
from gemini_client import llamar_llm
from prompts import construir_prompt_chat, construir_prompt_checklist
from validators import clasificar, validar

MENSAJES_RECHAZO = {
    "sensitive": "No puedo darte esa información. Para temas de salario o datos de otros empleados, consulta con tu manager o con People en una reunión 1:1.",
    "out_of_scope": "Este canal es solo para el onboarding de empleados de Bridge SA. Para otras consultas, escribe a onboarding@bridgesa.example.",
}

def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo.
    """
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": MENSAJES_RECHAZO[categoria],
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)
    historial = state["messages"][-MAX_HISTORY:]
    prompt = construir_prompt_chat(empleado, dia, docs, faq, mensaje, historial)
    texto, metricas = llamar_llm(prompt)

    state["messages"].append({"role": "user", "text": mensaje})
    state["messages"].append({"role": "assistant", "text": texto})
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5).

    TODO (B, D4): pedir el JSON al modelo (json_mode=True), parsearlo y validarlo.
    STUB: checklist fijo con el formato del enunciado.
    """
    docs, _ = seleccionar_contexto(f"tareas del día {dia} de onboarding", empleado, dia)
    prompt = construir_prompt_checklist(empleado, dia, docs)
    texto, metricas = llamar_llm(prompt, json_mode=True)
    try:
        checklist = json.loads(texto)
    except json.JSONDecodeError:
        return respuesta_error("Checklist rechazado", ["El modelo no devolvió un JSON válido."])
    return respuesta_ok(
        "Checklist generado",
        {"checklist": checklist, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )
