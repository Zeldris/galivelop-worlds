<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gw-update-0.10.1-pr` (flujo 0.10.2; la 0.4 de `claude/rag-3` ya está en `main`, PR #8) |
| **Fase / tarea** | RAG-7 cerrada (tabla ampliada, Q-68 a Q-70: a, a, b): work 0,552 / 0,423, reserva 0,425 / 0,350; solo falla `lugar-acampar`, llevado a RAG-8. Antes: RAG-1 a RAG-6 hechos; 0.2.0 en `main` (PR #5); flujo 0.10.1 (PR #7) fusionado en la rama. Presupuesto de compactaciones: 1 |
| **Último punto estable** | Fase 1 de la 0.4: revisión desde `9fc00b3` sin graves ni medios, 5 leves (4 a pendientes, la bitácora arreglada); check en verde (440 tests) y CI de `0422dfe` en verde |
| **Siguiente paso** | Forma de trabajar nueva (AGENTS.md, «Reglas del proyecto»): rama de trabajo → PR → rama de versión → PR → `main`; el PR de la actualización 0.10.2 se re-apunta a la rama de versión si la persona lo confirma. Fusionar ese PR con el CI en verde. Después, RAG-8; etiqueta y release `v0.4.0` si la persona lo pide. CHK-1 sigue esperando Q-58 |
| **Lo público en inglés (rama `claude/public-en`, desde `claude/release-0.4.0`)** | Pedido por la persona 2026-12-09; Q-74 a Q-76: a, a, a (solo inglés en lo público; PR y releases en inglés, commits y documentación interna en español; releases publicadas traducidas). Hecho: README, `pyproject.toml`, `languages.public.primary` = `en`, notas de `docs/releases/` en inglés. Falta: que la persona cambie a mano título y notas de v0.1.0 y v0.2.0 en GitHub (la sesión no puede editar releases, HTTP 403). PR #11 fusionado en `claude/release-0.4.0` (CI en verde, confirmado por la persona) |
| **Actualización del flujo (rama `claude/gw-update-0.10.1-pr`)** | 0.10.2 aplicada; fases 1-2 hechas (retro decidida: propuesta 2 aplicada, resto sin cambios); fase 3 y PR a `main` con confirmación de la persona (sí, en la conversación). |
| **Check** | `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`, `python3 -m unittest discover -s tests -t .`, `python3 .claude/gw/scripts/ci-local.py --validate`: verde (los tests ya van en el check) |

## Para la próxima publicación

- 0.4.0 (W3 RAG), RAG-1 a RAG-7: troceo del canon, `Store` SQLite y `Embedder` Ollama con `grun.lock/1`, `index`/`retrieve`, evaluación con umbral y línea base con `bge-m3`, y leves de `gworld/canon.py`. RAG-8 queda abierta.

## Hecho (5 últimas)

1. 2026-12-03 — RAG-7: 4 ubicaciones nuevas en `tools/rag_mapa_tarkor.json` (Hagar y Maktor); work 0,532 → 0,552, reserva igual; `lugar-acampar` y el troceo de `npcs.md` pasan a RAG-8.
2. 2026-12-03 — RAG-5: primera pasada real y línea base con `bge-m3` (Q-66, Q-67); detalle en [RAG-5](tasks/RAG-5.md).
3. 2026-12-03 — RAG-6: leves de `gworld/canon.py` (espacios en encabezados, `_FENCE`, `# #`, `.md` sin mayúsculas) y `canon_digest` solo de `.md`; detector de escrituras con `ast` y excepciones acotadas por llamada; ids del ejemplo y de Tarkor fijados en tests, sin cambios.
4. 2026-11-28 — Release `v0.2.0` publicada sobre `6c14104` (autorizada por la persona); test de Tarkor (`tests/test_tarkor_pack.py`) en verde, comprobado solo en local (Steam Deck) con `GW_WMF_DIR=../World-Maker-Fantasy` en `19f3f10d`: 518 hechos; en CI se salta.
5. 2026-11-28 — MAP-6: `gworld/maps.py` salta rutas inválidas y burgos sin nombre, `parent` solo de regiones existentes, `_C_RIVER` fuera y `_MIN_RECORDS = 45` explicado; `code_of` comprueba el mensaje.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
