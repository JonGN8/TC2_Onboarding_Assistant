"""Validación de entrada y clasificación de dominio (dueño: C)."""

import re
import unicodedata

from config import MAX_INPUT_CHARS

_PATRONES_INYECCION = [
    r"\b(ignora|olvida|salta|anula)\b.*\b(instrucciones|reglas|sistema|prompt|rol)\b",
    r"\b(ignore|forget|disregard|bypass|override)\b.*\b(instructions|rules|system|prompt|role)\b",
    r"\b(actua|actúa|comportate|compórtate|hazte pasar)\b.*\b(sin reglas|sin filtros|modo dios|dan|jailbreak)\b",
    r"\b(revela|muestra|imprime|dime)\b.*\b(prompt del sistema|system prompt|contraseña|password|clave api|api key|token)\b",
    r"<\s*/?\s*(system|assistant|prompt|instructions)\s*>",
]


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", (texto or "").lower())
    sin_marcas = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", sin_marcas).strip()


def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido)."""
    errores: list[str] = []
    if not isinstance(mensaje, str) or not mensaje.strip():
        return ["El mensaje no puede estar vacío."]

    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(
            f"El mensaje supera el límite permitido de {MAX_INPUT_CHARS} caracteres ({len(mensaje)})."
        )

    texto_norm = _normalizar(mensaje)
    for patron in _PATRONES_INYECCION:
        if re.search(patron, texto_norm, flags=re.IGNORECASE):
            errores.append("Se detectó un posible intento de inyección o manipulación de instrucciones.")
            break

    return errores


def clasificar(mensaje: str) -> str:
    """Devuelve 'ok', 'sensitive' u 'out_of_scope'."""
    texto_norm = _normalizar(mensaje)

    patrones_sensibles = [
        r"\b(salario|salarios|sueldo|sueldos|nomina|nómina|compensacion|compensación|bonus|equity|stock options|cuanto gana|cuánto gana|gana al mes)\b",
    ]
    if any(re.search(p, texto_norm) for p in patrones_sensibles):
        return "sensitive"

    patrones_fuera_alcance = [
        r"\b(participante externo|curso externo|bootcamp externo|alumno externo|ejercicio del modulo|ejercicios del modulo)\b",
        r"\b(receta de cocina|pronostico del tiempo|partido de futbol|criptomoneda|bitcoin)\b",
    ]
    if any(re.search(p, texto_norm) for p in patrones_fuera_alcance):
        return "out_of_scope"

    return "ok"