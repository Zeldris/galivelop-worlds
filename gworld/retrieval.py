"""``index`` y ``retrieve`` sobre los contratos ``Store`` y ``Embedder`` (RAG-4; ADR 0006, invariantes 12 y 13).

- ``index`` rehace el índice entero y lo sustituye de golpe (``Store.replace``): un fallo en cualquier punto deja
  el índice anterior intacto. Lee el meta del ``Embedder`` antes y después de embeber; si cambió, no toca el índice.
- ``retrieve`` valida la consulta, ``k`` y el meta del índice **antes** de embeber, para no gastar GPU en una
  consulta que va a fallar. Queda la ventana de un ``ollama pull`` entre la lectura del meta y el ``embed``.

Solo stdlib.
"""

from typing import Iterable

from gworld.canon import Fact
from gworld.chunks import chunk_facts
from gworld.rag import Embedder, EmptyIndexError, Hit, IndexMismatchError, RagError, Store, StoreError


def _positive_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def index(facts: Iterable[Fact], store: Store, embedder: Embedder, *, batch_size: int = 32,
          max_words: int = 200) -> int:
    """Indexa ``facts`` sustituyendo el índice entero; devuelve el número de fragmentos."""
    if not _positive_int(batch_size):
        raise RagError(f"batch_size tiene que ser un entero mayor que 0, no {batch_size!r}")
    chunks = chunk_facts(facts, max_words)
    before = embedder.meta
    vectors = []
    for i in range(0, len(chunks), batch_size):
        vectors.extend(embedder.embed_checked([c.text for c in chunks[i:i + batch_size]]))
    if embedder.meta != before:
        raise IndexMismatchError("el modelo cambió mientras se indexaba: vuelve a indexar")
    store.replace(before, chunks, vectors)
    return len(chunks)


def retrieve(query: str, k: int, store: Store, embedder: Embedder) -> list[Hit]:
    """Los ``k`` fragmentos más cercanos a ``query``, con su ``fact_id``."""
    if not isinstance(query, str) or not query.strip():
        raise RagError("la consulta tiene que ser un texto no vacío")
    if not _positive_int(k):
        raise StoreError(f"k tiene que ser un entero mayor que 0, no {k!r}")
    if store.meta() is None:
        raise EmptyIndexError("el índice está vacío: indexa el canon con index()")
    meta = embedder.meta
    store.check_meta(meta)
    (vector,) = embedder.embed_checked([query])
    return store.search(meta, vector, k)
