# 2026-11-29 · gw-orchestrate-dealer · pending · RAG-4

## Why

`index` rehace el índice entero y lo sustituye de golpe con `Store.replace` (Q-51): no quedan fragmentos de hechos
borrados ni un índice a medias si algo falla, y reindexar con otro modelo es volver a indexar. El meta del
`Embedder` se lee antes y después de `index` y una vez en `retrieve`, que lo comprueba antes de embeber (Q-52).
Entran tres leves de RAG-3 que están en el camino de `index` y `retrieve` (Q-53): `hold` reentrante por hilo,
`search` en una transacción y el `ROLLBACK` solo con transacción activa.

## Alternatives

`add` por id sin borrar lo que ya no está (deja fragmentos viejos); indexado incremental (necesita leer vectores
del `Store`; para después). Caché de `version` o leer `/api/tags` bajo el candado: `ollama pull` no toma el candado,
así que tampoco cierra la ventana.

## Changed because

—
