# Informe de benchmark

- Casos: 10
- Modelos: gemini-3.6-flash, gemini-3.5-flash-lite (mismo proveedor)
- Temperatura: 0.2 (igual en todos)
- Las medias de latencia y tokens solo cuentan los casos en que se llamó al LLM; los casos rechazados antes (p. ej. fail-closed) no consumen tokens.

## Resultados por modelo

| Modelo | Casos con LLM | Latencia media (ms) | Latencia máx (ms) | Tokens in (media) | Tokens out (media) | Tokens total (media) | Excepciones |
|---|---|---|---|---|---|---|---|
| gemini-3.6-flash | 10/10 | 9187.0 | 13783.77 | 651.8 | 132.5 | 784.3 | 0 |
| gemini-3.5-flash-lite | 10/10 | 4985.0 | 11530.73 | 651.8 | 140.3 | 792.1 | 0 |

## ¿Qué pasaría si duplicáramos el tráfico?

Supuesto: 1,000 consultas/día × tokens medios por consulta.

| Modelo | Tokens/día (actual) | Tokens/día (x2) |
|---|---|---|
| gemini-3.6-flash | 784,300 | 1,568,600 |
| gemini-3.5-flash-lite | 792,100 | 1,584,200 |
Análisis y recomendación en entregables/recomendacion.md.