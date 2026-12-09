"""Estado de sesión: empleado, día de onboarding e historial (dueño: A)."""

from config import MAX_HISTORY


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Inicializa el estado de sesión del empleado."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


def agregar_mensaje(state: dict, role: str, text: str) -> list[dict]:
    """Añade un mensaje al historial del estado y devuelve la lista."""
    mensajes = state.setdefault("messages", [])
    mensajes.append({"role": role, "text": text})
    return mensajes


def obtener_historial_reciente(state: dict, max_mensajes: int = MAX_HISTORY) -> list[dict]:
    """Devuelve los últimos `max_mensajes` mensajes del historial."""
    mensajes = state.get("messages", [])
    if max_mensajes <= 0:
        return []
    return mensajes[-max_mensajes:]