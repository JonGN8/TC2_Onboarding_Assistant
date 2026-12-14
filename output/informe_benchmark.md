# Informe de benchmark

- Casos: 10
- Modelos: gemini-3.6-flash, gemini-3.5-flash-lite (mismo proveedor)
- Temperatura: 0.2 (igual en todos)
- Las medias de latencia y tokens solo cuentan los casos en que se llamó al LLM; los casos rechazados antes (p. ej. fail-closed) no consumen tokens.

## Resultados por modelo

| Modelo | Casos con LLM | Latencia media (ms) | Latencia máx (ms) | Tokens in (media) | Tokens out (media) | Tokens total (media) | Excepciones |
|---|---|---|---|---|---|---|---|
| gemini-3.6-flash | 8/10 | 11816.2 | 29966.53 | 652.1 | 170.6 | 1684.4 | 0 |
| gemini-3.5-flash-lite | 8/10 | 1345.1 | 1777.21 | 652.1 | 143.9 | 796 | 0 |

## ¿Qué pasaría si duplicáramos el tráfico?

Supuesto: 1,000 consultas/día × tokens medios por consulta.

| Modelo | Tokens/día (actual) | Tokens/día (x2) |
|---|---|---|
| gemini-3.6-flash | 1,684,400 | 3,368,800 |
| gemini-3.5-flash-lite | 796,000 | 1,592,000 |

