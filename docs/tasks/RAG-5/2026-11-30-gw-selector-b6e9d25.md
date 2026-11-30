# 2026-11-30 · gw-selector · pending · RAG-5

## Why

Q-60 a y Q-61 a: los hechos grandes compartidos por varios títulos (npcs.md, Orcos, Faerus, Karot Veku) inflaban el acierto, porque un fragmento de cualquier otro título del mismo hecho casaba. Una ubicación de la tabla puede llevar `trozo` (fragmento literal) y el devuelto solo acierta si su texto lo contiene. El dudoso de Berig queda sin pareja (ya no está en la tabla).

## Alternatives

b) dejarlo y mirar el acierto por tipo de caso en la pasada real; c) dejar sin pareja los títulos que caen en un hecho compartido. Descartadas por la persona al aprobar a.

## Changed because

Un trozo ausente del hecho es «tabla desfasada» (`RagError`), como una ubicación inexistente, para no fallar en silencio. Los 65 trozos los rellenó un subagente sonnet y se comprobó que cada uno cae entero en un fragmento de ≤200 palabras.
