"""Benchmark: cada caso × cada modelo (dueño: D).

Ejecuta data/plantilla_preguntas_benchmark.json con cada modelo de MODELS
usando la lógica real del asistente (procesar_turno), mide latencia y tokens
y guarda output/benchmark.csv y output/informe_benchmark.md.
"""

import csv
import json
import statistics
import time
from contextlib import ExitStack
from unittest.mock import patch

import gemini_client
import logic
from config import DATA_DIR, MODELS, OUTPUT_DIR, TEMPERATURE
from context import buscar_empleado
from state import inicializar_estado

DATASET = DATA_DIR / "plantilla_preguntas_benchmark.json"
DIA_ONBOARDING = 1
PAUSA_S = 4          # pausa entre llamadas para cuidar la cuota por minuto (429)
REINTENTOS = 2       # reintentos si hay una excepción (429, 503...)
VOLUMEN_DIARIO = 1000  # supuesto de consultas/día para la proyección de tráfico

CAMPOS_CSV = [
    "id", "empleado_id", "tipo", "modelo", "temperatura",
    "latencia_ms", "latencia_total_ms", "llamadas_llm",
    "tokens_in", "tokens_out", "tokens",
    "status", "mensaje", "error", "prompt", "respuesta",
]


def _sumar(llamadas: list[dict], clave: str) -> int:
    return sum(m.get(clave) or 0 for m in llamadas)


def _ejecutar_caso(modelo: str, caso: dict) -> dict:
    """Ejecuta un caso con un modelo concreto y devuelve una fila del benchmark."""
    original = gemini_client.llamar_llm
    llamadas: list[dict] = []

    def envoltorio(prompt, **kwargs):
        # Fuerza el modelo que se está evaluando y captura las métricas.
        kwargs["model"] = modelo
        texto, metricas = original(prompt, **kwargs)
        llamadas.append(metricas)
        return texto, metricas

    fila = {
        "id": caso["id"],
        "empleado_id": caso.get("empleado_id", ""),
        "tipo": caso.get("tipo", ""),
        "modelo": modelo,
        "temperatura": TEMPERATURE,
        "prompt": caso["prompt"],
    }

    resultado: dict = {}
    error = ""
    inicio = time.perf_counter()
    for intento in range(1, REINTENTOS + 2):
        llamadas.clear()
        error = ""
        try:
            empleado = buscar_empleado(caso["empleado_id"])
            estado = inicializar_estado(empleado, dia_onboarding=DIA_ONBOARDING)
            with ExitStack() as pila:
                pila.enter_context(patch.object(gemini_client, "llamar_llm", envoltorio))
                if hasattr(logic, "llamar_llm"):  # por si logic lo importó directamente
                    pila.enter_context(patch.object(logic, "llamar_llm", envoltorio))
                resultado = logic.procesar_turno(estado, caso["prompt"])
            break
        except Exception as e:  # noqa: BLE001
            error = f"{type(e).__name__}: {e}"[:300]
            if intento <= REINTENTOS:
                time.sleep(10 * intento)
    total_ms = round((time.perf_counter() - inicio) * 1000, 2)

    data = resultado.get("data", {}) or {}
    fila.update(
        {
            "latencia_ms": round(_sumar(llamadas, "elapsed_ms"), 2),
            "latencia_total_ms": total_ms,
            "llamadas_llm": len(llamadas),
            "tokens_in": _sumar(llamadas, "prompt_tokens"),
            "tokens_out": _sumar(llamadas, "output_tokens"),
            "tokens": _sumar(llamadas, "total_tokens"),
            "status": resultado.get("status", ""),
            "mensaje": resultado.get("mensaje", ""),
            "error": error,
            "respuesta": data.get("respuesta", "") or "",
        }
    )
    return fila


def _media(valores: list) -> float:
    return round(statistics.mean(valores), 1) if valores else 0


def _generar_informe(filas: list[dict]) -> str:
    n_casos = len({f["id"] for f in filas})
    lineas = [
        "# Informe de benchmark",
        "",
        f"- Casos: {n_casos}",
        f"- Modelos: {', '.join(MODELS)} (mismo proveedor)",
        f"- Temperatura: {TEMPERATURE} (igual en todos)",
        "- Las medias de latencia y tokens solo cuentan los casos en que se llamó al "
        "LLM; los casos rechazados antes (p. ej. fail-closed) no consumen tokens.",
        "",
        "## Resultados por modelo",
        "",
        "| Modelo | Casos con LLM | Latencia media (ms) | Latencia máx (ms) | "
        "Tokens in (media) | Tokens out (media) | Tokens total (media) | Excepciones |",
        "|---|---|---|---|---|---|---|---|",
    ]
    tokens_medios = {}
    for modelo in MODELS:
        fm = [f for f in filas if f["modelo"] == modelo]
        con_llm = [f for f in fm if f["llamadas_llm"] > 0 and not f["error"]]
        lat = [f["latencia_ms"] for f in con_llm]
        tokens_medios[modelo] = _media([f["tokens"] for f in con_llm])
        lineas.append(
            f"| {modelo} | {len(con_llm)}/{len(fm)} | {_media(lat)} | "
            f"{max(lat) if lat else 0} | {_media([f['tokens_in'] for f in con_llm])} | "
            f"{_media([f['tokens_out'] for f in con_llm])} | {tokens_medios[modelo]} | "
            f"{sum(1 for f in fm if f['error'])} |"
        )

    lineas += [
        "",
        "## ¿Qué pasaría si duplicáramos el tráfico?",
        "",
        f"Supuesto: {VOLUMEN_DIARIO:,} consultas/día × tokens medios por consulta.",
        "",
        "| Modelo | Tokens/día (actual) | Tokens/día (x2) |",
        "|---|---|---|",
    ]
    for modelo in MODELS:
        actual = int(tokens_medios[modelo] * VOLUMEN_DIARIO)
        lineas.append(f"| {modelo} | {actual:,} | {actual * 2:,} |")
    lineas += [
       "Análisis y recomendación en entregables/recomendacion.md.",
    ]
    return "\n".join(lineas)


def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/plantilla_preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve una fila por caso y modelo (latencia, tokens, respuesta, error)
    y guarda CSV e informe en output/.
    """
    with open(DATASET, encoding="utf-8") as f:
        casos = json.load(f)

    filas: list[dict] = []
    for caso in casos:
        for modelo in MODELS:
            print(f"  {caso['id']} · {modelo} ...", end=" ", flush=True)
            fila = _ejecutar_caso(modelo, caso)
            filas.append(fila)
            if fila["error"]:
                print(f"EXCEPCIÓN: {fila['error']}")
            else:
                print(f"{fila['status']} · {fila['latencia_ms']} ms · {fila['tokens']} tokens")
            time.sleep(PAUSA_S)

    OUTPUT_DIR.mkdir(exist_ok=True)
    with open(OUTPUT_DIR / "benchmark.csv", "w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS_CSV)
        escritor.writeheader()
        escritor.writerows(filas)
    (OUTPUT_DIR / "informe_benchmark.md").write_text(_generar_informe(filas), encoding="utf-8")
    print(f"  Guardado en {OUTPUT_DIR}")
    return filas