# Employee Onboarding Assistant · Team Challenge

> Renombrad este fichero a `README.md` y completad las partes entre `<...>`.

**Equipo:** <nombre 1>, <nombre 2>, <nombre 3>, <nombre 4>

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Reparto de funciones

| Persona | Rol | Módulos que lidera | Rol transversal | Revisa |
|---|---|---|---|---|
| <nombre> | A · Contexto y datos | `context.py`, `state.py`, `data/` | Repo, README, PR final | B |
| <nombre> | B · Asistente | `gemini_client.py`, `prompts.py`, `logic.py`, `main.py`, `config.py` | Calidad del código | C |
| <nombre> | C · Robustez | `validators.py`, `seguridad.py`, `data/casos_trampa.json` | Claves y `.env.example` | D |
| <nombre> | D · Benchmark | `benchmark.py`, `report.py`, `data/preguntas_benchmark.json`, `entregables/` | QA de reproducibilidad | A |

## Instalación

```bash
git clone <URL del repo>
cd <carpeta>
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

Modelos usados: `<modelo del chat>` y `<modelo alternativo>` (temperatura `<0.2>`).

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

## Política de escalado

<Cuándo deriva el asistente a People, a IT, al manager/buddy o a onboarding@bridgesa.example (Parte 1).>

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

<Cómo elegís los docs y FAQ de cada turno (filtro por departamento, keywords, día de onboarding), cuántos enviáis como máximo y cómo truncáis textos largos.>

## Robustez: vulnerable vs seguro

<Qué valida `validar()`, cómo decide `clasificar()` y qué pasa con cada uno de vuestros 5 casos trampa en modo vulnerable y en modo seguro.>

## Resultados del benchmark

<Modelos comparados, latencia y tokens medios (ver `output/`), modelo elegido y por qué. Enlace a `entregables/matriz_decision.md` y `entregables/recomendacion.md`.>
