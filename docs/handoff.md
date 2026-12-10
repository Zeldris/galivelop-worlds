<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/rag-3` (desde `ccr-8aaeec3a-h97oxt`, sesión de la nube parada según la persona el 2026-11-28) |
| **Fase / tarea** | RAG-8 en curso: diagnóstico de la diferencia con WMF (paso 1 en la [ficha](tasks/RAG-8.md)). 0.4.0 en `main` (PR #8, `53798a0`). Sigue RAG-9 (leves de `gworld/retrieval.py`). Presupuesto de compactaciones: 1 |
| **Último punto estable** | 0.4.0 en `main`; CI del PR #8 en verde sobre `ae166b7` |
| **Siguiente paso** | Flujo de ramas (AGENTS.md, «Reglas del proyecto»): rama de trabajo → PR → rama de versión (`claude/release-0.4.0`) → PR → `main`. RAG-8: medir el corpus reducido (ver la ficha); luego presentar a la persona las causas y los cambios posibles (trozo 65 + encabezado + un hecho por puesto es lo mejor medido). La etiqueta y la release `v0.4.0` sobre `53798a0` esperan a que la persona las pida. CHK-1 sigue esperando Q-58 |
| **Check** | `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/ci-local.py --validate`: verde (los tests ya van en el check) |

## Para la próxima publicación

_(nada todavía)_

## Hecho (5 últimas)

1. 2026-12-10 — Lo público en inglés completo (Q-74 a Q-76): releases `v0.1.0` y `v0.2.0` traducidas en GitHub (README y notas ya en `claude/release-0.4.0`, PR #11); `main` y la rama de versión fusionadas en `claude/rag-3`.
2. 2026-12-04 — 0.4.0 publicada en `main` (PR #8, `53798a0`): W3 RAG, notas en `docs/releases/v0.4.0.md`; retro aplicada (Q-71) y RAG-9 abierta.
3. 2026-12-03 — RAG-7: 4 ubicaciones nuevas en `tools/rag_mapa_tarkor.json` (Hagar y Maktor); work 0,532 → 0,552, reserva igual; `lugar-acampar` y el troceo de `npcs.md` pasan a RAG-8.
4. 2026-12-03 — RAG-5: primera pasada real y línea base con `bge-m3` (Q-66, Q-67); detalle en [RAG-5](tasks/RAG-5.md).
5. 2026-12-03 — RAG-6: leves de `gworld/canon.py` (espacios en encabezados, `_FENCE`, `# #`, `.md` sin mayúsculas) y `canon_digest` solo de `.md`; detector de escrituras con `ast` y excepciones acotadas por llamada; ids del ejemplo y de Tarkor fijados en tests, sin cambios.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
