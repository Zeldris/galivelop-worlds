# 2026-11-29 · gw-orchestrate-dealer · pending · RAG-5

## Why

Paso 1 de RAG-5: la salida de `evaluate` es la de `rag-eval --json` de WMF. El `titulo` de un devuelto es el esperado
del caso si su hecho casa con uno (el GVE compara por texto exacto y recalcula el puesto), y si no, el título de la
tabla o el último encabezado. Un caso sin pareja sale de `n` y de `casos` y se lista en `resumen.sin_pareja`.

## Alternatives

- Dejar los casos sin pareja en `casos` con `puesto` null: el GVE los contaría como fallos y bajaría el recall.
- Un `fact_id` en la tabla: cambia con cualquier edición del canon (decidido en Q-54).

## Changed because

—
