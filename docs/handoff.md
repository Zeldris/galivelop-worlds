<!-- galivelop-workflow v0.9.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/rag-3` (desde `ccr-8aaeec3a-h97oxt`, sesión de la nube parada según la persona el 2026-11-28) |
| **Fase / tarea** | RAG-7 en curso: diagnóstico de los 6 casos hecho (causas en `docs/tasks/RAG-7.md`), falta decidir el arreglo. RAG-5 cerrada (línea base con `bge-m3`, Q-66: a); RAG-7 y RAG-8 abiertas (Q-67: a). Antes: RAG-1 a RAG-4 y RAG-6 hechos y revisados; 0.2.0 en `main` (PR #5). Presupuesto de compactaciones: 1 |
| **Último punto estable** | Revisión de bloque de RAG-6 (`Findings: 6`, `9fc00b3`); check en verde (440 tests, Tarkor en local) |
| **Siguiente paso** | RAG-7: Q-68 a Q-70 contestadas (a, a, b); tabla ampliada para Hagar y Maktor (4 ubicaciones con trozo en `tools/rag_mapa_tarkor.json`), medición con `bge-m3` en curso; falta apuntar números, cambiar el criterio de RAG-7 (sale con 1 solo por `lugar-acampar`, que pasa a RAG-8) y cerrar RAG-7; luego la 0.4 a `main` (Q-70: b) y RAG-8. CHK-1 sigue esperando Q-58 |
| **Check** | `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/ci-local.py --validate`: verde (los tests ya van en el check) |

## Para la próxima publicación

_(nada todavía: 0.3 empieza con MAP-6)_

## Hecho (5 últimas)

1. 2026-12-03 — RAG-6: leves de `gworld/canon.py` (espacios en encabezados, `_FENCE`, `# #`, `.md` sin mayúsculas) y `canon_digest` solo de `.md`; detector de escrituras con `ast` y excepciones acotadas por llamada; ids del ejemplo y de Tarkor fijados en tests, sin cambios.
2. 2026-11-28 — Release `v0.2.0` publicada sobre `6c14104` (autorizada por la persona); test de Tarkor (`tests/test_tarkor_pack.py`) en verde, comprobado solo en local (Steam Deck) con `GW_WMF_DIR=../World-Maker-Fantasy` en `19f3f10d`: 518 hechos; en CI se salta.
3. 2026-11-28 — MAP-6: `gworld/maps.py` salta rutas inválidas y burgos sin nombre, `parent` solo de regiones existentes, `_C_RIVER` fuera y `_MIN_RECORDS = 45` explicado; `code_of` comprueba el mensaje.
4. 2026-11-28 — 0.2.0 publicada en `main` (PR #5, `6c14104`): versión 0.2.0 y notas en `docs/releases/v0.2.0.md`; la etiqueta y la release, pendientes de la persona.
5. 2026-11-28 — 0.2 fusionada en `main` (PR #4, `45884d4`) con el CI en verde; fase 2 aplicada (Q-35 a Q-45: notas de ahorro, `tests/wmf.py`, MAP-6 en 0.3).

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
