"""Cliente del LLM (dueño: B)."""

import os
import random
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from config import BASE_DIR, MODEL, MODELS, TEMPERATURE

load_dotenv(BASE_DIR / ".env")

DEFAULT_TIMEOUT_SECONDS = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "45"))
LLM_DEBUG = os.getenv("LLM_DEBUG", "0").strip().lower() in ("1", "true", "yes")


def _crear_cliente(timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS) -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    kwargs: dict = {}
    if api_key:
        kwargs["api_key"] = api_key

    # En google-genai el timeout en ms suele ir en HttpOptions; si cambia en tu versión, cae limpio.
    timeout_ms = max(1000, int(timeout_seconds * 1000))
    try:
        kwargs["http_options"] = types.HttpOptions(timeout=timeout_ms)
    except Exception:
        pass

    try:
        return genai.Client(**kwargs)
    except TypeError:
        kwargs.pop("http_options", None)
        return genai.Client(**kwargs)


def _es_error_temporal(exc: Exception) -> bool:
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
        if code in (429, 500, 502, 503, 504):
            return True
    msg = str(exc).upper()
    return any(
        token in msg
        for token in (
            "503",
            "UNAVAILABLE",
            "HIGH DEMAND",
            "429",
            "RESOURCE_EXHAUSTED",
            "TIMEOUT",
            "DEADLINE_EXCEEDED",
            "TIMED OUT",
        )
    )


def _modelos_a_probar(modelo_preferido: str) -> list[str]:
    candidatos = [modelo_preferido]
    for m in MODELS:
        if m and m not in candidatos:
            candidatos.append(m)
    return candidatos


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
    max_retries_por_modelo: int = 2,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    verbose: bool = LLM_DEBUG,
) -> tuple[str, dict]:
    """Llama al modelo con timeout, reintentos acotados ante 503/429 y fallback."""
    client = _crear_cliente(timeout_seconds=timeout_seconds)

    config_kwargs: dict = {"temperature": temperature}
    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    config = types.GenerateContentConfig(**config_kwargs)

    ultima_exc: Exception | None = None
    inicio_total = time.perf_counter()
    intentos_totales = 0
    modelos_probados = _modelos_a_probar(model)

    for idx_modelo, candidato in enumerate(modelos_probados):
        for intento in range(max_retries_por_modelo + 1):
            intentos_totales += 1
            t_intento = time.perf_counter()
            if verbose:
                print(
                    f"[LLM] modelo={candidato} intento={intento + 1}/{max_retries_por_modelo + 1} "
                    f"timeout={timeout_seconds}s"
                )
            try:
                response = client.models.generate_content(
                    model=candidato,
                    contents=prompt,
                    config=config,
                )
                elapsed_ms = round((time.perf_counter() - inicio_total) * 1000, 2)

                usage = getattr(response, "usage_metadata", None)
                metricas = {
                    "elapsed_ms": elapsed_ms,
                    "prompt_tokens": getattr(usage, "prompt_token_count", None),
                    "output_tokens": getattr(usage, "candidates_token_count", None),
                    "total_tokens": getattr(usage, "total_token_count", None),
                    "model_used": candidato,
                    "attempts": intentos_totales,
                    "fallback_used": idx_modelo > 0,
                }

                texto = response.text or ""
                if json_mode and not texto.strip():
                    texto = "{}"

                return texto, metricas
            except Exception as exc:
                ultima_exc = exc
                dur_ms = round((time.perf_counter() - t_intento) * 1000, 1)
                if verbose:
                    print(f"[LLM] fallo en {candidato} ({dur_ms} ms): {type(exc).__name__}: {exc}")

                if _es_error_temporal(exc) and intento < max_retries_por_modelo:
                    espera = min(8.0, 1.5 * (intento + 1)) + random.uniform(0.0, 0.5)
                    time.sleep(espera)
                    continue
                break

    assert ultima_exc is not None
    raise ultima_exc