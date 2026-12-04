"""Medida del acierto de ``retrieve`` con los casos de WMF (RAG-5; ADR 0006, invariantes 12 y 13).

WMF puntúa por títulos de ``loreChunks.ts``; el canon de gworld son hechos (``Fact``). Una tabla empareja cada
título esperado con **ubicaciones** del canon (``file`` + ``headings``), no con ``fact_id`` (el id lleva la huella del
texto y cambia con cualquier edición). Al evaluar, las ubicaciones se resuelven a ``fact_id``; una que ya no existe es
un error (la tabla está desfasada), no un fallo silencioso.

Una ubicación puede llevar ``trozo``, un fragmento literal del texto del hecho (Q-60): con él, un devuelto de ese hecho
solo acierta si su texto lo contiene (se compara con los espacios colapsados). Sirve para los hechos grandes que
comparten varios títulos y se trocean en muchos fragmentos. Un trozo que no está en ningún fragmento del hecho
(ni al trocear con ``max_words``) es también tabla desfasada.

La salida tiene la forma de ``npm run rag-eval -- --json`` de WMF (la lee ``gve.evidence.read_rag_eval``): ``config``,
``casos`` y, aparte, ``resumen``. El ``titulo`` de cada devuelto es el título de WMF con que empareja su hecho (el del
caso si casa con uno de sus esperados, para que el GVE saque el mismo puesto), y si no, su último encabezado.

Solo stdlib.
"""

import json
import re
from pathlib import Path
from typing import Iterable, Sequence

from gworld.canon import Fact
from gworld.chunks import chunk_facts
from gworld.rag import Embedder, RagError, Store
from gworld.retrieval import retrieve

Mapping = dict  # título normalizado -> list[(file, headings)] o list[(file, headings, trozo | None)]
_SPACE = re.compile(r"\s+")


def _flat(text: str) -> str:
    return _SPACE.sub(" ", text).strip()


def norm(title: str) -> str:
    """Como ``norm`` de ``ragEval.ts``: ``trim`` y minúsculas."""
    return title.strip().lower()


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
    """Tabla ``{"<título de WMF>": [{"file": …, "headings": [...], "trozo"?: …}, ...]}``; las claves, con
    ``strip().lower()``. Se ignoran las claves de más de cada ubicación (p. ej. las marcas de la propuesta de
    ``tools/rag_mapa.py``)."""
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
            if piece is not None and (not isinstance(piece, str) or not _flat(piece)):
                raise RagError(f"la tabla {path}: el «trozo» de una ubicación de «{title}» tiene que ser un texto no vacío")
            out.append((loc["file"], tuple(loc["headings"]), _flat(piece) if piece is not None else None))
        mapping.setdefault(norm(title), []).extend(out)
    return mapping


def _targets(mapping: Mapping, facts: Sequence[Fact], max_words: int) -> dict[str, list[tuple[set[str], "str | None"]]]:
    """Título -> ``[(fact_ids, trozo)]``. Una ubicación sin hecho, o un trozo que no está en ningún fragmento de sus
    hechos al trocear con ``max_words``, es ``RagError`` (la tabla está desfasada)."""
    by_place: dict[tuple[str, tuple[str, ...]], set[str]] = {}
    for fact in facts:
        by_place.setdefault((fact.file, tuple(fact.headings)), set()).add(fact.id)
    texts: "dict[str, list[str]] | None" = None
    targets: dict[str, list[tuple[set[str], "str | None"]]] = {}
    for title, locators in mapping.items():
        out = targets.setdefault(title, [])
        for loc in locators:
            file, headings = loc[0], loc[1]
            piece = _flat(loc[2]) if len(loc) > 2 and loc[2] is not None else None
            where = f"{file} > {' > '.join(headings)}"
            found = by_place.get((file, tuple(headings)))
            if not found:
                raise RagError(f"la tabla está desfasada: «{title}» apunta a {where}, que ya no está en el canon")
            if piece is not None:
                if texts is None:
                    texts = {}
                    for chunk in chunk_facts(facts, max_words):
                        texts.setdefault(chunk.fact_id, []).append(_flat(chunk.text))
                if not any(piece in t for fact_id in found for t in texts.get(fact_id, ())):
                    raise RagError(f"la tabla está desfasada: el trozo «{piece}» de «{title}» no está en ningún "
                                   f"fragmento de {where} (troceado a {max_words} palabras)")
            out.append((set(found), piece))
    return targets


def resolve(mapping: Mapping, facts: Iterable[Fact], max_words: int = 200) -> dict[str, set[str]]:
    """Título -> ``fact_id``s. Una ubicación sin hecho (o con un trozo que ya no está) es ``RagError``."""
    return {title: set().union(*(ids for ids, _ in pairs)) if pairs else set()
            for title, pairs in _targets(mapping, tuple(facts), max_words).items()}


def _hits(targets: list, chunk) -> bool:
    return any(chunk.fact_id in ids and (piece is None or piece in _flat(chunk.text)) for ids, piece in targets)


def _query(case: dict) -> str:
    region = case.get("region")
    return f"{case['pregunta']} — {region}" if region else case["pregunta"]


def evaluate(cases: Sequence[dict], mapping: Mapping, facts: Sequence[Fact], store: Store, embedder: Embedder, *,
             k: int = 4, max_words: int = 200) -> dict:
    """Evalúa ``cases`` sobre un ``store`` ya indexado con ``facts`` (``gworld.retrieval.index``)."""
    facts = tuple(facts)
    targets = _targets(mapping, facts, max_words)
    last_heading = {f.id: (f.headings[-1] if f.headings else f.file) for f in facts}
    file_of = {f.id: f.file for f in facts}
    raw_titles = {norm(t): t for case in cases for t in case["esperados"]}
    all_titles = sorted(targets)

    results: list[dict] = []
    no_match: list[str] = []
    unpaired_required: list[str] = []
    for case in cases:
        if not any(targets.get(norm(t)) for t in case["esperados"]):
            no_match.append(case["id"])
            if case["debe_pasar"]:  # un obligatorio sin pareja no se puede medir: cuenta como fallo
                unpaired_required.append(case["id"])
            continue
        expected_norms = {norm(t) for t in case["esperados"]}
        hits = retrieve(_query(case), k, store, embedder)
        returned, rank = [], None
        for position, hit in enumerate(hits, start=1):
            fact_id = hit.chunk.fact_id
            title = next((e for e in case["esperados"] if _hits(targets.get(norm(e), ()), hit.chunk)), None)
            if title is None:
                mapped = [t for t in all_titles if _hits(targets[t], hit.chunk)]
                title = raw_titles.get(mapped[0], mapped[0]) if mapped else last_heading.get(fact_id, fact_id)
                if norm(title) in expected_norms:  # no casa por la tabla: que el GVE tampoco lo cuente por título
                    title = f"{title} ({file_of.get(fact_id, fact_id)})"
            elif rank is None:
                rank = position
            returned.append({"titulo": title, "distancia": round(1 - hit.score, 6), "fact_id": fact_id})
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
                    + unpaired_required,
                    "sin_pareja": no_match},
    }
