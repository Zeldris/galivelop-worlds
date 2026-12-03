# RAG-7 · Los 6 debe_pasar de Tarkor fuera del top 4

Related: RAG-5

## Goal

Saber por qué 6 casos con `debe_pasar` de WMF quedan fuera del top 4 de `retrieve` sobre el canon de Tarkor (`lugar-acampar`, `p272-ulkha-maktor`, `p272-ulkha-maktor-compuesta`, `p272-ulkha-maktor-en`, `a-hagar-kiugh-del-clan-helsig-amigo-de-gor-1` y su `-en`) y arreglarlo, para que `python3 -m tools.rag_eval` salga con 0. Decidido en Q-67: a. Baseline de RAG-5 (2026-12-03, `bge-m3` digest `7907646426070047…`, top 4, trozo 200): work n=466 recall@4 0,532 MRR 0,405; reserva n=40 recall@4 0,425 MRR 0,350. Referencia de WMF: work 0,815 / 0,665, reserva 0,875.

## Scope

- Por caso: esperados, ubicaciones de `tools/rag_mapa_tarkor.json`, `fact_id` resueltos, los 4 devueltos y el puesto del esperado.
- Diagnóstico: tabla (pareja mal o incompleta) o recuperación (trozo, forma de consulta). El arreglo de la tabla lo revisa la persona.
- No se quita `debe_pasar` en gworld (Q-67).

## Acceptance

- [ ] Causa de cada uno de los 6 casos, apuntada en el Change log.
- [ ] Con `bge-m3`, `python3 -m tools.rag_eval` sale con 0; la línea base no baja (regla de `compare` del GVE).

## Files

`tools/rag_mapa_tarkor.json`, `gworld/rag_eval.py` o `gworld/retrieval.py` según la causa, `tests/test_rag_eval.py`, `docs/plan.md`, `docs/handoff.md`.

## Change log

—

## Verification

—

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
