<!-- galivelop-workflow v0.10.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gw-update-0.10.1-pr` (solo la actualización del flujo a 0.10.1, desde `main`; el trabajo de RAG sigue en `ccr-8aaeec3a-h97oxt`) |
| **Fase / tarea** | Flujo actualizado a v0.10.0 (gw-update; doctor sin FAIL, `--check` 0; fase 1 hecha (revisión sin graves ni medios, 6 leves a pendientes); fase 2: `gw-opt-tokens` aplicado, retro aprobada y aplicada, `docs/records/retro-2026-11-29-flujo-0-10-0.md`; falta la fase 3: `reviewed.sh`, subida y PR). Antes: RAG-2 hecho (`gworld/rag.py`: `Embedder`, `Store`, `IndexMeta`, `require_extra`; sin revisar aún). Antes: RAG-1 (`gworld/chunks.py`), MAP-6 hecho y con su revisión de bloque (1 hallazgo arreglado: ruta que no es objeto tumbaba el mapa). 0.2.0 en `main` (PR #5, `6c14104`); falta la etiqueta y la release `v0.2.0`, que crea la persona en GitHub. Presupuesto de compactaciones: 1 |
| **Último punto estable** | RAG-2 (commit de esta fila); antes, revisión corta de RAG-1 (`Findings: 2`, `94440b9`) |
| **Siguiente paso** | Fase 3 de la actualización 0.10.1 (`reviewed.sh`, subida, PR a `main`, la persona confirma). Antes de la actualización: fase 3 (`reviewed.sh`, subida, PR de la rama a `main`). Después: RAG-3 (`Store` SQLite y `Embedder` Ollama con `grun.lock/0`, ADR 0006). La persona publica la release `v0.2.0` sobre `6c14104` cuando pueda (no bloquea) |
| **Check** | `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/ci-local.py --validate`: verde (los tests ya van en el check) |

## Para la próxima publicación

_(nada todavía: 0.3 empieza con MAP-6)_

## Hecho (5 últimas)

1. 2026-11-28 — MAP-6: `gworld/maps.py` salta rutas inválidas y burgos sin nombre, `parent` solo de regiones existentes, `_C_RIVER` fuera y `_MIN_RECORDS = 45` explicado; `code_of` comprueba el mensaje.
2. 2026-11-28 — 0.2.0 publicada en `main` (PR #5, `6c14104`): versión 0.2.0 y notas en `docs/releases/v0.2.0.md`; la etiqueta y la release, pendientes de la persona.
3. 2026-11-28 — 0.2 fusionada en `main` (PR #4, `45884d4`) con el CI en verde; fase 2 aplicada (Q-35 a Q-45: notas de ahorro, `tests/wmf.py`, MAP-6 en 0.3).
4. 2026-11-27 — MAP-5: equivalencia con `map-generator/` de WMF sobre Helek (import, medidas, reglas, caminos); fixtures en `tests/fixtures/helek/`; revisión de bloque con 2 arreglos.
5. 2026-11-27 — MAP-4: comprobador de mapas contra el canon (gworld.maprules/0, geometría, motor check_rules, conversor de Tarkor; humo con Helek 13+9 ok, 3 sin decidir); revisión de bloque con 12 arreglos

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
