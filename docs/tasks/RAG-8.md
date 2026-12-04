# RAG-8 · Diferencia de acierto con WMF

Related: RAG-5

## Goal

Entender la diferencia de acierto entre gworld y WMF con el mismo modelo (Q-66: a) y decidir qué se acerca. Línea base, la de RAG-7 (`bge-m3` digest `7907646426070047…`, top 4, trozo 200; repetida en local el 2026-12-04): work n=466 recall@4 0,552 MRR 0,423; reserva n=40 recall@4 0,425 MRR 0,350. La subida desde RAG-5 (0,532 / 0,405) viene de aceptar más ubicaciones como acierto, no de recuperar mejor. Referencia de WMF (commit `9ee27969` de WMF, 2026-11-15, QA-351; repetida en `docs/ia/opt-ai-registro.md:208` de WMF): work 0,815 / 0,665, reserva 0,875 / 0,662.

## Scope

- Comparar corpus (`loreChunks.ts` frente a `docs/rpgtarkor`), trozo, forma de consulta y criterio de acierto (títulos frente a ubicaciones).
- Cada cambio se mide con `python3 -m tools.rag_eval` y no baja la línea base.
- Después de RAG-7.
- `lugar-acampar` (Q-69: a): el nombre «La Hondonada del Eco» solo está en el encabezado, que no se embebe; embeber la
  ruta o el último encabezado no mejoró el total (medidas en [RAG-7](RAG-7.md)).
- Troceo de `personajes/npcs.md`: un único hecho de 3424 palabras (NPC en lista numerada, sin encabezados) que se trocea a
  ciegas y parte fichas, como la de Hagar.

## Acceptance

- [ ] Causas de la diferencia, medidas y apuntadas.
- [ ] Los cambios que entren, decididos por la persona y medidos.

## Files

—

## Change log

- 2026-12-04 — Diagnóstico, paso 1 (medidas en local con `bge-m3` `7907646426070047…`; script de experimentos fuera
  del repo, que parchea `_query`, `retrieve` y el troceo sin tocar `gworld`). Cómo lo hace WMF (resumen de un
  subagente, rutas de WMF): corpus `backend/src/scripts/loreChunks.ts`, 93 fragmentos condensados a mano desde
  `docs/rpgtarkor` (~137 palabras, ~12 700 en total), troceados a ~400 caracteres con el título delante
  (`ragConfig.ts`, `'{title}\n{trozo}'`); `retrieval.ts` hace `DISTINCT ON (title)` antes del `LIMIT k`, filtra por
  continente con `region` (no la añade a la consulta desde QA-549) y mete al principio hasta 2 títulos cuyo nombre
  propio sale en la pregunta (`MAX_DIRECTOS=2`, QA-289); el acierto es el título exacto, sin tabla. Con `nomic`, WMF
  daba 0,511 / 0,356 y reserva 0,425 / 0,338.
  - Canon de gworld: 518 hechos, 113 858 palabras, 913 fragmentos a 200 palabras (unas 9 veces el texto de WMF).
  - Línea base repetida en local: 0,552 / 0,423, reserva 0,425 / 0,350.
  - Consulta sin «— región» (10 casos la llevan): 0,552 / 0,422, reserva igual. No es causa.
  - Un hecho por puesto (pide 48 y quita repetidos): 0,562 / 0,425, reserva 0,450 / 0,356 (un caso). En los fallos,
    solo 0,22 puestos de 4 repiten hecho. Causa menor.
  - En los fallos dominan fragmentos «comodín»: «Otros personajes del presente…» sale 40 veces en 209 fallos,
    «Gorhorn…» 28, «Descripción» 24.
  - Con trozo 65 o 100, el trozo de «Keseg Sael» de la tabla queda partido entre dos fragmentos; con 130, cabe.
  - Trozo y encabezado. «Laxo» = acierto por hecho, sin exigir el `trozo` de la tabla (con 65 palabras el estricto
    no se puede medir). Laxo, la línea base da 0,579 / 0,456, reserva 0,525 / 0,415 (el `trozo` cuesta 0,027 en work
    y 0,100 en reserva). Laxo y un hecho por puesto:

    | Variante | work recall / MRR | reserva recall / MRR |
    |---|---|---|
    | trozo 200 | 0,601 / 0,462 | 0,525 / 0,415 |
    | trozo 130 | 0,620 / 0,475 | 0,550 / 0,375 |
    | trozo 130 + último encabezado | 0,631 / 0,481 | 0,525 / 0,417 |
    | trozo 65 | 0,601 / 0,465 | 0,600 / 0,454 |
    | trozo 65 + último encabezado (como WMF) | 0,648 / 0,494 | 0,600 / 0,481 |

    Estricto con trozo 130 baja (0,539 / 0,411; con encabezado 0,528 / 0,402). Lo mejor, la forma de WMF, sube unos
    0,05: lejos de 0,815.
  - Inserción por nombre propio, aproximada: claves sacadas de los últimos encabezados (una palabra cuenta como nombre propio si
    sale en mayúscula al menos 3 veces más que en minúscula; 275 hechos con clave, 136 casos work casan). Pone al
    principio hasta 2 hechos cuyo nombre entero sale en la pregunta. Estricto sobre la línea base: 0,539 / 0,350,
    reserva 0,450 / 0,331. Laxo y un hecho por puesto: 0,588 / 0,384, reserva 0,525 / 0,388. Con trozo 65 y
    encabezado: 0,627 / 0,412, reserva 0,650 / 0,465. Baja el MRR en todos y el recall de work; sube el de la
    reserva. No dice cuánto aporta la de WMF, que usa su propia lista de entidades; la aproximación cuela claves
    como «enciclopedia».
  - Pendiente: el corpus reducido (indexar solo los hechos de la tabla, para separar el tamaño del canon; opción
    `--onlymapped` del script, sin medir). Script de experimentos:
    `$CLAUDE_JOB_DIR/tmp/exp.py` de la sesión (temporal; se rehace con lo descrito aquí si se pierde).

## Verification

—

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
