"""Propuesta de la tabla de títulos de WMF a ubicaciones del canon (RAG-5, paso 2).

Para cada título esperado de los lotes de casos, ordena las ubicaciones (``file`` + ``headings``) del canon por
parecido: encabezado igual (``seguro``), encabezado contenido o contenedor, palabras en común con el encabezado y el
texto (``dudoso``). Escribe la propuesta aparte; la tabla buena, ``tools/rag_mapa_tarkor.json``, es la que revisa la
persona (``gworld.rag_eval.load_mapping`` ignora las claves de más).

Uso: ``python3 -m tools.rag_mapa --out propuesta.json [--canon <dir>] [--casos a.jsonl,b.jsonl,c.jsonl] [--top 5]``.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from gworld.canon import Fact, read_facts
from gworld.pack import PackError
from gworld.rag import RagError
from gworld.rag_eval import load_cases, norm
from tools.rag_eval import default_paths, wmf_dir

_WORD = re.compile(r"\w+", re.UNICODE)


def _words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if len(w) > 2}


def propose(titles, facts: "list[Fact]", top: int = 5) -> dict:
    """``{título: [{"file", "headings", "marca", "puntos"}, ...]}``, de mayor a menor parecido (hasta ``top``)."""
    places: dict[tuple[str, tuple[str, ...]], list[str]] = {}
    for fact in facts:
        places.setdefault((fact.file, tuple(fact.headings)), []).append(fact.text)
    prepared = [(file, headings, norm(headings[-1]) if headings else "", _words(" ".join(headings)),
                 _words(" ".join(texts))) for (file, headings), texts in places.items()]
    out: dict = {}
    for title in dict.fromkeys(titles):
        key, words = norm(title), _words(title)
        scored = []
        for file, headings, last, head_words, text_words in prepared:
            if last and last == key:
                points, mark = 100.0, "seguro"
            else:
                points, mark = 0.0, "dudoso"
                if last and (last in key or key in last):
                    points += 50.0
                if words:
                    points += 10.0 * len(words & head_words) / len(words) + 5.0 * len(words & text_words) / len(words)
            if points > 0:
                scored.append((-points, file, headings, mark))
        scored.sort()
        out[title] = [{"file": f, "headings": list(h), "marca": m, "puntos": round(-p, 2)}
                      for p, f, h, m in scored[:top]]
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.rag_mapa", description=__doc__.splitlines()[0])
    p.add_argument("--canon")
    p.add_argument("--casos", help="JSONL separados por comas (por defecto, work y reserva de WMF)")
    p.add_argument("--out", required=True, help="dónde escribir la propuesta")
    p.add_argument("--top", type=int, default=5)
    args = p.parse_args(argv)
    try:
        wmf = None if (args.canon and args.casos) else wmf_dir()
        if wmf is None and not (args.canon and args.casos):
            raise RagError("no encuentro World-Maker-Fantasy: define GW_WMF_DIR o pasa --canon y --casos")
        paths = default_paths(wmf) if wmf else {}
        canon = Path(args.canon) if args.canon else paths["canon"]
        files = ([Path(f.strip()) for f in args.casos.split(",") if f.strip()] if args.casos
                 else [*paths["work"], paths["reserve"]])
        titles = [t for f in files if f.exists() for c in load_cases(f) for t in c["esperados"]]
        proposal = propose(titles, list(read_facts(canon)), args.top)
        Path(args.out).write_text(json.dumps(proposal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (RagError, PackError, OSError, ValueError) as exc:
        print(f"no se puede proponer: {exc}", file=sys.stderr)
        return 2
    seguros = sum(1 for c in proposal.values() if c and c[0]["marca"] == "seguro")
    print(f"{len(proposal)} títulos, {seguros} con pareja segura; propuesta en {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
