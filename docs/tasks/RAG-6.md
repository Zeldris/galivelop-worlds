# RAG-6 · Barrido de leves de canon.py

## Goal

Arreglar cuatro leves de `gworld/canon.py` y el grep de escrituras de `tests/test_canon.py` (recomendación 1 aceptada por la persona).

## Scope

Encabezados con espacios normalizados, `_FENCE` con comilla invertida en el info string, `# #` vacío, `.md` sin distinguir mayúsculas; invariante 4 con `ast`.

## Acceptance

- [x] Cada arreglo con un test que falla sin él (`red-without-fix.sh`); check en verde.

## Files

`gworld/canon.py`, `tests/test_canon.py`, `docs/plan.md`, `docs/records/pending.md`.

## Change log

Un hecho cuyo encabezado tenía espacios repetidos o `#` de cierre suelto cambia de id; no hay ids fijados en tests ni fixtures. El canon de Tarkor no se comprobó (se salta sin WMF).

## Verification

Check del proyecto en verde; 4 tests nuevos en rojo sin `canon.py`.

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
