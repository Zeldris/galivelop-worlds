# 2026-11-29 · gw-orchestrate-dealer · pending · RAG-5

## Why

Q-59 a: la propuesta automática de la tabla se revisa comparando el texto de cada fragmento de `loreChunks.ts` de WMF
con el de sus candidatos del canon. Resultado: 89 títulos con pareja y 1 dudoso; la persona revisa el dudoso y una
muestra de 10 (`docs/records/rag-5-revision-tabla.md`).

## Alternatives

- Aceptar los 7 seguros y los 48 claros de la propuesta sin leer el texto: descartada, porque los candidatos de mayor
  puntuación eran a menudo contenedores (la raíz de un archivo) o solo mencionaban el nombre.
- Dejar sin pareja los títulos cuyo contenido está repartido o en una ficha enorme (`npcs.md`, un solo hecho): descartada,
  el canon sí lleva ese contenido; se avisa en el documento de revisión de que el acierto en ellos es grueso.

## Changed because

El canon de Tarkor no es el corpus de WMF: los fragmentos de `loreChunks.ts` resumen `docs/rpgtarkor` y no casan por
encabezado. La tabla guarda ubicaciones (`file` + `headings`), no `fact_id`, como decidió Q-54.
