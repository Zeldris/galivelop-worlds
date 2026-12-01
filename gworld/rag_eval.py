"""Medida del acierto de ``retrieve`` con los casos de WMF (RAG-5; ADR 0006, invariantes 12 y 13).

WMF puntúa por títulos de ``loreChunks.ts``; el canon de gworld son hechos (``Fact``). Una tabla empareja cada
título esperado con **ubicaciones** del canon (``file`` + ``headings``), no con ``fact_id`` (el id lleva la huella del
texto y cambia con cualquier edición). Al evaluar, las ubicaciones se resuelven a ``fact_id``; una que ya no existe es
un error (la tabla está desfasada), no un fallo silencioso.

La salida tiene la forma de ``npm run rag-eval -- --json`` de WMF (la lee ``gve.evidence.read_rag_eval``): ``config``,
``casos`` y, aparte, ``resumen``. El ``titulo`` de cada devuelto es el título de WMF con que empareja su hecho (el del
caso si casa con uno de sus esperados, para que el GVE saque el mismo puesto), y si no, su último encabezado.

Solo stdlib.
"""

import json
from pathlib import Path
from typing import Iterable, Sequence

from gworld.canon import Fact
from gworld.rag import Embedder, RagError, Store
from gworld.retrieval import retrieve

Mapping = dict  # título normalizado -> list[(file, headings) o (file, headings, trozo)]


def norm(title: str) -> str:
    """Como ``norm`` de ``ragEval.ts``: ``trim`` y minúsculas."""
    return title.strip().lower()


def _squash(text: str) -> str:
    """Texto sin diferencias de espacios ni de mayúsculas, para buscar un «trozo»."""
    return " ".join(text.split()).lower()


def load_cases(path: "str | Path") -> list[dict]:
    """Casos de un JSONL de WMF. Una línea mala da ``RagError`` con el archivo y el número de línea."""
    path = Path(path)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise RagError(f"no se puede leer el archivo de casos {path}: {exc}") from exc
    cases: list[dict] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        where = f"{path}:{number}"
        try:
            case = json.loads(line)
        except ValueError as exc:
            raise RagError(f"{where}: no es JSON: {exc}") from exc
        if not isinstance(case, dict):
            raise RagError(f"{where}: el caso tiene que ser un objeto")
        for key in ("id", "pregunta"):
            if not isinstance(case.get(key), str) or not case[key].strip():
                raise RagError(f"{where}: «{key}» tiene que ser un texto no vacío")
        expected = case.get("esperados")
        if (not isinstance(expected, list) or not expected
                or not all(isinstance(t, str) and t.strip() for t in expected)):
            raise RagError(f"{where}: «esperados» tiene que ser una lista no vacía de textos")
        case = {**case, "debe_pasar": case.get("debe_pasar", False)}  # como WMF: si falta, false
        if not isinstance(case["debe_pasar"], bool):
            raise RagError(f"{where}: «debe_pasar» tiene que ser true o false")
        region = case.get("region")
        if region is not None and not isinstance(region, str):
            raise RagError(f"{where}: «region» tiene que ser un texto")
        cases.append(case)
    return cases


def load_mapping(path: "str | Path") -> Mapping:
    """Tabla ``{"<título de WMF>": [{"file": …, "headings": [...]}, ...]}``; las claves, con ``strip().lower()``.
    Una ubicación puede llevar ``"trozo"`` (RAG-5, Q-60): un fragmento literal del texto del hecho; con él, un
    devuelto solo acierta si su texto lo contiene (para los hechos que comparten varios títulos y se trocean en
    muchos fragmentos). Se ignoran las demás claves de más (p. ej. las marcas de la propuesta de ``tools/rag_mapa.py``)."""
    path = Path(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise RagError(f"no se puede leer la tabla {path}: {exc}") from exc
    except ValueError as exc:
        raise RagError(f"la tabla {path} no es JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise RagError(f"la tabla {path} tiene que ser un objeto de título a ubicaciones")
    mapping: Mapping = {}
    for title, locators in raw.items():
        if not isinstance(locators, list):
            raise RagError(f"la tabla {path}: «{title}» tiene que ser una lista de ubicaciones")
        out = []
        for loc in locators:
            if (not isinstance(loc, dict) or not isinstance(loc.get("file"), str)
                    or not isinstance(loc.get("headings"), list)
                    or not all(isinstance(h, str) for h in loc["headings"])):
                raise RagError(f"la tabla {path}: una ubicación de «{title}» necesita «file» y «headings» (textos)")
            piece = loc.get("trozo")
            if piece is None:
                out.append((loc["file"], tuple(loc["headings"])))
            elif isinstance(piece, str) and piece.strip():
                out.append((loc["file"], tuple(loc["headings"]), piece))
            else:
                raise RagError(f"la tabla {path}: el «trozo» de una ubicación de «{title}» tiene que ser un texto no vacío")
        mapping.setdefault(norm(title), []).extend(out)
    return mapping


def resolve(mapping: Mapping, facts: Iterable[Fact]) -> dict[str, set[str]]:
    """Título -> ``fact_id``s. Una ubicación sin hecho, o con un «trozo» que ya no está en su texto, es
    ``RagError`` (la tabla está desfasada)."""
    by_place: dict[tuple[str, tuple[str, ...]], list[Fact]] = {}
    for fact in facts:
        by_place.setdefault((fact.file, tuple(fact.headings)), []).append(fact)
    resolved: dict[str, set[str]] = {}
    for title, locators in mapping.items():
        ids = resolved.setdefault(title, set())
        for file, headings, *piece in locators:
            found = by_place.get((file, tuple(headings)))
            if not found:
                raise RagError(f"la tabla está desfasada: «{title}» apunta a {file} > {' > '.join(headings)}, "
                               "que ya no está en el canon")
            if piece and not any(_squash(piece[0]) in _squash(f.text) for f in found):
                raise RagError(f"la tabla está desfasada: el trozo de «{title}» en {file} > {' > '.join(headings)} "
                               "ya no está en el texto del hecho")
            ids |= {f.id for f in found}
    return resolved


def pieces(mapping: Mapping, facts: Iterable[Fact]) -> dict[str, dict[str, "tuple[str, ...] | None"]]:
    """Título -> ``fact_id`` -> trozos que acotan el acierto (``None``: vale cualquier fragmento del hecho).
    Si el título apunta al hecho por varias ubicaciones y una no lleva trozo, vale cualquier fragmento."""
    by_place: dict[tuple[str, tuple[str, ...]], list[str]] = {}
    for fact in facts:
        by_place.setdefault((fact.file, tuple(fact.headings)), []).append(fact.id)
    out: dict[str, dict[str, "tuple[str, ...] | None"]] = {}
    for title, locators in mapping.items():
        slot = out.setdefault(title, {})
        for file, headings, *piece in locators:
            for fact_id in by_place.get((file, tuple(headings)), ()):
                if not piece:
                    slot[fact_id] = None
                elif slot.get(fact_id, ()) is not None:
                    slot[fact_id] = tuple(slot.get(fact_id, ())) + (_squash(piece[0]),)
    return out


def _accepts(slot: "dict[str, tuple[str, ...] | None]", fact_id: str, text: str) -> bool:
    if fact_id not in slot:
        return False
    needed = slot[fact_id]
    return needed is None or any(piece in _squash(text) for piece in needed)


def _query(case: dict) -> str:
    region = case.get("region")
    return f"{case['pregunta']} — {region}" if region else case["pregunta"]


def evaluate(cases: Sequence[dict], mapping: Mapping, facts: Sequence[Fact], store: Store, embedder: Embedder, *,
             k: int = 4, max_words: int = 200) -> dict:
    """Evalúa ``cases`` sobre un ``store`` ya indexado con ``facts`` (``gworld.retrieval.index``)."""
    facts = tuple(facts)
    resolved = resolve(mapping, facts)
    narrowed = pieces(mapping, facts)
    last_heading = {f.id: (f.headings[-1] if f.headings else f.file) for f in facts}
    file_of = {f.id: f.file for f in facts}
    fact_titles: dict[str, list[str]] = {}  # fact_id -> títulos de la tabla (normalizados) que lo cubren
    for title, ids in resolved.items():
        for fact_id in ids:
            fact_titles.setdefault(fact_id, []).append(title)
    raw_titles = {norm(t): t for case in cases for t in case["esperados"]}

    results: list[dict] = []
    no_match: list[str] = []
    must_pass = {case["id"]: case["debe_pasar"] for case in cases}
    for case in cases:
        wanted: set[str] = set()
        for title in case["esperados"]:
            wanted |= resolved.get(norm(title), set())
        if not wanted:
            no_match.append(case["id"])
            continue
        expected_norms = {norm(t) for t in case["esperados"]}
        hits = retrieve(_query(case), k, store, embedder)
        returned, rank = [], None
        for position, hit in enumerate(hits, start=1):
            fact_id = hit.chunk.fact_id
            title = None
            for expected in case["esperados"]:
                if _accepts(narrowed.get(norm(expected), {}), fact_id, hit.chunk.text):
                    title = expected
                    break
            matched = title is not None
            if title is None:
                mapped = sorted(fact_titles.get(fact_id, ()))
                title = raw_titles.get(mapped[0], mapped[0]) if mapped else last_heading.get(fact_id, fact_id)
                if norm(title) in expected_norms:  # no casa por la tabla: que el GVE tampoco lo cuente por título
                    title = f"{title} ({file_of.get(fact_id, fact_id)})"
            returned.append({"titulo": title, "distancia": round(1 - hit.score, 6), "fact_id": fact_id})
            if rank is None and matched:
                rank = position
        results.append({
            "id": case["id"], "idioma": case.get("lang"), "par": case.get("pair_id"), "origen": case.get("origen"),
            "causa": case.get("causa"), "debe_pasar": case["debe_pasar"], "pregunta": case["pregunta"],
            "esperados": list(case["esperados"]), "devueltos": returned, "puesto": rank, "pasa": rank is not None,
        })

    n = len(results)
    recall = sum(1 for r in results if r["puesto"] is not None) / n if n else 0.0
    mrr = sum(1 / r["puesto"] for r in results if r["puesto"] is not None) / n if n else 0.0
    return {
        "config": {"modelo": embedder.model, "digest": embedder.version, "topK": k, "trozo": max_words,
                   "solapamiento": 0, "prefijo_consulta": "", "prefijo_documento": "", "texto_embebido": "texto",
                   "forma_consulta": "accion+region"},
        "casos": results,
        "resumen": {"k": k, "n": n, "recall": recall, "mrr": mrr,
                    "fallan_obligatorios": [r["id"] for r in results if r["debe_pasar"] and r["puesto"] is None]
                                           + [i for i in no_match if must_pass[i]],  # sin pareja no es un pase
                    "sin_pareja": no_match},
    }
