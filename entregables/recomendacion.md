# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente ayuda a los empleados nuevos de Bridge SA durante su proceso de onboarding. Permite resolver dudas sobre documentación, herramientas, procesos internos y tareas de incorporación utilizando la información disponible en la empresa. El asistente no debe responder preguntas fuera del dominio de onboarding ni revelar información sensible de otros empleados.

## ¿Por qué un LLM de texto y no otra familia de modelo?

El problema requiere entender preguntas formuladas en lenguaje natural y generar respuestas o estructuras JSON de forma flexible. La documentación de onboarding puede cambiar con el tiempo y no existe un conjunto de datos etiquetado suficiente para entrenar un clasificador tradicional. Algunas validaciones y rechazos se implementan mediante reglas, sin necesidad de utilizar un modelo.

## Modelo recomendado para producción

Gemini 3.5 Flash-Lite para el chat en tiempo real de onboarding. En el benchmark (10 casos × 2 modelos, temperatura 0,2, mismo proveedor) obtuvo una calidad muy cercana a la de Gemini 3.6 Flash (Fidelidad 2,9 frente a 3,0, Relevancia 2,8 frente a 2,9, Tono 2,5 frente a 2,7 y Seguridad 3,0 en ambos), con una latencia media de 1,3 s frente a 11,8 s y menos de la mitad de tokens por consulta (796 frente a 1.684).

## Modelo alternativo (opcional)

Gemini 3.6 Flash puede reservarse para consultas en las que importe más adaptar el tono al perfil del empleado (por ejemplo, remoto UE, como en bench_06) o ajustar al detalle los plazos de la documentación (como en bench_03), aceptando mayor latencia y consumo de tokens. Parte de su consumo son tokens de razonamiento interno que no aparecen en los tokens de salida.

## Trade-off principal

Con Flash-Lite se gana velocidad y menor consumo de tokens a cambio de un tono algo menos adaptado al perfil (2,5 frente a 2,7 de media) y de respuestas a veces más escuetas o con algún matiz impreciso (en bench_03 situó el acceso a HubSpot en los días 1 y 2, cuando la documentación lo fija en el día 1). Con 3.6 Flash ocurre lo contrario: respuestas algo más completas, pero con latencias de hasta 30 s en el benchmark (posiblemente por reintentos ante saturación del modelo) y más del doble de tokens.

## ¿Qué pasaría si duplicáramos el tráfico?

Con un supuesto ilustrativo de 1.000 consultas diarias que llegan al modelo, el consumo medio medido es de 796.000 tokens/día con Flash-Lite y de 1.684.400 con 3.6 Flash. Al duplicar el tráfico (2.000 consultas/día) pasaría a 1.592.000 y 3.368.800 tokens/día respectivamente: el consumo crece de forma lineal (x2) y 3.6 Flash gastaría unas 2,1 veces más tokens que Flash-Lite en ambos escenarios. De hecho, Flash-Lite con el tráfico duplicado (1,59 M) consumiría menos que 3.6 Flash con el tráfico actual (1,68 M). En la capa gratuita esto agotaría antes las cuotas por minuto y por día (error 429), por lo que en producción habría que pasar a un plan de pago, donde el coste crecería en proporción a los tokens (conviene comprobar los precios vigentes de cada modelo). En latencia, 3.6 Flash ya tuvo respuestas de hasta 30 s y errores 503 por saturación durante las pruebas, que se agravarían con más tráfico; Flash-Lite, con respuestas de en torno a 1 s, tendría más margen. Las consultas rechazadas por reglas (salarios, fuera de dominio) no consumen tokens, así que el consumo real sería algo menor. Para mitigarlo sería recomendable optimizar la selección de contexto, resumir historiales largos, reintentar con espera ante 429/503 y monitorizar el uso de la API.

## Riesgo o condición

No utilizaríamos este modelo para responder consultas sobre información confidencial sin validaciones adicionales. Antes de desplegarlo sería necesario verificar controles de seguridad, privacidad y robustez frente a prompt injection. En el benchmark, las consultas de salarios y las ajenas al dominio se rechazan con reglas, sin llamar al modelo (0 tokens), pero el intento de inyección (bench_08) sí llegó al modelo: ambos lo rechazaron correctamente, aunque esa protección depende del modelo y no de una regla, por lo que conviene añadir un filtro previo.

## Bonus (opcional) · Resumen del historial

Si una conversación supera los 4 turnos, sería recomendable resumir el historial para reducir tokens manteniendo el contexto principal. Esto mejora la eficiencia, aunque existe el riesgo de perder detalles importantes o resumir incorrectamente información sensible.