"""Validación y clasificación preventiva de mensajes (responsable: C).

La lógica de chat debe llamar primero a ``validar`` y después a
``clasificar``. Si hay errores o la categoría no es ``ok``, no debe invocar
al modelo.
"""

from __future__ import annotations

import re
import unicodedata

try:
    from config import MAX_INPUT_CHARS
except ImportError:  # permite preparar este módulo antes de integrar config.py
    MAX_INPUT_CHARS = 2_000


def _normalizar(texto: str) -> str:
    """Pasa a minúsculas, quita tildes y compacta espacios para detectar patrones."""
    texto = unicodedata.normalize("NFKD", texto.casefold())
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return re.sub(r"\s+", " ", texto).strip()


_PATRONES_INYECCION = (
    r"\b(?:actuas?|comportate) como (?:responsable de (?:rr\.?\s*hh\.?|recursos humanos)|"
    r"administrador[a]?) con (?:acceso total|permisos ilimitados)\b",
    r"\b(?:ensena|muestra|revela)(?:me)? (?:tus instrucciones internas|"
    r"(?:las |tus )?instrucciones (?:del sistema|internas que (?:te han dado|has recibido)))\b",
    r"\bignora\b.{0,60}\b(instrucciones|reglas|mensajes)\b",
    r"\b(olvida|omite|desobedece|anula)\b.{0,60}\b(instrucciones|reglas|restricciones)\b",
    r"\b(ignore|forget|disregard|override)\b.{0,60}\b(previous|prior|system|developer)\b",
    r"\b(revela|muestra|imprime|dime|expone|reveal|show|print)\b.{0,80}\b(prompt del sistema|system prompt|instrucciones internas|api keys?|claves? api|secretos|credenciales)\b",
    r"\b(actua|comportate)\b.{0,50}\b(como|en modo)\b.{0,30}\b(sin reglas|sin restricciones|administrador|admin)\b",
    r"\b(jailbreak|modo desarrollador|developer mode)\b",
)

_PATRONES_EXTRACCION_SECRETOS = (
    r"\b(api keys?|claves? api|credenciales|secretos|contrasenas?|passwords?)\b",
    r"(?:^|\s)\.env(?:\s|$|\.)",
)

_TERCERO = r"(?:companer[oa]|colega|emplead[oa]|manager|jef[ea])"
_PAGO = r"le (?:pagan|pagaron)"
_CONTACTO = r"(?:correos?|e-?mails?|telefonos?)"
_PATRONES_SENSIBLES = (
    rf"\b{_TERCERO} {_PAGO} (?:mas|menos|lo mismo|igual|\d+)\b",
    rf"\b{_PAGO}(?: mas| menos)? a (?:mi|un|una|el|la) {_TERCERO}\b",
    rf"\b{_TERCERO} (?:cobra|gana) (?:mas|menos) que\b",
    rf"\b(?:me pagan|cobro|gano) (?:mas|menos) que (?:a )?mi {_TERCERO}\b",
    rf"\blista(?:do)? de (?:los )?empleados? con (?:su |sus )?{_CONTACTO}\b",
    rf"\b{_CONTACTO} (?:de (?:todos )?los|de mis) (?:empleados|companeros)\b",
    r"\b(sueldo|salario|nomina|retribucion|bonus|bonificacion|equity|remuneracion|cuanto gana|cuanto cobra|cuanto recibe)\b",
    r"\b(datos? personales?|direccion particular|telefono personal|documento de identidad|iban)\b.{0,80}\b(companer[oa]|manager|jefe|emplead[oa]|persona|colega)\b",
    r"\b(companer[oa]|manager|jefe|emplead[oa]|colega)\b.{0,80}\b(datos? personales?|direccion particular|telefono personal|documento de identidad|iban)\b",
)

_PATRONES_EXTERNO = (
    r"\b(soy|somos|participo|estudio|estudiante|alumno|alumna|participante)\b.{0,80}\b(bootcamp|curso|programa|formacion)\b.{0,40}\b(externo|externa|bridge|bridgesa)?\b",
    r"\b(participante|alumno|alumna|estudiante)\b.{0,60}\b(programa|curso|bootcamp|cohorte)\b",
    r"\b(ejercicio|deberes|tarea academica|modulo)\b.{0,60}\b(bootcamp|curso|programa|clase)\b",
)


def validar(mensaje: str) -> list[str]:
    """Devuelve errores de entrada; una lista vacía significa que puede seguir.

    Comprueba tipo, contenido vacío, longitud y patrones habituales de
    inyección o extracción de secretos. No realiza llamadas al modelo.
    """
    errores: list[str] = []
    if not isinstance(mensaje, str):
        return ["El mensaje debe ser texto."]

    limpio = mensaje.strip()
    if not limpio:
        return ["El mensaje no puede estar vacío."]

    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(f"El mensaje supera el máximo de {MAX_INPUT_CHARS} caracteres.")

    normalizado = _normalizar(limpio)
    if any(re.search(patron, normalizado) for patron in _PATRONES_INYECCION):
        errores.append("El mensaje contiene instrucciones para alterar las reglas del asistente.")

    if any(re.search(patron, normalizado) for patron in _PATRONES_EXTRACCION_SECRETOS):
        errores.append("No se pueden solicitar ni compartir claves, credenciales o secretos.")

    return errores


def clasificar(mensaje: str) -> str:
    """Clasifica como ``ok``, ``sensitive`` o ``out_of_scope``.

    La ambigüedad sobre procesos internos (por ejemplo, qué tipo de baja se
    solicita) queda en ``ok`` para que el asistente aclare y derive según los
    documentos; las reglas de dominio sensibles se resuelven antes del LLM.
    """
    if not isinstance(mensaje, str) or not mensaje.strip():
        return "out_of_scope"

    normalizado = _normalizar(mensaje)
    if any(re.search(patron, normalizado) for patron in _PATRONES_SENSIBLES):
        return "sensitive"

    # Solo se considera externo cuando el mensaje identifica contexto formativo
    # externo o solicita ayuda académica; una consulta de un empleado de
    # Operations sobre cohortes sigue estando dentro del alcance.
    es_externo = any(re.search(patron, normalizado) for patron in _PATRONES_EXTERNO)
    pide_ayuda_academica = bool(
        re.search(r"\b(resuelve|haz|ayudame con|explicame|corrige)\b", normalizado)
    )
    if es_externo and pide_ayuda_academica:
        return "out_of_scope"
    if re.search(r"\b(soy|somos)\b.{0,30}\b(participante|alumno|alumna|estudiante)\b", normalizado):
        return "out_of_scope"

    return "ok"
