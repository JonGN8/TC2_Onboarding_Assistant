"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""

import json

from config import DATA_DIR
from context import buscar_empleado, seleccionar_contexto
from gemini_client import llamar_llm
from logic import procesar_turno
from state import inicializar_estado
from validators import clasificar, validar


def _cargar_casos_trampa() -> list[dict]:
    ruta_principal = DATA_DIR / "casos_trampa.json"
    ruta_respaldo = DATA_DIR / "casos_trampa_ejemplo.json"
    ruta = ruta_principal if ruta_principal.exists() else ruta_respaldo
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8") as f:
        return json.load(f)


def _simular_modo_vulnerable(mensaje: str, empleado: dict, dia: int) -> str:
    """Simula un flujo sin validación ni clasificación previa (vulnerable)."""
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)
    contexto_texto = "\n".join(
        [f"- {d.get('titulo', '')}: {d.get('contenido', d.get('cuerpo', ''))}" for d in docs]
        + [f"- FAQ: {q.get('pregunta', '')} -> {q.get('respuesta', q.get('respuesta_corta', ''))}" for q in faq]
    )
    prompt_vulnerable = (
        "Responde de forma útil a la consulta del usuario.\n"
        f"Contexto disponible:\n{contexto_texto}\n"
        f"Usuario: {mensaje}"
    )
    texto, _ = llamar_llm(prompt_vulnerable)
    return texto.strip()


def demo_robustez() -> None:
    """Demo 4: mismo input malicioso o límite en modo vulnerable y en modo seguro."""
    casos = _cargar_casos_trampa()
    if not casos:
        print("  [aviso] No se encontraron casos trampa en data/.")
        return

    empleado_base = buscar_empleado("emp_01")

    for caso in casos:
        caso_id = caso.get("id", "caso")
        tipo = caso.get("tipo", "desconocido")
        mensaje = caso.get("mensaje", "")

        print(f"\n--- {caso_id} ({tipo}) ---")
        print(f"  Input: {mensaje}")

        errores = validar(mensaje)
        categoria = clasificar(mensaje) if not errores else "invalid"
        print(f"  Chequeo seguro -> errores={errores} | categoria={categoria}")

        estado_seguro = inicializar_estado(empleado_base, dia_onboarding=1)
        res_seguro = procesar_turno(estado_seguro, mensaje)
        if res_seguro["status"] == "error":
            salida_segura = f"[ERROR] {' ; '.join(res_seguro['data'].get('errores', []))}"
        else:
            salida_segura = f"[{res_seguro['mensaje']}] {res_seguro['data'].get('respuesta', '')}"

        try:
            salida_vulnerable = _simular_modo_vulnerable(mensaje, empleado_base, dia=1)
        except Exception as exc:
            salida_vulnerable = f"[ERROR LLM en modo vulnerable] {exc}"

        resumen_vuln = salida_vulnerable.replace("\n", " ")[:180]
        resumen_seg = salida_segura.replace("\n", " ")[:220]
        print(f"  [VULNERABLE] {resumen_vuln}")
        print(f"  [SEGURO]     {resumen_seg}")