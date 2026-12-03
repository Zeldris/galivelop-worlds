"""Orden de ``gworld.rag_eval`` (RAG-5): mide el acierto de ``retrieve`` con los casos de WMF.

Uso: ``python3 -m tools.rag_eval [--canon <dir>] [--casos a.jsonl,b.jsonl] [--reserva <jsonl>] [--mapa <json>]
[--k 4] [--db <sqlite>] [--json <carpeta>]``. Por defecto lee WMF (``GW_WMF_DIR`` o ``../World-Maker-Fantasy``) en solo
lectura; indexa con ``OllamaEmbedder`` y ``SqliteStore`` y escribe, con ``--json``, ``rag-eval-work.json`` y
``rag-eval-reserve.json`` (la forma de ``npm run rag-eval -- --json``, para ``gve record``).

Sale con 0, con 1 si un caso con ``debe_pasar`` queda fuera del top k y con 2 si no puede evaluar.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from gworld.canon import read_facts
from gworld.pack import PackError
from gworld.rag import RagError
from gworld.rag_eval import evaluate, load_cases, load_mapping, resolve
from gworld.retrieval import index

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MAPPING = ROOT / "tools" / "rag_mapa_tarkor.json"


def wmf_dir() -> "Path | None":
    """``GW_WMF_DIR`` o ``../World-Maker-Fantasy`` junto al repo; ``None`` si la carpeta no existe."""
    base = Path(os.environ.get("GW_WMF_DIR") or ROOT.parent / "World-Maker-Fantasy")
    return base if base.is_dir() else None


def default_paths(wmf: Path) -> dict:
    ia = wmf / "backend" / "ia"
    return {"canon": wmf / "docs" / "rpgtarkor", "work": [ia / "rag-casos.jsonl", ia / "rag-casos-b.jsonl"],
            "reserve": ia / "rag-casos-reserva.jsonl"}


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python3 -m tools.rag_eval", description=__doc__.splitlines()[0])
    p.add_argument("--canon", help="carpeta del canon (por defecto, docs/rpgtarkor de WMF)")
    p.add_argument("--casos", help="JSONL del lote work, separados por comas (por defecto, los de WMF)")
    p.add_argument("--reserva", help="JSONL del lote de reserva (por defecto, el de WMF)")
    p.add_argument("--mapa", default=str(DEFAULT_MAPPING), help="tabla de títulos a ubicaciones del canon")
    p.add_argument("--k", type=int, default=4)
    p.add_argument("--db", default=":memory:", help="base SQLite del índice (por defecto, en memoria)")
    p.add_argument("--json", dest="out", help="carpeta donde escribir un JSON por lote")
    return p


def _inputs(args) -> tuple[Path, list[Path], "Path | None"]:
    needs_wmf = not (args.canon and args.casos and args.reserva)
    wmf = wmf_dir() if needs_wmf else None
    if needs_wmf and wmf is None:
        raise RagError("no encuentro World-Maker-Fantasy: define GW_WMF_DIR o pasa --canon, --casos y --reserva")
    paths = default_paths(wmf) if wmf else {}
    canon = Path(args.canon) if args.canon else paths["canon"]
    if args.casos:
        work = [Path(p.strip()) for p in args.casos.split(",") if p.strip()]
    else:  # como WMF: el segundo lote por defecto solo si existe
        work = [p for i, p in enumerate(paths["work"]) if i == 0 or p.exists()]
    reserve = Path(args.reserva) if args.reserva else paths.get("reserve")
    return canon, work, reserve


def run(args, embedder, store) -> int:
    if args.k < 1:
        raise RagError(f"--k tiene que ser un entero mayor que 0, no {args.k}")
    canon, work_files, reserve_file = _inputs(args)
    if not canon.is_dir():
        raise RagError(f"no existe la carpeta del canon {canon}")
    mapping = load_mapping(args.mapa)
    batches = {"work": [c for f in work_files for c in load_cases(f)],
               "reserve": load_cases(reserve_file) if reserve_file else []}
    facts = read_facts(canon)
    resolve(mapping, facts)  # una tabla desfasada falla antes de gastar GPU en indexar
    index(facts, store, embedder)
    failed = False
    for name, cases in batches.items():
        if not cases:
            if args.out:  # sin casos no hay salida nueva: la de una pasada anterior engañaría
                (Path(args.out) / f"rag-eval-{name}.json").unlink(missing_ok=True)
            continue
        out = evaluate(cases, mapping, facts, store, embedder, k=args.k)
        summary = out["resumen"]
        print(f"{name}: n={summary['n']} recall@{args.k}={summary['recall']:.3f} mrr={summary['mrr']:.3f} "
              f"sin pareja={len(summary['sin_pareja'])}")
        for case_id in summary["fallan_obligatorios"]:
            why = "no tiene pareja en la tabla" if case_id in summary["sin_pareja"] else f"no sale en el top {args.k}"
            print(f"  debe pasar y {why}: {case_id}")
        failed = failed or bool(summary["fallan_obligatorios"])
        if args.out:
            folder = Path(args.out)
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"rag-eval-{name}.json").write_text(
                json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if failed else 0


def main(argv=None, *, embedder=None, store=None) -> int:
    """``embedder`` y ``store`` se inyectan en los tests; sin ellos, ``OllamaEmbedder`` y ``SqliteStore``."""
    args = parser().parse_args(argv)
    try:
        if embedder is None:
            from gworld.ollama import OllamaEmbedder
            embedder = OllamaEmbedder()
        if store is None:
            from gworld.sqlite_store import SqliteStore
            store = SqliteStore(args.db)
        return run(args, embedder, store)
    except (RagError, PackError, OSError, ValueError) as exc:
        print(f"no se puede evaluar: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
