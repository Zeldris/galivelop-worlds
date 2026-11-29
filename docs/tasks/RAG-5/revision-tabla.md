# 2026-11-29 · gw-orchestrate-dealer · pending · RAG-5

Revisión de la tabla de títulos de WMF.

## Why

La tabla título a ubicaciones se decide comparando texto; la persona revisa solo los dudosos y una muestra (Q-59 a).

## Alternatives

—

## Changed because

—

Tabla propuesta en `tools/rag_mapa_tarkor.json`: 90 títulos, **89 pareja / 0 sin pareja / 1 dudoso**. Los títulos son los de `loreChunks.ts` de WMF (`backend/src/scripts/`); cada ubicación es un hecho del canon (`docs/rpgtarkor` de WMF). La persona decide los dudosos y mira la muestra; hasta entonces «tabla revisada» sigue sin marcar en `docs/tasks/RAG-5.md`.

## Dudosos

1. **Relaciones entre facciones de Berig (posturas iniciales y conflicto abierto)**
   - Candidatos: `sistemas-reino/facciones-diplomacia.md` > 4.3 Generalización de `worldAgenda.ts` — de un conflicto hardcodeado a un motor de disputas; `sistemas-reino/facciones-diplomacia.md` > 7.2-bis Facciones nuevas aprobadas (2026-09-27) — en código desde 2026-09-28.
   - Falta: Solo está en el canon el bando del conflicto (Serhu y Concordia contra Helsig y Goshg), no la matriz de posturas; esa vive en docs/borradores-opencode, fuera de rpgtarkor.
   - Recomendación: dejarlo sin pareja (queda fuera de la medida y se cuenta aparte). Con esos candidatos el caso premiaría hechos que no responden la pregunta. Alternativa: aceptarlos como pareja.

## Muestra para revisar

Diez títulos con pareja, elegidos al azar con semilla fija 59 (`random.seed(59)` y `random.sample` sobre los títulos con pareja en orden alfabético). Si corriges varios, hay que mirar el resto.

1. **El presente: la guerra entre Vaelira y Berig**
   - `lore-mundo/historia.md` > Era 4 — El Presente: La Paz Templada
   - `lore-mundo/historia.md` > Era 4 — El Presente: La Paz Templada > El Detonante
   - `lore-mundo/historia.md` > Era 4 — El Presente: La Paz Templada > Las Alianzas
   - `lore-mundo/historia.md` > Era 4 — El Presente: La Paz Templada > El Giro: Algo emerge de los muros
   - Motivo: Era 4 completa de historia.md.
2. **Cristal Helado**
   - `lore-mundo/regiones/cristal-helado.md` > (inicio del archivo)
   - `lore-mundo/regiones/cristal-helado.md` > Minerales > Hielo Sílice
   - `lore-mundo/regiones/cristal-helado.md` > Cómo se conecta con el resto de Berig
   - Motivo: Raíz, Hielo Sílice y conexión (Senda); Hagar en Clan Helsig dudoso.
3. **Toparse con jóvenes orcos cazando en una carrera ritual**
   - `personajes/personajes.md` > Ganchos de aventura — Llanuras del Viento Rojo (Gorhorn)
   - Motivo: Ganchos de aventura: carrera ritual.
4. **Las Llanuras del Viento Rojo**
   - `lore-mundo/regiones/llanuras-del-viento-rojo.md` > (inicio del archivo)
   - `lore-mundo/regiones/llanuras-del-viento-rojo.md` > Descripción
   - Motivo: Llanuras: introducción y descripción.
5. **Berig, el continente Goirntes (resumen)**
   - `lore-mundo/areas.md` > Berig — El continente Goirntes
   - `lore-mundo/areas.md` > Berig — El continente Goirntes > Cómo encajan en el mapa
   - `lore-mundo/areas.md` > Berig — El continente Goirntes > Las regiones
   - Motivo: Berig: escala, tres franjas y tabla de regiones.
6. **El Jakut — mandar sin cargo (Faerus)**
   - `lore-mundo/razas.md` > Las razas en detalle (añadido 2026-07-19, Claude) > Faerus — "Los furiosos"
   - `lore-mundo/regiones/margen-silencioso.md` > Asentamientos y lugares > Jakut Tusha (Trono Madre)
   - `lore-mundo/regiones/llanuras-del-viento-rojo.md` > Asentamientos > Kegi y el Vergel de la Arena
   - Motivo: Faerus: Jakut en razas, Hashma y Kegi (c3 de la propuesta no aplica).
7. **Flora de Vaelira**
   - `lore-mundo/regiones/vaelira.md` > Flora > Árboles de Hebra Dorada
   - `lore-mundo/regiones/vaelira.md` > Flora > Flor de Esquirla
   - Motivo: Hebra Dorada y Flor de Esquirla.
8. **Un Kort'ikar de otro clan en apuros**
   - `personajes/personajes.md` > Ganchos de aventura — Llanuras del Viento Rojo (Gorhorn)
   - Motivo: Ganchos de aventura: Kort'ikar en apuros.
9. **Rastro o indicio de otro superviviente del Clan Maktor**
   - `personajes/personajes.md` > Ganchos de aventura — Llanuras del Viento Rojo (Gorhorn)
   - Motivo: Ganchos de aventura: superviviente Maktor.
10. **Armamento orco típico**
   - `items-y-catalogo/items.md` > Armamento y loot — Llanuras del Viento Rojo (añadido 2026-07-17, Claude)
   - Motivo: Armamento y loot de las Llanuras.

## Sin pareja

Ninguno. El único caso con contenido solo parcial en el canon es el dudoso 1.

## Qué mirar de la tabla entera

- Varios títulos comparten un solo hecho: 11 apuntan a la ficha única de `personajes/npcs.md` (20 000 caracteres, un solo hecho sin subapartados) y 6 al apartado «Ganchos de aventura» de `personajes/personajes.md`. En esos casos el acierto solo dice «llegó al hecho grande», no «llegó al personaje o gancho correcto».
- Cuando el canon reparte el contenido de un título en varios apartados, la pareja los incluye todos los que lo llevan en cuerpo: 46 títulos tienen una sola ubicación y el resto de 2 a 8.
