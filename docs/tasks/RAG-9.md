# RAG-9 · Barrido de leves de `gworld/retrieval.py`

Related: RAG-4

## Goal

Cerrar los leves de la revisión de RAG-4 sobre `index` y `retrieve` (retro de la 0.4, Q-71: a).

## Scope

El texto de cada leve está en [pendientes](../records/pending.md) («revisión RAG-4»):

- `index` de un canon sin fragmentos lee el meta del `embedder`.
- `retrieve` tras `index([])` da un mensaje que no sirve, y mira el meta fuera de la transacción de `search`.
- Un `max_words` malo sale como `ChunkError`, no como `RagError`.
- Dos fragmentos con el mismo id se funden en uno en `replace`.

## Acceptance

- [ ] Cada leve, con su test en rojo sin el arreglo.
- [ ] Sus entradas, quitadas de pendientes.

## Files

`gworld/retrieval.py`, `gworld/rag.py`, `gworld/sqlite_store.py`, `tests/test_retrieval.py`, `tests/store_contract.py`, `docs/records/pending.md`, `docs/plan.md`, `docs/handoff.md`.

## Change log

—

## Verification

—

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
