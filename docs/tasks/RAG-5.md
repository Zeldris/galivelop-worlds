# RAG-5 · acierto de recuperación en el GVE

Related: RAG-8

Related: RAG-7

## Goal

Medir el acierto de `retrieve` sobre el canon de Tarkor con los casos de WMF (`backend/ia/rag-casos*.jsonl`) y sacar
la medida con la forma de `npm run rag-eval -- --json` de WMF, para que el GVE (`../galivelop-evaluator`,
`gve record --work … --reserve …`) la lea sin cambios. Invariantes 12 y 13. Todo stdlib.

Decisiones (Q-54 a Q-58, 2026-11-29, todas a):

- **Acierto (Q-54):** WMF puntúa por títulos de `loreChunks.ts`, que es otro corpus: solo 2 de los 22 títulos
  esperados de `rag-casos.jsonl` (6 de 81 en `rag-casos-b`) casan con un encabezado de `docs/rpgtarkor`. Una tabla
  guardada en el repo empareja cada título esperado con **ubicaciones** del canon (`file` + `headings`), no con
  `fact_id`: el id lleva la huella del texto y cambiaría con cualquier edición del canon. Las ubicaciones se
  resuelven a `fact_id` al evaluar; una ubicación que ya no existe es un error («la tabla está desfasada»), no un
  fallo silencioso. Un script propone las parejas y la persona revisa las dudosas. Un caso sin ningún esperado con
  pareja queda fuera de la medida y se cuenta aparte.
- **Salida (Q-55):** el JSON de `rag-eval --json` (`config` con `modelo`, `topK`, `trozo`, `forma_consulta`;
  `casos` con `id`, `idioma`, `par`, `origen`, `causa`, `debe_pasar`, `pregunta`, `esperados`, `devueltos`
  [`titulo`, `distancia`] y `puesto`). El `titulo` de un devuelto es el título de WMF con el que empareja su hecho
  (si no empareja con ninguno, su último encabezado), para que el GVE, que vuelve a calcular el puesto por título,
  saque lo mismo que nosotros. Cada devuelto lleva además `fact_id`.
- **Umbral (Q-56):** no hay número fijo. La primera pasada real con `bge-m3` fija la línea base de gworld
  (recall@4 y MRR por lote) y se apunta en este registro; desde ahí vale la regla de `compare` del GVE: no bajar MRR
  ni recall@4 en work, ni MRR en reserva. La orden sale con 1 si un caso con `debe_pasar` no queda en el top 4, y
  con 2 si no puede evaluar, como `rag-eval`. Referencia de WMF con `bge-m3`, solo para comparar: work 0,815 / 0,665,
  reserva 0,875.
- **Casos y CI (Q-57):** los casos se leen en su sitio, en WMF (`tests/wmf.py` `wmf_dir()`, como PCK-7), sin copiar
  su contenido. Lotes: work = `rag-casos.jsonl` + `rag-casos-b.jsonl`; reserva = `rag-casos-reserva.jsonl`. En CI,
  tests con un `Embedder` falso y un canon y unos casos de prueba propios; la pasada real con Ollama y `bge-m3` queda
  pendiente de la persona, en su equipo.
- **Plan (Q-58):** el GVE está en `../galivelop-evaluator`; CHK-1 sigue bloqueado porque el GVE no tiene batería de
  contradicciones (`gve/narration.py` solo mide cobertura de entidades, D19), no por falta de acceso.

## Scope

- `gworld/rag_eval.py` (nuevo):
  - `load_cases(path) -> list[dict]`: JSONL de WMF; campos obligatorios `id`, `pregunta`, `esperados` (lista no
    vacía de texto); opcionales `debe_pasar` (bool; si falta, `false`, como `ragEval.ts`), `lang`, `pair_id`, `origen`, `causa` y `region`. Una línea
    mala da `RagError` con el archivo y el número de línea.
  - `load_mapping(path) -> dict[str, list[tuple[str, tuple[str, ...]]]]`: JSON `{"<título de WMF>": [{"file": …,
    "headings": [...]}, ...]}`; las claves se comparan con `strip().lower()`, como WMF. Una ubicación puede llevar
    `trozo` (Q-60: a), un fragmento literal del texto del hecho: un devuelto de ese hecho solo acierta si su texto lo
    contiene. Se usa en los hechos que comparten varios títulos y se trocean en 3 o más fragmentos; un trozo que no
    está en ningún fragmento del hecho es tabla desfasada.
  - `resolve(mapping, facts) -> dict[str, set[str]]`: título → `fact_id`s; una ubicación sin hecho da `RagError`
    que nombra la ubicación y dice que la tabla está desfasada.
  - `evaluate(cases, mapping, facts, store, embedder, *, k=4, max_words=200) -> dict`: por caso, consulta
    `pregunta` (más `" — <region>"` si hay `region`, como WMF) con `retrieve`; `puesto` es la posición (desde 1) del
    primer devuelto cuyo `fact_id` está en los esperados resueltos, o `null`. Devuelve el JSON de arriba más
    `resumen` (`n`, `recall@k`, `mrr`, `fallan_obligatorios`, `sin_pareja` con los ids fuera de la medida). La
    distancia es `1 - score`.
- `tools/rag_eval.py` (nuevo): orden `python3 -m tools.rag_eval --canon <dir> [--casos a,b] [--reserva <jsonl>]
  --mapa <json> [--k 4] [--db <sqlite>] [--json <salida>]`, por defecto con los casos de WMF y la tabla del repo;
  indexa con `OllamaEmbedder` y `SqliteStore` y escribe un JSON por lote (work y reserva); sale con 0, 1 o 2.
- `tools/rag_mapa.py` (nuevo): propone la tabla: para cada título esperado de los lotes, las ubicaciones del canon
  ordenadas por parecido (encabezado igual, encabezado contenido, palabras en común con el encabezado y el texto),
  con una marca `seguro` o `dudoso`. Escribe la propuesta aparte; la tabla buena es la revisada.
- `tools/rag_mapa_tarkor.json` (nuevo): la tabla revisada (paso 2).
- Tests: `tests/test_rag_eval.py` (puesto, recall, MRR, región, sin pareja, tabla desfasada, códigos de salida, forma
  del JSON) con `Embedder` falso; si existe `../galivelop-evaluator`, la salida pasa por `gve.evidence.read_rag_eval`
  y saca el mismo recall y MRR (se salta sin el GVE). Con WMF presente, toda ubicación de la tabla resuelve sobre
  `docs/rpgtarkor` (se salta sin WMF).

Pasos: 1) código y tests con `Embedder` falso; 2) propuesta de la tabla con `tools/rag_mapa.py` y revisión (la
persona decide las dudosas); 3) pasada real de la persona con `bge-m3`, y su línea base en este registro.

Fuera: búsqueda híbrida y prefijos de nomic de WMF, excluir el continente opuesto con `region`, casos nuevos
escritos sobre el canon, `gworld.rageval/0` como esquema propio.

## Acceptance

- [x] `evaluate` da el `puesto` del primer devuelto que casa y `null` si ninguno casa en el top k; recall@k y MRR como
  `ragEval.ts` de WMF (MRR = media de 1/puesto, 0 fuera del top k).
- [x] Un caso sin esperados con pareja no cuenta en `n` y sale en `sin_pareja`; una ubicación sin hecho falla con
  `RagError` que dice que la tabla está desfasada.
- [x] Con el GVE presente, `read_rag_eval` lee la salida y saca el mismo recall y MRR.
- [x] `tools/rag_eval.py` sale con 1 si un caso con `debe_pasar` queda fuera del top k y con 2 si no puede evaluar
  (sin WMF, sin Ollama, tabla desfasada).
- [x] `tools/rag_mapa_tarkor.json` revisada; con WMF presente, todas sus ubicaciones resuelven.
- [x] Importar `gworld.rag_eval` no trae nada fuera de stdlib.
- [x] Los tests nuevos fallan sin su arreglo (`red-without-fix.sh`).
- [x] Línea base con `bge-m3`: work 0,532 / 0,405, reserva 0,425 / 0,350 (2026-12-03, Q-66: a).

## Files

`gworld/rag_eval.py`, `tools/rag_eval.py`, `tools/rag_mapa.py`, `tools/rag_mapa_tarkor.json`, `tools/__init__.py`,
`tests/test_rag_eval.py`, `tests/fixtures/rag_eval/`, `.claude/gw.json` (`testMap`), `docs/plan.md`,
`docs/handoff.md`.

## Change log

- 2026-11-29: revisión del paso 1 en la sesión: la tabla desfasada falla antes de indexar (sin gastar GPU), y un devuelto sin pareja cuyo último encabezado coincide con un esperado del caso lleva el archivo en el título, para que el GVE no lo cuente como acierto.

- 2026-11-29 — Paso 2: `tools/rag_mapa_tarkor.json` propuesta por un subagente (89 pareja, 0 sin pareja, 1 dudoso) y `docs/records/rag-5-revision-tabla.md` para la persona (dudoso y muestra de 10, semilla 59); «tabla revisada» sigue sin marcar hasta que la persona revise.
- 2026-12-03 — Q-66: a (esa pasada es la línea base de gworld; RAG-5 cerrada; la diferencia con WMF va a [RAG-8](RAG-8.md)) y Q-67: a (los 6 `debe_pasar` van a [RAG-7](RAG-7.md); no se les quita la marca).
- 2026-12-03 — Paso 3, primera pasada real en el equipo de la persona (`python3 -m tools.rag_eval`, `bge-m3` digest `7907646426070047…`, top 4, trozo 200, 5 min 23 s): work n=466, recall@4 0,532, MRR 0,405, 6 sin pareja; reserva n=40, recall@4 0,425, MRR 0,350. Sale con 1: 6 casos con `debe_pasar` fuera del top 4 (`lugar-acampar`, `p272-ulkha-maktor`, `-compuesta`, `-en`, `a-hagar-kiugh-del-clan-helsig-amigo-de-gor-1` y `-en`). Muy por debajo de la referencia de WMF; si vale como línea base lo deciden Q-66 y Q-67.
- 2026-12-03 — Tabla revisada: Q-62: a (facciones sin pareja), Q-63: ok (muestra), Q-64: a (fuera la ubicación «Lugares» de la Ciénaga Troncal). Falta el paso 3, la línea base con `bge-m3` (de la persona).
- 2026-12-03 — Q-60: a (campo `trozo` en las ubicaciones, con tests) y Q-61: a (el dudoso de relaciones entre facciones de Berig queda sin pareja; ya no estaba en la tabla).
- 2026-12-03 — Trozos: 50 ubicaciones de la tabla llevan `trozo` (los 12 hechos compartidos; cada trozo cae en un solo fragmento del hecho). Sin trozo quedan «Ciénaga Troncal» y «Clan Serhu y la casta de Ketg» (su título ocupa el hecho entero), «NPCs del presente (Berig)» y «Los Ciclos históricos de Helek Sirik» (resumen de la mayor parte del hecho) y los títulos de hechos que no comparten, que no se tocan.

- 2026-11-29 — Paso 1: `gworld/rag_eval.py` (`load_cases`, `load_mapping`, `resolve`, `evaluate`), `tools/rag_eval.py`
  (`main` con `embedder` y `store` inyectables), `tools/rag_mapa.py` y `tests/test_rag_eval.py` con fixtures propios en
  `tests/fixtures/rag_eval/`; la salida pasa por `gve.evidence.read_rag_eval` con el mismo recall y MRR. Quedan el
  paso 2 (la tabla revisada) y el 3 (línea base de la persona). El título de un devuelto sin pareja con el caso sale en
  minúsculas si solo está en la tabla (las claves se normalizan).

## Verification

- `python3 -m unittest discover -s tests -t .`: OK (se salta la tabla de Tarkor, que es del paso 2).
- `red-without-fix.sh` sobre `tests.test_rag_eval` (evaluate, herramienta, GVE) con `gworld/rag_eval.py`: rojo sin él
  (de carga, módulo inexistente) y verde con él.
- El GVE (`../galivelop-evaluator`) se lee, no se modifica; WMF, igual. La pasada real con Ollama y `bge-m3`, y su línea
  base, son de la persona en su equipo (paso 3).
