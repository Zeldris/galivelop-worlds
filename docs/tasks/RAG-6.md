# RAG-6 · leves de canon.py y del grep de escrituras

## Goal

Cuatro leves aprobados en Q-65: espacios en encabezados, _FENCE y `# #`, `.md` sin distinguir mayúsculas (también en
la huella del canon, Q-65 (3)), grep de escrituras con ast.

## Scope

`gworld/canon.py`, `gworld/pack.py`, `tests/test_canon.py`, `tests/test_example_world.py`, `tests/test_tarkor_pack.py`,
`docs/records/pending.md`, `docs/plan.md`.

## Acceptance

- [x] Espacios de los encabezados colapsados: `tests/test_canon.py::test_heading_whitespace_collapsed`.
- [x] `_FENCE` con comilla invertida en la info y `# #` como encabezado vacío:
  `test_backtick_fence_with_backtick_info_is_not_a_fence`, `test_hash_hash_is_empty_heading`.
- [x] `.md` sin distinguir mayúsculas en los hechos y en la huella: `test_md_extension_case_insensitive`,
  `test_digest_only_md_files`, `test_digest_checks_non_md_symlinks`.
- [x] Grep de escrituras con ast, sin falsos positivos y con escrituras permitidas acotadas:
  `test_write_detector_sees_writes`, `test_write_detector_ignores_reads`,
  `test_write_detector_no_false_positives`, `test_no_write_modes_in_module`, `test_writes_allowed_are_used`.
- [x] Ids de hecho sin cambios: `tests/test_example_world.py::test_ids_de_hecho_fijos` y, con `GW_WMF_DIR`,
  `tests/test_tarkor_pack.py::test_paquete_de_prueba_solo_lectura`; huellas publicadas sin cambios
  (`test_carga_y_huella`).

## Files

`gworld/canon.py`, `gworld/pack.py`, `tests/test_canon.py`, `tests/test_example_world.py`, `tests/test_tarkor_pack.py`,
`docs/records/pending.md`, `docs/plan.md`.

## Change log

- `gworld/canon.py`: encabezados con espacios colapsados, `_FENCE` que no abre con comilla invertida en la info,
  `# #` como encabezado vacío, `.md` sin distinguir mayúsculas con `is_canon_file` de `gworld/pack.py`.
- `gworld/pack.py`: `is_canon_file` compartida; `canon_digest` de un directorio hashea solo los `.md` (las
  comprobaciones `canon_outside` y `canon_special` siguen sobre todos los archivos). Huellas publicadas iguales.
- `tests/test_canon.py`: detector de escrituras con ast (alias de módulo, nombres importados sueltos,
  `sqlite3`, `tempfile`, `os.write`/`symlink`/`link`/`mkfifo`/`fdopen`), sin falsos positivos de `x.open`,
  `.replace` y `dataclasses.replace`; `_WRITES_ALLOWED` por ruta relativa a `gworld/` con sus llamadas permitidas.
- `tests/test_example_world.py`, `tests/test_tarkor_pack.py`: ids de hecho fijados por número y sha256.
- `docs/records/pending.md`: leves cerrados. `docs/plan.md`: línea de RAG-6 remite a Q-65 y a esta tarea.

## Verification

Check completo en verde.

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
