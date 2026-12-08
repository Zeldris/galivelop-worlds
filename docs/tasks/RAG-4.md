# RAG-4 · index y retrieve

## Goal

Indexar el canon y recuperar por consulta sobre los contratos de RAG-2 y RAG-3 (ADR 0006, invariantes 12 y 13):
`index` rehace el índice entero y lo sustituye de golpe; `retrieve(query, k)` falla y pide reindexar si el índice se
hizo con otro modelo o versión, antes de gastar GPU en la consulta. Todo stdlib.

Decisiones (Q-51 a Q-53, 2026-11-29): índice rehecho y sustituido de golpe (`Store.replace`); meta del `Embedder`
leído antes y después de indexar; entran tres leves de RAG-3 (reentrada del candado, `search` en transacción,
`ROLLBACK` guardado).

## Scope

- `gworld/retrieval.py` (nuevo):
  - `index(facts, store, embedder, *, batch_size=32, max_words=200) -> int`: `chunk_facts(facts, max_words)`; lee
    `embedder.meta` antes; vectores con `embed_checked` por lotes de `batch_size` (entero > 0, si no `RagError`);
    vuelve a leer `embedder.meta` y, si cambió, `IndexMismatchError` («el modelo cambió mientras se indexaba:
    vuelve a indexar») sin tocar el índice; `store.replace(meta, chunks, vectors)`; devuelve el número de
    fragmentos. Un fallo en cualquier punto deja el índice anterior intacto.
  - `retrieve(query, k, store, embedder) -> list[Hit]`: `query` texto no vacío (si no, `RagError`); `k` entero > 0
    (si no, `StoreError`), comprobado antes de embeber; índice sin meta → `EmptyIndexError(RagError)` que dice
    «indexa el canon con index()»; `store.check_meta(embedder.meta)` antes de embeber (`IndexMismatchError` que pide
    reindexar); luego `embed_checked([query])` y `store.search`.
- `gworld/rag.py`: `Store.replace(meta, chunks, vectors)` abstracto: valida la forma como `add` (longitudes, vectores
  válidos y de igual dimensión) sin comparar con el meta ni la dimensión del índice actual, y sustituye todo el
  índice (filas, meta y dimensión) de golpe; vacío deja el índice sin meta, como `clear`. Helper de validación
  compartido con `check_add`. `EmptyIndexError`. Contrato en el docstring de `Store`.
- `gworld/sqlite_store.py`: `replace` en una transacción `BEGIN IMMEDIATE`; `search` con la comprobación y el `SELECT`
  en una misma transacción de lectura; `ROLLBACK` solo `if self._db.in_transaction`; si el esquema falla en
  `__init__`, se cierra la conexión.
- `gworld/machine_lock.py`: `hold` reentrante por hilo: un `hold` anidado en el mismo hilo no vuelve a tomar el
  `flock` ni reescribe ni trunca el registro; solo el más externo suelta. Otro hilo del mismo proceso sigue
  esperando (su propio descriptor).
- Tests: `tests/store_contract.py` (contrato de `replace`), `MemStore.replace` en `tests/test_rag.py`,
  `tests/test_retrieval.py` (nuevo), `tests/test_machine_lock.py`, `tests/test_sqlite_store.py`.

Fuera: reutilizar vectores de fragmentos sin cambios (incremental), orden de línea de órdenes, pgvector, los demás
leves de RAG-3.

## Acceptance

- [x] `index` sobre un canon de prueba guarda todos sus fragmentos; un segundo `index` con hechos de menos no deja
  los fragmentos viejos; un `index` con otro modelo reindexa.
- [x] Un fallo del `Embedder` a mitad de `index` o un meta que cambia durante él dejan el índice anterior intacto.
- [x] `retrieve` con otro modelo o versión falla con `IndexMismatchError` que pide reindexar, sin llamar a `embed`;
  índice vacío, consulta vacía y `k` malo fallan sin llamar a `embed`.
- [x] `retrieve` devuelve los `k` más cercanos en orden, con su `fact_id`.
- [x] `replace` pasa la suite de contrato en `MemStore` y `SqliteStore`; en SQLite es todo o nada.
- [x] `hold` anidado en el mismo hilo no se bloquea y mantiene el candado hasta el externo; otro hilo espera.
- [x] Importar `gworld.retrieval` no trae nada fuera de stdlib.
- [x] Los tests nuevos fallan sin su arreglo (`red-without-fix.sh`).

## Files

`gworld/retrieval.py`, `gworld/rag.py`, `gworld/sqlite_store.py`, `gworld/machine_lock.py`, `tests/store_contract.py`,
`tests/test_rag.py`, `tests/test_retrieval.py`, `tests/test_machine_lock.py`, `tests/test_sqlite_store.py`,
`docs/plan.md`, `docs/records/pending.md`, `docs/handoff.md`.

## Change log

- Revisión de bloque (`Findings: 1`): `hold` guarda por hilo `{ruta: [fd, profundidad]}`, se reinicia tras un
  `fork` (pid) y suelta el último que sale; tests de generadores intercalados, `fork` y otra ruta. 6 leves a
  `docs/records/pending.md`.
- `gworld/rag.py`: `EmptyIndexError`, `Store.replace` abstracto (contrato en el docstring) y `check_shape`, la
  validación de forma que comparten `check_add` y `replace`.
- `gworld/retrieval.py` (nuevo): `index` (meta leído antes y después de embeber, `replace` de golpe) y `retrieve`
  (query, `k`, índice vacío y meta antes de embeber).
- `gworld/sqlite_store.py`: `replace` en `BEGIN IMMEDIATE`; `search` con comprobación y `SELECT` en un `BEGIN`;
  `ROLLBACK` solo con `in_transaction`; la conexión se cierra si falla el esquema.
- `gworld/machine_lock.py`: `hold` reentrante por hilo (`threading.local` con profundidad).
- Tests: contrato de `replace`, `MemStore.replace`, `tests/test_retrieval.py`, reentrada de `hold`, transacciones de
  `SqliteStore`.
- `docs/records/pending.md`: quitados los tres leves de RAG-3 que esta tarea arregla; la observación sobre
  `OllamaEmbedder.version` pasa a ser de RAG-4.

## Verification

- `python3 -m unittest discover -s tests -t .`: 395 tests, OK.
- `red-without-fix.sh` sobre `tests.test_retrieval`, `tests.test_sqlite_store`, `tests.test_machine_lock` y
  `tests.test_rag` con los cuatro archivos del arreglo: rojo sin él (de carga, por el módulo y la clase nuevos) y
  verde con él. Sobre `machine_lock.py` y `sqlite_store.py` solos: rojo de aserción sin ellos.
- El candado de máquina real y Ollama no se prueban aquí (otra máquina): sin cambios respecto a RAG-3.

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
