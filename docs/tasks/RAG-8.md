# RAG-8 · Diferencia de acierto con WMF

Related: RAG-5

## Goal

Entender la diferencia de acierto entre gworld y WMF con el mismo modelo (Q-66: a) y decidir qué se acerca. Baseline de RAG-5 (2026-12-03, `bge-m3` digest `7907646426070047…`, top 4, trozo 200): work n=466 recall@4 0,532 MRR 0,405; reserva n=40 recall@4 0,425 MRR 0,350. Referencia de WMF: work 0,815 / 0,665, reserva 0,875.

## Scope

- Comparar corpus (`loreChunks.ts` frente a `docs/rpgtarkor`), trozo, forma de consulta y criterio de acierto (títulos frente a ubicaciones).
- Cada cambio se mide con `python3 -m tools.rag_eval` y no baja la línea base.
- Después de RAG-7. Línea base desde RAG-7: work 0,552 / 0,423, reserva 0,425 / 0,350.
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

—

## Verification

—

Preguntas abiertas: van a [docs/questions.md](../questions.md), no aquí.
