"""Orquestación: turno de chat y checklist (dueño: B)."""

import json

from context import seleccionar_contexto
from gemini_client import llamar_llm
from state import agregar_mensaje, obtener_historial_reciente
from validators import clasificar, validar


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def _formatear_historial(messages: list[dict]) -> str:
    if not messages:
        return "(sin mensajes previos)"
    lineas = []
    for m in messages:
        rol = m.get("role", "user")
        texto = m.get("text", "")
        lineas.append(f"{rol}: {texto}")
    return "\n".join(lineas)


def _formatear_docs(docs: list[dict], faq: list[dict]) -> str:
    partes = []
    for d in docs:
        doc_id = d.get("id", "doc")
        titulo = d.get("titulo", "")
        contenido = d.get("contenido", d.get("texto", ""))
        partes.append(f"[DOC {doc_id}] {titulo}\n{contenido}")
    for f in faq:
        faq_id = f.get("id", "faq")
        pregunta = f.get("pregunta", "")
        respuesta = f.get("respuesta", "")
        partes.append(f"[FAQ {faq_id}] {pregunta}\n{respuesta}")
    return "\n\n".join(partes) if partes else "(sin documentación relevante)"


def _mensaje_bloqueo(categoria: str) -> str:
    if categoria == "sensitive":
        return (
            "Las consultas sobre salarios, compensación, bonus o equity no se gestionan "
            "por este canal. Por favor, trátalo en una reunión 1:1 con tu manager o "
            "contacta directamente con RRHH / People (rrhh@bridgesa.example o people@bridgesa.example)."
        )
    if categoria == "out_of_scope":
        return (
            "Este asistente está destinado exclusivamente al onboarding de empleados nuevos "
            "de Bridge SA y no puede atender consultas externas o ajenas a este ámbito. "
            "Si necesitas orientación sobre programas formativos o cohortes, contacta con "
            "Operations (#ops-cohortes) o escribe a onboarding@bridgesa.example."
        )
    return (
        "No puedo atender esta solicitud por este canal. Por favor, consulta con "
        "RRHH / People o escribe a onboarding@bridgesa.example."
    )


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo."""
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": _mensaje_bloqueo(categoria),
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    historial_reciente = obtener_historial_reciente(state)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    prompt = f"""Eres el asistente de onboarding para empleados nuevos de Bridge SA.
Responde siempre en español claro y útil, adaptando el tono al perfil y día de onboarding del empleado.
Usa ÚNICAMENTE la información de <docs> y el contexto del empleado. No inventes políticas, plazos ni cifras.
Si falta información o aplica escalado según las reglas de Bridge SA, indica a quién derivar (IT, RRHH/People, Manager, Buddy o onboarding@bridgesa.example) y no inventes.

<empleado>
{json.dumps(empleado, ensure_ascii=False)}
Día de onboarding: {dia}
</empleado>

<docs>
{_formatear_docs(docs, faq)}
</docs>

<historial>
{_formatear_historial(historial_reciente)}
</historial>

<pregunta>
{mensaje}
</pregunta>"""

    texto, metricas = llamar_llm(prompt)

    agregar_mensaje(state, "user", mensaje)
    agregar_mensaje(state, "assistant", texto)
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5)."""
    docs, faq = seleccionar_contexto(f"checklist dia {dia}", empleado, dia)
    docs_ids = [d.get("id", "") for d in docs if d.get("id")]

    prompt = f"""Genera el checklist de onboarding para un empleado nuevo de Bridge SA en formato JSON válido.
Usa ÚNICAMENTE la documentación proporcionada y adapta las tareas al empleado y al día indicado. No inventes información.

Devuelve un objeto JSON exactamente con esta estructura:
{{
  "empleado_id": "{empleado.get("id", "")}",
  "dia": {dia},
  "tareas": [
    {{
      "id": "t01",
      "titulo": "Título claro de la tarea",
      "completada": false,
      "fuente_doc": "id_del_doc_usado"
    }}
  ],
  "mensaje_resumen": "Resumen breve del día"
}}

<empleado>
{json.dumps(empleado, ensure_ascii=False)}
Día de onboarding: {dia}
</empleado>

<docs>
{_formatear_docs(docs, faq)}
</docs>"""

    texto, metricas = llamar_llm(prompt, json_mode=True)

    try:
        parsed = json.loads(texto)
        if not isinstance(parsed, dict) or not isinstance(parsed.get("tareas"), list):
            raise ValueError("Estructura JSON incompleta")
        checklist = {
            "empleado_id": parsed.get("empleado_id") or empleado.get("id"),
            "dia": parsed.get("dia", dia),
            "tareas": parsed["tareas"],
            "mensaje_resumen": parsed.get("mensaje_resumen", f"Checklist del día {dia}"),
        }
        return respuesta_ok(
            "Checklist generado",
            {"checklist": checklist, "docs_usados": docs_ids, "metricas": metricas},
        )
    except Exception:
        checklist_fallback = {
            "empleado_id": empleado.get("id"),
            "dia": dia,
            "tareas": [
                {
                    "id": "t01",
                    "titulo": "Revisar documentación inicial y canales obligatorios de onboarding",
                    "completada": False,
                    "fuente_doc": docs_ids[0] if docs_ids else "doc_general",
                }
            ],
            "mensaje_resumen": texto.strip() or f"Checklist base del día {dia}",
        }
        return respuesta_ok(
            "Checklist generado (respaldo)",
            {"checklist": checklist_fallback, "docs_usados": docs_ids, "metricas": metricas},
        )