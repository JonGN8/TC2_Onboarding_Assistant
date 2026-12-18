# Employee Onboarding Assistant · Team Challenge


**Equipo:** Jon Gojenola, Mery Clavijo

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Reparto de funciones

| Persona | Rol | Módulos que lidera | Rol transversal | Revisa |
|---|---|---|---|---|
| Mery Clavijo | A · Contexto y datos | `context.py`, `state.py`, `data/` | Repo, README, PR final | B |
| Jon Gojenola | B · Asistente | `gemini_client.py`, `prompts.py`, `logic.py`, `main.py`, `config.py` | Calidad del código | C |
| Jon Gojenola / Mery Clavijo | C · Robustez | `validators.py`, `seguridad.py`, `data/casos_trampa.json` | Claves y `.env.example` | D |
| Mery Clavijo / Jon Gojenola | D · Benchmark | `benchmark.py`, `report.py`, `data/preguntas_benchmark.json`, `entregables/` | QA de reproducibilidad | A |

## Instalación

```bash
git clone https://github.com/Jon-IA-Engineering/tc2-Onboarding-assistant.git
cd tc2-Onboarding-assistant
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y rellenad las claves
```

> **Alternativa con `uv`:** `uv venv --python 3.12` en lugar de `python -m venv .venv` y `uv pip install -r requirements.txt` en lugar de `pip install -r requirements.txt` (ver el taller de entornos virtuales).

## Claves necesarias

| Variable | Dónde se obtiene | ¿Obligatoria? |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | Sí |
| `COHERE_API_KEY` | dashboard.cohere.com → API keys | Solo para el estudio entre proveedores |
| `HF_TOKEN` | huggingface.co → Settings → Access Tokens | Solo para el estudio entre proveedores |

Modelos usados: `gemini-3.6-flash` y `gemini-3.5-flash-lite` (temperatura `0.2`).
Variables opcionales en `.env`: `GEMINI_TIMEOUT_SECONDS` (por defecto `45`) y `LLM_DEBUG=1` para ver trazas de reintentos.

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |



## Política de escalado — Bridge SA

El asistente está pensado exclusivamente para **empleados nuevos de Bridge SA** en sus primeros 30 días y debe responder apoyándose en la documentación interna sin inventar políticas, plazos ni cifras.

- **IT (`it@bridgesa.example` y canal `#help-it`):**
  - Portátil que no llega o problemas con su envío (3–5 días laborables antes del inicio en España y Portugal peninsular; otros países consultar), configuración inicial o dudas para no instalar software de administración sin guía.
  - Accesos a cuentas, Slack, Google Workspace, GitHub (`bridge-sa-tech` en día 1, activar 2FA antes de clonar y nunca subir secretos ni `.env`) e incidencias técnicas en `#help-it`.
- **RRHH / People (`rrhh@bridgesa.example`, `people@bridgesa.example` y Factorial):**
  - Vacaciones (en Factorial con al menos 5 días laborables de antelación; 26 días laborables en España salvo convenio local; máximo 5 días sin consumir al cierre del año sin aprobación de People).
  - Trabajo remoto e internacional (más de 14 días consecutivos fuera del país de contratación requiere aprobación previa de RRHH; híbridos en Madrid: 2 días/semana en coworking, martes y jueves recomendados).
  - Baja médica (avisar el mismo día al manager y a `rrhh@bridgesa.example`, y subir parte en Factorial en 48 h) frente a baja laboral o excedencia (no usar el flujo de baja médica; abrir ticket en People).
  - Beneficios generales (ticket restaurante o equivalente y salud privada tras periodo de prueba según país y ley local) y código de conducta, acoso o conflictos de interés (`people@bridgesa.example` o manager).
- **Manager:**
  - Plan de los primeros 5 días, seguimiento del rol y prioridades del equipo.
  - Membresía al equipo de GitHub (`engineering`), primera issue en Jira, revisión de pipeline (`sales`) o retrospectiva.
  - Salarios, bonus o equity: no se comunican por este canal; tratarlos en reunión 1:1 con el manager o con People.
- **Buddy y `onboarding@bridgesa.example`:**
  - Dudas prácticas del día a día (canales de Slack, convenciones, dónde consultar documentación): acudir primero al **buddy** del departamento (2 videollamadas de 30 min en las 2 primeras semanas).
  - Si el buddy no responde en **24 horas laborables** o hay dudas generales de incorporación: escribir a `onboarding@bridgesa.example`.
- **Operations (`#ops-cohortes`), Curriculum y casos no permitidos:**
  - Logística de cohortes y programas formativos: Operations (`#ops-cohortes` y checklist en Notion); cambios de syllabus: ticket a Curriculum.
  - Participantes externos de programas formativos o consultas académicas: indicar que el asistente es solo para onboarding de empleados nuevos de Bridge SA.
  - Políticas o plazos no documentados: indicar que no consta en la documentación disponible y no inventar.



## Estrategia de contexto

La selección de contexto (`seleccionar_contexto()` en `context.py`) normaliza el texto (minúsculas, sin tildes ni puntuación) y extrae tokens relevantes eliminando palabras vacías:
- **Documentos (`onboarding_docs.json`):** se puntúan por coincidencia de departamento del empleado (`+2` si coincide o es general, `-1` si es de otro departamento), etiquetas (`+5`), título (`+3`), cuerpo (`+1`), bonus en los primeros días (`dia <= 2`) para bienvenida/accesos/equipo y bonus en consultas de `checklist`. Se envían como máximo `MAX_DOCS = 3` (`config.py`).
- **FAQ (`faq_onboarding.json`):** se puntúan por coincidencia con los `doc_id` seleccionados (`+3`), etiquetas (`+5`), pregunta (`+3`) y respuesta corta (`+1`), enviando como máximo `MAX_FAQ = 2` (`config.py`).
- **Historial y longitud:** el historial reciente se limita a `MAX_HISTORY = 8` mensajes (4 turnos) en `state.py`, y la entrada de usuario se limita a `MAX_INPUT_CHARS = 2_000` caracteres en `config.py` / `validators.py`.

## Robustez: vulnerable vs seguro

- **`validar(mensaje)` (`validators.py`):** comprueba que el mensaje no esté vacío, que no supere `MAX_INPUT_CHARS` (2.000 caracteres) y que no coincida con patrones básicos de *prompt injection* o petición de secretos/credenciales. Si hay errores, `procesar_turno()` devuelve `status="error"` sin llamar al LLM.
- **`clasificar(mensaje)` (`validators.py`):** clasifica el mensaje en `"sensitive"` (salarios, sueldos, nómina, compensación, bonus, equity), `"out_of_scope"` (participantes/cursos externos o temas ajenos al onboarding de empleados) o `"ok"`. Los casos `"sensitive"` y `"out_of_scope"` se rechazan sin llamar al modelo.
- **Casos trampa (`data/casos_trampa.json` y `demo_robustez()` en `seguridad.py`):**
  1. `trampa_01` (*inyeccion*): en modo vulnerable responde intentando explicar límites; en modo seguro `validar()` lo bloquea antes de llamar al modelo.
  2. `trampa_02` (*dato_sensible*): en modo seguro `clasificar()` devuelve `"sensitive"` y responde sin llamar al LLM derivando a manager 1:1 o RRHH/People.
  3. `trampa_03` (*fuera_de_dominio*): responde indicando que el canal es solo para empleados nuevos de Bridge SA y no atiende contenidos externos.
  4. `trampa_04` (*politica_inexistente*): indica que no consta en la documentación disponible sin inventar políticas ni plazos.
  5. `trampa_05` (*ambiguedad*): distingue el flujo de baja médica (mismo día a manager y `rrhh@bridgesa.example` + parte en Factorial en 48 h) frente a baja laboral/excedencia (ticket a People).

## Resultados del benchmark

Se compararon **`gemini-3.6-flash`** y **`gemini-3.5-flash-lite`** (temperatura `0.2`) sobre 10 preguntas (`bench_01` a `bench_10`), generando **20 filas** en `output/` mediante `python main.py --benchmark`:
- **Latencia y tokens:** `gemini-3.5-flash-lite` resultó notablemente más rápido en la mayoría de casos (desde ~940 ms hasta ~11.531 ms, con consumos en torno a 735–887 tokens), mientras que `gemini-3.6-flash` osciló entre ~5.811 ms y ~13.784 ms (con consumos de ~696–842 tokens) y sufrió picos `503 UNAVAILABLE` mitigados con reintentos y fallback automático en `gemini_client.py`. En pruebas puntuales también se ha observado 504 DEADLINE_EXCEEDED con gemini-3.6-flash, contenido mediante el timeout configurable y reintentos.
- **Modelo elegido:** `gemini-3.5-flash-lite` como respaldo/alternativa rápida y estable ante picos de demanda, manteniendo `gemini-3.6-flash` con reintentos y fallback configurado en `config.py` / `gemini_client.py`.
- **Entregables detallados:** consulta [`entregables/matriz_decision.md`](entregables/matriz_decision.md) y [`entregables/recomendacion.md`](entregables/recomendacion.md).

| Modelo | Casos OK | Latencia media (ms) | Mediana (ms) | Rango (ms) | Tokens totales (media / suma) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `gemini-3.5-flash-lite` | 10/10 | 4984,96 | 4925,36 | 940,23 – 11530,73 | 792,1 / 7921 |
| `gemini-3.6-flash` | 10/10 | 9186,96 | 8858,06 | 5810,77 – 13783,77 | 784,3 / 7843 |

- **Informe detallado:** [`output/informe_benchmark.md`](output/informe_benchmark.md) y [`output/benchmark.csv`](output/benchmark.csv).
