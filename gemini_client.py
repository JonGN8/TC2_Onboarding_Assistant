"""Cliente del LLM (dueño: B)."""

import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import BASE_DIR, MODEL, TEMPERATURE

load_dotenv(BASE_DIR / ".env")


def _crear_cliente() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    return genai.Client()


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas)."""
    client = _crear_cliente()

    config_kwargs = {"temperature": temperature}
    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    config = types.GenerateContentConfig(**config_kwargs)

    inicio = time.perf_counter()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config,
    )
    elapsed_ms = round((time.perf_counter() - inicio) * 1000, 2)

    usage = getattr(response, "usage_metadata", None)
    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": getattr(usage, "prompt_token_count", None),
        "output_tokens": getattr(usage, "candidates_token_count", None),
        "total_tokens": getattr(usage, "total_token_count", None),
    }

    texto = response.text or ""
    if json_mode and not texto.strip():
        texto = "{}"

    return texto, metricas