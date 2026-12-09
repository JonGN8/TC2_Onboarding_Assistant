"""Carga y selección de contexto (dueño: A)."""

import json
import re
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", (texto or "").lower())
    sin_marcas = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9\s_]+", " ", sin_marcas)


def _tokens(texto: str) -> set[str]:
    stop = {
        "de", "la", "el", "en", "y", "a", "los", "las", "un", "una", "unos", "unas",
        "por", "para", "con", "que", "es", "son", "del", "al", "se", "su", "sus",
        "me", "mi", "tu", "te", "o", "u", "si", "no", "como", "cual", "cuales",
        "donde", "cuando", "hoy", "dia", "dias", "tengo", "puedo", "hacer", "hay",
    }
    return {t for t in _normalizar(texto).split() if len(t) > 1 and t not in stop}


def _puntuar_doc(doc: dict, tokens_consulta: set[str], depto_emp: str, dia: int) -> int:
    puntaje = 0
    depto_doc = _normalizar(str(doc.get("departamento", ""))).strip()
    tags_doc = {_normalizar(str(t)).strip() for t in doc.get("tags", []) if str(t).strip()}
    titulo_norm = _normalizar(str(doc.get("titulo", "")))
    cuerpo_norm = _normalizar(str(doc.get("cuerpo", "")))
    texto_completo = f"{titulo_norm} {cuerpo_norm} {' '.join(tags_doc)}"

    if depto_doc in {"", "general", "all", "todos", depto_emp}:
        puntaje += 2
    elif depto_emp and depto_doc != depto_emp:
        puntaje -= 1

    for tok in tokens_consulta:
        if tok in tags_doc:
            puntaje += 5
        if tok in titulo_norm:
            puntaje += 3
        if tok in texto_completo:
            puntaje += 1

    if dia <= 2 and any(k in texto_completo for k in ("bienvenida", "slack", "acceso", "portatil", "equipo", "dia 1", "dia 2")):
        puntaje += 2

    if "checklist" in tokens_consulta and any(k in texto_completo for k in ("checklist", "dia", "primeros", "onboarding")):
        puntaje += 3

    return puntaje


def _puntuar_faq(faq_item: dict, tokens_consulta: set[str], docs_ids_top: set[str]) -> int:
    puntaje = 0
    tags_faq = {_normalizar(str(t)).strip() for t in faq_item.get("tags", []) if str(t).strip()}
    preg_norm = _normalizar(str(faq_item.get("pregunta", "")))
    resp_norm = _normalizar(str(faq_item.get("respuesta_corta", "")))
    doc_id = str(faq_item.get("doc_id", "")).strip()

    if doc_id and doc_id in docs_ids_top:
        puntaje += 3

    for tok in tokens_consulta:
        if tok in tags_faq:
            puntaje += 5
        if tok in preg_norm:
            puntaje += 3
        if tok in resp_norm:
            puntaje += 1

    return puntaje


def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día."""
    depto_emp = _normalizar(str((empleado or {}).get("departamento", ""))).strip()
    tokens_consulta = _tokens(consulta)

    docs_raw = cargar_docs()
    puntuados_docs = sorted(
        docs_raw,
        key=lambda d: _puntuar_doc(d, tokens_consulta, depto_emp, dia),
        reverse=True,
    )
    docs_sel = []
    for d in puntuados_docs[:MAX_DOCS]:
        copia = dict(d)
        copia.setdefault("contenido", d.get("cuerpo", ""))
        docs_sel.append(copia)

    docs_ids_top = {str(d.get("id", "")).strip() for d in docs_sel if d.get("id")}

    faq_raw = cargar_faq()
    puntuados_faq = sorted(
        faq_raw,
        key=lambda f: _puntuar_faq(f, tokens_consulta, docs_ids_top),
        reverse=True,
    )
    faq_sel = []
    for f in puntuados_faq[:MAX_FAQ]:
        copia = dict(f)
        copia.setdefault("respuesta", f.get("respuesta_corta", ""))
        faq_sel.append(copia)

    return docs_sel, faq_sel