# RAG-7 · Los 6 debe_pasar de Tarkor fuera del top 4

Related: RAG-5

## Goal

Saber por qué 6 casos con `debe_pasar` de WMF quedan fuera del top 4 de `retrieve` sobre el canon de Tarkor (`lugar-acampar`, `p272-ulkha-maktor`, `p272-ulkha-maktor-compuesta`, `p272-ulkha-maktor-en`, `a-hagar-kiugh-del-clan-helsig-amigo-de-gor-1` y su `-en`) y arreglarlo, para que `python3 -m tools.rag_eval` salga con 0. Decidido en Q-67: a. Baseline de RAG-5 (2026-12-03, `bge-m3` digest `7907646426070047…`, top 4, trozo 200): work n=466 recall@4 0,532 MRR 0,405; reserva n=40 recall@4 0,425 MRR 0,350. Referencia de WMF: work 0,815 / 0,665, reserva 0,875 / 0,662 (fuente en [RAG-8](RAG-8.md)).

## Scope

- Por caso: esperados, ubicaciones de `tools/rag_mapa_tarkor.json`, `fact_id` resueltos, los 4 devueltos y el puesto del esperado.
- Diagnóstico: tabla (pareja mal o incompleta) o recuperación (trozo, forma de consulta). El arreglo de la tabla lo revisa la persona.
- No se quita `debe_pasar` en gworld (Q-67).

## Acceptance

- [x] Causa de cada uno de los 6 casos, apuntada en el Change log.
- [x] Con `bge-m3`, `python3 -m tools.rag_eval` solo falla por `lugar-acampar` (criterio cambiado en Q-69: a; el caso pasa a
  RAG-8) y la línea base no baja (regla de `compare` del GVE).

## Files

`tools/rag_mapa_tarkor.json`, `gworld/rag_eval.py` o `gworld/retrieval.py` según la causa, `tests/test_rag_eval.py`, `docs/plan.md`, `docs/handoff.md`.

## Change log

- 2026-12-03 — Diagnóstico (pasada repetida en el equipo de la persona, mismos números de la línea base). Puesto del
  esperado con k=40: `lugar-acampar` 13; `p272-ulkha-maktor` 23 (18 sin región), `-en` 16 (14), `-compuesta` 24 (fuera
  del top 40 sin región); Hagar 34 y `-en` 28. Causas:
  - **Hagar (×2): tabla incompleta + troceo.** Los dos primeros devueltos, `clanes-orcos.md > Clan Helsig` (#1) y
    `personajes.md > 5. ORCOS — Gorhorn` (#3), responden la pregunta («forjó una amistad con Hagar… esos 3 meses»), y la
    tabla solo admite la ficha de `npcs.md`. Además `npcs.md` es un único hecho de 3424 palabras (los NPC van en lista
    numerada, sin encabezados): 20 fragmentos troceados a ciegas, y la ficha de Hagar queda partida entre el 6 y el 7.
  - **Maktor (×3): tabla incompleta + forma de consulta.** Devuelven `clanes-orcos.md > … > El primer golpe` (la primera
    aniquilación) y `Clan Serhu` (la segunda, «se quedaron mirando mientras los Goirntes aniquilaban…»); la tabla solo
    admite `Los cuatro clanes > Clan Maktor`. La parte «Le pregunto a Ulkha Ketg» y la región (`Hogar Ketg`) tiran hacia
    Ketg y los Serhu.
  - **`lugar-acampar`: recuperación.** El texto de `La Hondonada del Eco` no contiene ni «Hondonada» ni «acampar»: el
    nombre solo vive en el encabezado, que no se embebe. Gana un hecho de una frase («Especies que aparecen…»).
  - Experimento: embeber la ruta de encabezados + texto deja work en 0,532 / 0,408 (29 casos ganan, 29 pierden), baja la
    reserva a 0,400 / 0,317 y solo arregla `lugar-acampar` (puesto 4). Solo el último encabezado: work 0,521 / 0,402 (22 ganan, 27
    pierden), reserva 0,475 / 0,371, y rompe `lugar-acampar-en`, `a-geografia-global-de-helek-sirik-1-en` y
    `a-fauna-de-cristal-helado-1-en`. Ninguna de las dos es un arreglo limpio. Arreglo pendiente de Q-68 a Q-70.
- 2026-12-03 — Arreglo (Q-68: a, Q-69: a, Q-70: b). Tabla ampliada con 4 ubicaciones: para Hagar, `clanes-orcos.md >
  Clan Helsig` y `personajes.md > 5. ORCOS — Gorhorn` con trozo; para Maktor, `Historia profunda > El primer golpe` y
  `Clan Serhu` con trozo. Medido con `bge-m3` (digest `7907646426070047…`, top 4, trozo 200): work n=466 recall@4
  0,552 MRR 0,423 (antes 0,532 / 0,405); reserva n=40 0,425 / 0,350, igual. Solo falla `lugar-acampar` (sale con 1),
  que pasa a RAG-8 con el troceo de `npcs.md`. Cerrada.

## Verification

`python3 -m tools.rag_eval` en el equipo de la persona (2026-12-03): números del Change log; `python3 -m unittest tests.test_rag_eval` en verde.

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
