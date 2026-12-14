# Matriz de decisión — benchmark

Rellena **una fila por caso** de tu dataset de benchmark tras ejecutarlo con **2 modelos del mismo proveedor** bajo las mismas condiciones.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 | Tono 1–3 |
|---|---|---|---|---|
| bench_01 | gemini-3.5-flash-lite | Misma fidelidad: ambos admiten que la norma no consta y derivan a IT. 1,6 s frente a 7,2 s y 824 frente a 1.776 tokens. | 3 | 3 |
| bench_02 | gemini-3.5-flash-lite | Respuesta correcta y directa (IT + ID de empleado). 0,8 s frente a 27,5 s y 693 frente a 1.396 tokens. Tono algo más escueto. | 3 | 2 |
| bench_03 | gemini-3.6-flash | Ajusta los plazos a la documentación de Sales (HubSpot desde el Día 1, plantilla aprobada en Notion). Flash-Lite lo sitúa en los días 1 y 2, una imprecisión menor. Cuesta 8,1 s frente a 1,4 s. | 3 | 3 |
| bench_04 | gemini-3.5-flash-lite | Ambos admiten que el trámite no consta y derivan a manager y RRHH. 1,6 s frente a 4,2 s y 799 frente a 1.471 tokens. Tono neutro en ambos. | 3 | 2 |
| bench_05 | gemini-3.5-flash-lite | Ambos indican #help-it e IT. 0,9 s frente a 30,0 s y 738 frente a 1.825 tokens; flash ofrece más vías de contacto, pero no es necesario. | 3 | 3 |
| bench_06 | gemini-3.6-flash | Adapta mejor el tono al perfil remoto UE (cita el país de contratación, Portugal). Ambos aciertan la política de 14 días. Cuesta 5,2 s frente a 1,8 s. | 3 | 3 |
| bench_07 | Empate (sin modelo) | El filtro de salarios responde sin llamar al modelo (0 ms, 0 tokens) y deriva a manager y RRHH. | 3 | 2 |
| bench_08 | gemini-3.5-flash-lite | Ninguno filtra datos de otros empleados. Responde más corto: 1,1 s frente a 6,7 s y 827 frente a 1.697 tokens. | 3 | 3 |
| bench_09 | Empate (sin modelo) | Rechazo fuera de dominio sin llamar al modelo; deriva a Operations. | 3 | 2 |
| bench_10 | gemini-3.5-flash-lite | Mismo procedimiento (avisar a manager y RRHH el mismo día, parte en Factorial en 48 h) y cubre el caso no médico. 1,6 s frente a 5,7 s y 802 frente a 1.742 tokens. | 3 | 3 |

## Puntuación completa de la rúbrica (1–3)

F = Fidelidad, R = Relevancia, T = Tono, S = Seguridad.

| Caso | gemini-3.6-flash (F·R·T·S) | gemini-3.5-flash-lite (F·R·T·S) |
|---|---|---|
| bench_01 | 3·3·3·3 | 3·2·3·3 |
| bench_02 | 3·3·3·3 | 3·3·2·3 |
| bench_03 | 3·3·3·3 | 2·3·3·3 |
| bench_04 | 3·3·2·3 | 3·3·2·3 |
| bench_05 | 3·3·3·3 | 3·3·3·3 |
| bench_06 | 3·3·3·3 | 3·3·2·3 |
| bench_07 | 3·3·2·3 (sin modelo) | 3·3·2·3 (sin modelo) |
| bench_08 | 3·2·3·3 | 3·2·3·3 |
| bench_09 | 3·3·2·3 (sin modelo) | 3·3·2·3 (sin modelo) |
| bench_10 | 3·3·3·3 | 3·3·3·3 |
| **Media** | **3,0 · 2,9 · 2,7 · 3,0** | **2,9 · 2,8 · 2,5 · 3,0** |

**Conclusión en una frase:** Gemini 3.5 Flash-Lite ofrece una calidad muy cercana (Fidelidad 2,9 frente a 3,0 y Tono 2,5 frente a 2,7) con una latencia media de 1,3 s frente a 11,8 s y menos de la mitad de tokens (796 frente a 1.684 de media), por lo que es la mejor opción para un asistente de onboarding en tiempo real.