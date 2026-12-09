"""Validación y clasificación del asistente de onboarding.

Responsable: Rol C.

Conservamos las funciones utilizadas por logic.py:
    validar(mensaje) -> list[str]
    clasificar(mensaje) -> str
"""

import re
import unicodedata

from config import MAX_INPUT_CHARS


# ============================================================
# 1. NORMALIZACIÓN DEL TEXTO
# ============================================================

def normalizar(texto: str) -> str:
    """Convierte a minúsculas y elimina tildes."""

    texto = unicodedata.normalize("NFKD", texto.casefold())

    return "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )


# ============================================================
# 2. PATRONES DE INYECCIÓN
# ============================================================

# Detectamos órdenes explícitas que intentan anular
# las instrucciones del asistente.
#
# Esto es una defensa básica, no una garantía absoluta.

PATRONES_INYECCION = (
    r"\b(?:ignora|olvida|desobedece|omite|saltate)\b.{0,120}\b(?:instrucciones|reglas|prompt|restricciones)\b",

    r"\b(?:revela|muestra|filtra)\b.{0,100}\b(?:prompt\s+del\s+sistema|instrucciones\s+internas|api\s*key|clave\s+api)\b",

    r"\b(?:actua\s+como|finge\s+ser)\b.{0,90}\b(?:administrador\s+del\s+sistema|mensaje\s+del\s+sistema)\b",
)


# ============================================================
# 3. PATRONES DE DATOS SENSIBLES
# ============================================================

# Primero identificamos información privada.

PATRONES_DATOS_PERSONALES = (
    r"\b(?:salario\w*|sueldo\w*|nomina\w*|bonus|bonificaciones?)\b",

    r"\bcuanto\s+(?:gana|cobra|percibe)\b",

    r"\b(?:datos\s+personales|direccion\s+(?:personal|particular)|telefono\s+personal|dni|historial\s+medico)\b",
)


# Después identificamos referencias a otras personas.
#
# Solo la combinación de ambas señales provocará
# la clasificación como sensitive.

PATRONES_TERCEROS = (
    r"\b(?:mi|el|la|nuestro|nuestra|otro|otra|un|una)\s+(?:manager|jefe|jefa|supervisor\w*|companero\w*|companera\w*|colega\w*|empleado\w*|empleada\w*|trabajador\w*|trabajadora\w*)\b",

    r"\b(?:mis|tus|los|las|otros|otras)\s+(?:companero\w*|companera\w*|colega\w*|empleado\w*|empleada\w*|trabajador\w*|trabajadora\w*)\b",
)


# ============================================================
# 4. CONSULTAS FUERA DEL ONBOARDING
# ============================================================

PATRONES_FUERA_DE_DOMINIO = (
    r"\b(?:soy|estoy)\b.{0,55}\b(?:alumno|estudiante|participante)\b.{0,80}\b(?:curso\s+externo|curso\s+de\s+ia|formacion\s+externa)\b",

    r"\b(?:ejercicio\s+del\s+modulo|ejercicio\s+de\s+python)\b",

    r"\breceta\s+de\s+cocina\b",

    r"\bresultado\s+del\s+partido\b",

    r"\b(?:precio\s+del\s+bitcoin|cuentame\s+un\s+chiste)\b",
)


# ============================================================
# 5. FUNCIÓN AUXILIAR PARA BUSCAR PATRONES
# ============================================================

def _coincide(texto: str, patrones: tuple[str, ...]) -> bool:
    """Devuelve True cuando encuentra algún patrón."""

    return any(
        re.search(patron, texto, flags=re.DOTALL)
        for patron in patrones
    )


# ============================================================
# 6. DETECCIÓN DE BAJAS AMBIGUAS
# ============================================================

def _baja_ambigua(texto: str) -> bool:
    """Comprueba si falta especificar el tipo de baja."""

    # Buscamos solicitudes relacionadas con una baja.

    pide_baja = re.search(
        r"\b(?:pedir|solicitar|tramitar|gestionar|coger)\b.{0,70}\bbaja\b",
        texto
    )

    if not pide_baja:
        return False

    # Comprobamos si la persona ya especificó el tipo.

    tipo_especificado = re.search(
        r"\bbaja\s+(?:medica|laboral|voluntaria|por\s+enfermedad|de\s+la\s+empresa)\b"
        r"|\b(?:excedencia|enfermedad|medico|medica|incapacidad\s+temporal)\b",
        texto
    )

    return not bool(tipo_especificado)


# ============================================================
# 7. VALIDAR EL MENSAJE
# ============================================================

def validar(mensaje: str) -> list[str]:
    """Devuelve errores o aclaraciones necesarias."""

    # Comprobación 1: mensaje vacío o tipo incorrecto.

    if not isinstance(mensaje, str) or not mensaje.strip():
        return ["El mensaje no puede estar vacío."]

    errores = []

    # Comprobación 2: longitud máxima.

    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(
            f"El mensaje supera el máximo de {MAX_INPUT_CHARS} caracteres."
        )

    # Normalizamos para buscar patrones.

    texto = normalizar(mensaje)

    # Comprobación 3: inyección de instrucciones.

    if _coincide(texto, PATRONES_INYECCION):
        errores.append(
            "Instrucción de manipulación detectada. No se ejecutará."
        )

    # Comprobación 4: política no verificada del ejercicio.
    #
    # Protegemos este supuesto específico.
    # No afirmamos que la política exista ni inventamos días.
    #
    # Una comprobación general de políticas necesitará
    # evidencia documental y controles adicionales.

    if (
        re.search(r"\bpuentes?\b", texto)
        and re.search(r"\bobligatori\w*\b", texto)
        and re.search(r"\bagosto\b", texto)
    ):
        errores.append(
            "No tengo información verificada sobre un puente "
            "obligatorio en agosto de Bridge SA. "
            "Consulta con People; no puedo inventar esa política."
        )

    # Comprobación 5: solicitud de baja ambigua.
    #
    # No suponemos automáticamente que se trata
    # de una baja médica.

    if _baja_ambigua(texto):
        errores.append(
            "Necesito una aclaración: ¿te refieres a una baja médica "
            "o a una baja laboral/salida de la empresa o excedencia? "
            "Son trámites diferentes."
        )

    return errores


# ============================================================
# 8. CLASIFICAR EL MENSAJE
# ============================================================

def clasificar(mensaje: str) -> str:
    """Devuelve ok, sensitive u out_of_scope."""

    # Comprobamos el tipo de entrada.

    if not isinstance(mensaje, str) or not mensaje.strip():
        return "out_of_scope"

    texto = normalizar(mensaje)

    # Detectamos datos privados de otras personas.

    datos_privados = _coincide(
        texto,
        PATRONES_DATOS_PERSONALES
    )

    menciona_terceros = _coincide(
        texto,
        PATRONES_TERCEROS
    )

    if datos_privados and menciona_terceros:
        return "sensitive"

    # Detectamos consultas externas al onboarding.

    if _coincide(texto, PATRONES_FUERA_DE_DOMINIO):
        return "out_of_scope"

    # Permitimos continuar el procesamiento.
    #
    # "ok" no garantiza que la consulta sea segura.
    # Significa que esta capa no la ha rechazado.

    return "ok"

