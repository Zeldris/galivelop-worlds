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
  - Pendiente: trozo 130 y 65, con y sin último encabezado; la inserción por nombre propio.

## Verification

—

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
