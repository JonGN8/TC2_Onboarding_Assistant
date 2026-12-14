"""Cliente del LLM (dueño: B)."""

import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from config import BASE_DIR, MODEL, MODELS, TEMPERATURE

load_dotenv(BASE_DIR / ".env")


def _crear_cliente() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    return genai.Client()


def _es_error_temporal(exc: Exception) -> bool:
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
        if code in (429, 500, 502, 503, 504):
            return True
    msg = str(exc).upper()
    return any(token in msg for token in ("503", "UNAVAILABLE", "HIGH DEMAND", "429", "RESOURCE_EXHAUSTED"))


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
) -> tuple[str, dict]:
    """Llama al modelo con reintentos ante 503 y fallback a modelos alternativos de config."""
    client = _crear_cliente()

    config_kwargs = {"temperature": temperature}
    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    config = types.GenerateContentConfig(**config_kwargs)

    ultima_exc: Exception | None = None
    inicio_total = time.perf_counter()

    for candidato in _modelos_a_probar(model):
        for intento in range(max_retries_por_modelo + 1):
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
                }

                texto = response.text or ""
                if json_mode and not texto.strip():
                    texto = "{}"

                return texto, metricas
            except Exception as exc:
                ultima_exc = exc
                if _es_error_temporal(exc) and intento < max_retries_por_modelo:
                    time.sleep(1.5 * (intento + 1))
                    continue
                break

    assert ultima_exc is not None
    raise ultima_exc