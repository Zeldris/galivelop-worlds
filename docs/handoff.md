<!-- galivelop-workflow v0.10.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/rag-3` (desde `ccr-8aaeec3a-h97oxt`, sesión de la nube parada según la persona el 2026-11-28) |
| **Fase / tarea** | RAG-8 en curso: diagnóstico de la diferencia con WMF (paso 1 en la [ficha](tasks/RAG-8.md)). 0.4.0 en `main` (PR #8, `53798a0`). Sigue RAG-9 (leves de `gworld/retrieval.py`). Presupuesto de compactaciones: 1 |
| **Último punto estable** | 0.4.0 en `main`; CI del PR #8 en verde sobre `ae166b7` |
| **Siguiente paso** | RAG-8: medir el corpus reducido (ver la ficha); luego presentar a la persona las causas y los cambios posibles (trozo 65 + encabezado + un hecho por puesto es lo mejor medido). La etiqueta y la release `v0.4.0` sobre `53798a0` esperan a que la persona las pida. CHK-1 sigue esperando Q-58 |
| **Check** | `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/ci-local.py --validate`: verde (los tests ya van en el check) |

## Para la próxima publicación

_(nada todavía)_

## Hecho (5 últimas)

1. 2026-12-04 — 0.4.0 publicada en `main` (PR #8, `53798a0`): W3 RAG, notas en `docs/releases/v0.4.0.md`; retro aplicada (Q-71) y RAG-9 abierta.
2. 2026-12-03 — RAG-7: 4 ubicaciones nuevas en `tools/rag_mapa_tarkor.json` (Hagar y Maktor); work 0,532 → 0,552, reserva igual; `lugar-acampar` y el troceo de `npcs.md` pasan a RAG-8.
3. 2026-12-03 — RAG-5: primera pasada real y línea base con `bge-m3` (Q-66, Q-67); detalle en [RAG-5](tasks/RAG-5.md).
4. 2026-12-03 — RAG-6: leves de `gworld/canon.py` (espacios en encabezados, `_FENCE`, `# #`, `.md` sin mayúsculas) y `canon_digest` solo de `.md`; detector de escrituras con `ast` y excepciones acotadas por llamada; ids del ejemplo y de Tarkor fijados en tests, sin cambios.
5. 2026-11-28 — Release `v0.2.0` publicada sobre `6c14104` (autorizada por la persona); test de Tarkor (`tests/test_tarkor_pack.py`) en verde, comprobado solo en local (Steam Deck) con `GW_WMF_DIR=../World-Maker-Fantasy` en `19f3f10d`: 518 hechos; en CI se salta.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
