# Questions

Questions for the user, one entry each; `python3 .claude/gw/scripts/questions.py` reads and rewrites this
file (format: header of scripts/questions.py). Answer by number: `questions.py answer "5. a, 6. ok"`.

## Q-1
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.1: ¿extraer el código de Tarkor o reescribir el núcleo?
- Recommendation: Reescribir contra el DDD con escenarios dorados de WMF
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-2
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.2: ¿cómo se llama el adaptador de narración, si en WMF «Cronista» es la simulación?
- Recommendation: Narrator / Narrador; no usar «Cronista»
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-3
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.3: ¿licencia del contenido de Tarkor (WMF dice CC BY-NC-SA 4.0, el instalador «todos los derechos reservados»)?
- Recommendation: CC BY-NC-SA 4.0 y corregir el instalador; confirmar con Álvaro
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-4
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.4: ¿qué hacer mientras gart, gmod y grun solo tienen diseño?
- Recommendation: Esquemas en formato gart con comprobación mínima propia; perfil fijo de Steam Deck; W6 espera a grun R5
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-5
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.5: ¿núcleo en Python o en TypeScript?
- Recommendation: Contrato gart y núcleo Python stdlib; el turno de Tarkor en TS hasta W5
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-6
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.6: ¿cómo se dan ids a los hechos si el canon no se puede tocar?
- Recommendation: Ids derivados al cargar (archivo, encabezados, huella) en gworld.canon/0
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-7
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.7: ¿de dónde salen los embeddings si grun no los promete?
- Recommendation: Pedir a grun un turno de embeddings; mientras, Embedder con grun.lock/0 y nomic-embed-text versionado
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-8
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.8: ¿comprobador determinista o juez con IA?
- Recommendation: Dos capas: determinista obligatoria y Judge opcional marcado
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-9
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.9: ¿generar mapas por semilla o importarlos?
- Recommendation: Importar FMG primero; generación por semilla después como MapImporter
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-10
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.10: ¿de quién son los prompts del Narrador?
- Recommendation: El kit pone el adaptador; el paquete, prompts, tono y modelos
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-11
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.11: ¿qué capa del canon de Tarkor indexa el RAG?
- Recommendation: Indexar y citar solo docs/rpgtarkor/
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-12
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.12: ¿son oficiales las abreviaturas gart, gmod, grun, gforge y gworld?
- Recommendation: Usar gworld y pedir que el portal lo recoja
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-13
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: DDD §8.13: ¿cuándo empieza cada hito?
- Recommendation: W0 ya; W1-W4 cuando quieras; W5-W6 tras la congelación de WMF
- Answer: según la recomendación
- Answered: 2026-11-26

## Q-14
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: Plan §Versiones: ¿qué escalera de versiones?
- Recommendation: Una versión menor por hito (0.1-0.5) y 1.0 cuando Tarkor consume el kit (W6)
- Answer: ok
- Answered: 2026-11-26

## Q-15
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: Plan §Versiones: ¿en qué orden van los hitos?
- Recommendation: W1, W4, W2, W3, W5, W6: W4 sube porque no tiene bloqueos externos y W5 lo necesita
- Answer: ok
- Answered: 2026-11-26

## Q-16
- Refs: W0
- Status: answered
- Asked: 2026-11-26
- Question: Plan §Ids: ¿qué prefijos de tarea?
- Recommendation: Prefijos PCK, MAP, CHK, RAG, VIV, NAR por hito
- Answer: ok
- Answered: 2026-11-26

## Q-17
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: A1. Arranque fijo (83 %): desactivar conectores/MCP sin uso (Claude Docs, Google…)?
- Recommendation: ok: lo haces tú en claude.ai mirando /context
- Answer: no se puede: en Claude en la nube los conectores no se desactivan; queda sin aplicar
- Answered: 2026-11-27

## Q-18
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: A2. Esperar el CI con una sola orden en segundo plano en vez de recordatorios?
- Recommendation: ok: espera única en segundo plano; apuntar ci-status.py --wait para el flujo
- Answer: ok
- Answered: 2026-11-27

## Q-19
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: A3. Revisión sin doble envoltorio (gw-reviewer Opus que solo lanza /code-review)?
- Recommendation: ok: /code-review desde la sesión principal; apuntar para gw-orchestrate-dealer
- Answer: ok
- Answered: 2026-11-27

## Q-20
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: A4. Encargos que nombran secciones de plan.md/ddd.md en vez de leerlas en la sesión principal?
- Recommendation: ok: nota en .claude/gw/gw-opt-tokens.md
- Answer: ok
- Answered: 2026-11-27

## Q-21
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: C1. Check local con cada versión de Python de la matriz instalada (el CI rojo de PCK-4)?
- Recommendation: ok: apuntar para el flujo (check.sh/ci-local.py), no se toca aquí
- Answer: ok
- Answered: 2026-11-27

## Q-22
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: C2. relatedTests/testMap también para .json (gworld/schemas/ → test_schemas_pack_canon.py)?
- Recommendation: ok: ampliar relatedTests/testMap a .json en esta rama
- Answer: ok
- Answered: 2026-11-27

## Q-23
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: C3. Activar taskRecord para registrar desviaciones del alcance?
- Recommendation: ok: activar taskRecord en esta rama
- Answer: ok
- Answered: 2026-11-27

## Q-24
- Refs: W1
- Status: answered
- Asked: 2026-11-27
- Question: C4. Barrido de leves PCK-8 sobre gworld/pack.py para 0.2 (¿sumar los 3 de canon.py?)?
- Recommendation: ok: PCK-8 para 0.2 con los 4 leves de pack.py, sin los 3 de canon.py
- Answer: ok: PCK-8 solo con los 4 leves de pack.py
- Answered: 2026-11-27

## Q-25
- Refs: MAP-1
- Status: answered
- Asked: 2026-11-27
- Question: MAP-1 a MAP-5 se reescriben desde map-generator/ de WMF, que no está en esta sesión. ¿a) me dejas adjuntar World-Maker-Fantasy (solo lectura), b) diseño gworld.map/0 solo desde ddd.md y lo ajusto en MAP-5, o c) otra cosa?
- Recommendation: a) permitir adjuntar zeldris/World-Maker-Fantasy en solo lectura (add_repo); el modo automático lo ha denegado
- Answer: a
- Answered: 2026-11-27

## Q-26
- Refs: MAP-5
- Status: answered
- Asked: 2026-11-27
- Question: Caminos: WMF (consultar.py:321-323) va solo por tierra por defecto; Topology.path va por todas las celdas salvo que se pase passable. a) por defecto solo tierra, como WMF; b) por defecto todas y MAP-5 pasa el filtro de tierra.
- Recommendation: b) Mantener passable=None = todas las celdas (sirve también para rutas por mar) y que MAP-5 pase passable de tierra al comparar con WMF.
- Answer: b
- Answered: 2026-11-27

## Q-27
- Refs: MAP-4
- Status: answered
- Asked: 2026-11-27
- Question: ¿Dónde viven las reglas de mapa de un mundo? a) archivo estructurado propio del paquete (gworld.maprules/0) con fuente = id de hecho; b) gworld lee lore.json/canon.json de WMF en su formato.
- Recommendation: a) Archivo de reglas de mapa en el paquete (artefacto nuevo gworld.maprules/0, citado desde el manifiesto), cada regla con su fuente como id de hecho; el de Tarkor se genera con un script que lee lore.json y canon.json de WMF en solo lectura.
- Answer: a
- Answered: 2026-11-27

## Q-28
- Refs: MAP-4
- Status: answered
- Asked: 2026-11-27
- Question: ¿MAP-4 incluye las medidas de canon.json (medir.py: área, envolvente, distancia ±3 %)? a) sí; b) no, tarea aparte MAP-6.
- Recommendation: a) Sí: MAP-4 cubre lore.json y las medidas de canon.json (área, envolvente y distancia con tolerancia, portando lo necesario de geometria.py); el oráculo de MAP-5 incluye los tests de medir.
- Answer: a
- Answered: 2026-11-27

## Q-29
- Refs: MAP-4
- Status: answered
- Asked: 2026-11-27
- Question: ¿Cómo citan las reglas regiones, provincias y continentes? a) por id de zona; b) por nombre, como WMF.
- Recommendation: a) Por id (region:18, landmass:2), sin ambigüedad entre capas y estable; el conversor de Tarkor resuelve los nombres y el informe muestra id y nombre.
- Answer: a
- Answered: 2026-11-27

## Q-30
- Refs: MAP-4
- Status: answered
- Asked: 2026-11-27
- Question: Tipos de regla: a) portar los 11 tipos tal cual, con las direcciones que admite WMF (solo norte-sur, oeste, sur); b) generalizar direcciones.
- Recommendation: b) Generalizar las direcciones (norte/sur/este/oeste en todos los tipos que tienen eje o lado): cuesta poco y un segundo mundo no depende de la geografía de Tarkor.
- Answer: b
- Answered: 2026-11-27

## Q-31
- Refs: MAP-5
- Status: answered
- Asked: 2026-11-27
- Question: Alcance de MAP-5 entre los 11 tests de map-generator: a) solo los de mapas del mundo (importar, medir, comprobar, lectura de consultar, medidas de visor); b) también consultar entero (celda por punto, frontera, costa, caminos por mar); c) los 11, edición y visor incluidos.
- Recommendation: a) Los 4 de «mapas del mundo»: importar, medir, comprobar y la parte de lectura de consultar (vecinos, path, distance_km), más la comprobación de medidas de test_visor (:66). Los otros 6 (banco, editar, historial, trazos, zonas, exportar) son edición, UI, agente o exportación y no tienen sitio en gworld hoy.
- Answer: a
- Answered: 2026-11-27

## Q-32
- Refs: MAP-5
- Status: answered
- Asked: 2026-11-27
- Question: Fixture del oráculo: a) leer Helek_World.map y helek.json del clon de WMF y saltar los tests sin él (como ahora); b) copiar helek.json (1 MB) a tests/fixtures; c) copiar los dos (4 MB).
- Recommendation: b) Copiar helek.json (1 MB) a tests/fixtures con su procedencia y la licencia de WMF: el CI no tiene el clon de WMF y hoy esos tests se saltan allí, así que la equivalencia solo se probaría en local. El .map (3 MB) se sigue leyendo de WMF si está; con helek.json basta para comprobar reglas, medidas y topología, y una prueba cruzada .map→gworld frente a helek.json corre donde estén los dos.
- Answer: b
- Answered: 2026-11-27

## Q-33
- Refs: MAP-5
- Status: answered
- Asked: 2026-11-27
- Question: corridor con región 0 (asunto abierto de MAP-4): a) paridad con WMF, las celdas sin provincia son pisables; b) no pisables; c) parámetro opcional con a) por defecto.
- Recommendation: a) Paridad con WMF: una celda de tierra sin provincia (región 0) se puede pisar en corridor. MAP-5 es de equivalencia, y cambiarlo haría fallar reglas que en WMF pasan; se documenta en el esquema y, si un mundo lo necesita, se añade luego un parámetro.
- Answer: a
- Answered: 2026-11-27

## Q-34
- Refs: MAP-5
- Status: answered
- Asked: 2026-11-27
- Question: Lo que WMF manda a «revisar» al importar (40 marcadores, 610 burgs borrados): a) ignorarlo; b) darlo en un informe del import, fuera del mapa; c) guardarlo en gworld.map/0.
- Recommendation: b) Llevar los marcadores automáticos y los burgs borrados a una lista de revisión en el informe de import (no al mapa): es lo que WMF pide a la persona que revise y no cambia el esquema gworld.map/0. a) sería perder ese aviso.
- Answer: b
- Answered: 2026-11-27

## Q-35
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Esperar el CI: pedir al flujo ci-status.py --wait (en segundo plano, avisa al acabar) y, hasta tenerlo, un bucle 'until ci-status.py; do sleep 60; done' con run_in_background en vez de send_later + ReadNotifications (20 llamadas en 0.2, ~2,4 M)
- Recommendation: sí: hoy no hay herramienta para esperar el CI, por eso se volvió a usar send_later
- Answer: sí
- Answered: 2026-11-27

## Q-36
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Revisiones: lanzar /code-review desde la sesión principal y, para el flujo, que gw-orchestrate-dealer deje de ofrecer el gw-reviewer Opus (5 en 0.2 pese a Q-19)
- Recommendation: sí: la regla Q-19 ya existe y no se siguió; convertirla en comprobación
- Answer: sí
- Answered: 2026-11-27

## Q-37
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Medición: pedir al flujo que measure.py sume los subagentes de todas las carpetas de sesión del proyecto (tras un relevo del contenedor se guardan en carpetas de otra sesión)
- Recommendation: sí: sin esto las mediciones mienten (ven 1 de 25 subagentes)
- Answer: sí
- Answered: 2026-11-27

## Q-38
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Modelo de los gw-worker: sonnet también para el esquema de una tarea y los arreglos de revisión (MAP-1 y 'Arreglos medios' fueron con opus)
- Recommendation: sí, con la excepción de AGENTS.md (ganchos, guardas, seguridad)
- Answer: sí
- Answered: 2026-11-27

## Q-39
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Agrupar en una orden git status/log/ci-status y leer filas del plan con roadmap.py show <id> en vez de sed de docs/plan.md (12 lecturas)
- Recommendation: sí: coste casi nulo
- Answer: sí
- Answered: 2026-11-27

## Q-40
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Retro 0.2, candidato 1: tests/wmf.py único para localizar WMF y un test que rechace /home/ en tests/*.py
- Recommendation: sí
- Answer: sí
- Answered: 2026-11-27

## Q-41
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Retro 0.2, candidato 2: línea en docs/plan.md para listar gworld/schemas/__init__.py y tools/__init__.py en ## Files
- Recommendation: sí
- Answer: sí
- Answered: 2026-11-27

## Q-42
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Retro 0.2, candidato 3 (flujo): pasos en paralelo con firmas compartidas en el encargo y paso de integración antes de la revisión
- Recommendation: sí, como pendiente del flujo
- Answer: sí, como pendiente del flujo
- Answered: 2026-11-27

## Q-43
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Retro 0.2, candidato 4 (flujo): el encargo del dealer abre la tarea con task.py start <id>
- Recommendation: sí, como pendiente del flujo
- Answer: sí, como pendiente del flujo
- Answered: 2026-11-27

## Q-44
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Retro 0.2, candidato 5 (flujo): measure.py suma subagentes de todas las carpetas de sesión
- Recommendation: sí (ya pedido)
- Answer: sí
- Answered: 2026-11-27

## Q-45
- Refs: W4
- Status: answered
- Asked: 2026-11-27
- Question: Retro 0.2, candidato 6: barrido MAP-6 en 0.3 con los 3 leves de gworld/maps.py (¿y los 2 de topology.py?)
- Recommendation: sí, solo maps.py; topology.py en otro barrido
- Answer: sí, solo maps.py
- Answered: 2026-11-27

## Q-46
- Refs: W3
- Status: answered
- Asked: 2026-11-28
- Question: W2 (0.3) está bloqueado por el GVE. ¿Qué hago ahora? a) adelantar W3 (0.4) con RAG-1 (troceado del canon en Chunk) y RAG-2 (interfaces Store y Embedder); b) barrido de los 3 leves de gworld/topology.py (MAP-3); c) esperar al GVE
- Recommendation: a: empezar 0.4 por RAG-1 y RAG-2, que no esperan a nadie (D7 permite un Embedder propio mientras tanto)
- Answer: a
- Answered: 2026-11-28

## Q-47
- Refs: W3
- Status: answered
- Asked: 2026-11-28
- Question: ¿Saco 0.3 sin W2, solo con MAP-6 y el barrido de topology.py?
- Recommendation: no; si se adelanta 0.4, el barrido de topology.py va dentro de 0.4
- Answer: no
- Answered: 2026-11-28

## Q-48
- Refs: RAG-3
- Status: answered
- Asked: 2026-11-28
- Question: grun ya publicó el protocolo como grun.lock/1 (solo cambia el campo schema; /0 queda superado y su test lo rechaza). ¿a) implemento /1; b) /0 como dice la ADR?
- Recommendation: a: grun.lock/1 (mismo flock y ruta; el registro escribe schema grun.lock/1) y se corrige ADR 0006 y el plan
- Answer: a
- Answered: 2026-11-28

## Q-49
- Refs: RAG-3
- Status: answered
- Asked: 2026-11-28
- Question: WMF cambió su modelo de embeddings por defecto a bge-m3 (1024 dims); nomic-embed-text (768) queda en evals viejas. ¿Modelo por defecto: a) bge-m3; b) nomic-embed-text como dice la ADR?
- Recommendation: a: bge-m3, que es el de WMF hoy (la ADR dice «el de WMF») y hace comparable RAG-5 con sus rag-casos; nomic-embed-text sigue valiendo pasándolo a mano
- Answer: a
- Answered: 2026-11-28

## Q-50
- Refs: RAG-3
- Status: answered
- Asked: 2026-11-28
- Question: ¿Cómo toma gworld el candado? a) implementación propia con fcntl.flock (stdlib) según el protocolo; b) importar grun como extra opcional
- Recommendation: a: candado propio con fcntl (stdlib) siguiendo el protocolo, sin depender de grun; fuera de POSIX, error claro
- Answer: a
- Answered: 2026-11-28

## Q-51
- Refs: RAG-4
- Status: answered
- Asked: 2026-11-29
- Question: ¿Qué hace index(canon) con un índice ya hecho? a) lo rehace entero y lo sustituye de golpe (Store.replace atómico); b) añade o sustituye por id sin borrar los fragmentos que ya no están; c) incremental: solo embebe los fragmentos nuevos
- Recommendation: a: index rehace el índice entero y lo cambia de golpe con un Store.replace (en SQLite, una transacción); así no quedan fragmentos de hechos borrados ni un índice a medias si falla, y reindexar con otro modelo es volver a indexar. Reutilizar vectores de fragmentos sin cambios queda para después
- Answer: a
- Answered: 2026-11-29

## Q-52
- Refs: RAG-4
- Status: answered
- Asked: 2026-11-29
- Question: ¿Cómo se fija la versión del modelo frente a un ollama pull a mitad? a) meta leído antes y después de indexar, fallo si cambia; retrieve lo lee una vez; b) caché de version por instancia del Embedder; c) leer /api/tags bajo el candado en cada embed
- Recommendation: a: leer embedder.meta antes y después de indexar y fallar si cambió; retrieve lo lee una vez y comprueba el índice antes de gastar GPU en la consulta. Queda una ventana pequeña (un ollama pull entre la lectura y el embed), apuntada como observación
- Answer: a
- Answered: 2026-11-29

## Q-53
- Refs: RAG-4
- Status: answered
- Asked: 2026-11-29
- Question: ¿Qué leves de RAG-3 entran en RAG-4? a) reentrada del candado, search en transacción y ROLLBACK guardado; b) solo la reentrada del candado; c) todos los leves de RAG-3
- Recommendation: a: entran la reentrada por hilo de machine_lock.hold, search en una transacción y el ROLLBACK solo con transacción activa en SqliteStore (son el camino de retrieve e index); los demás leves de RAG-3 siguen en pendientes
- Answer: a
- Answered: 2026-11-29

## Q-54
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Qué cuenta como acierto, si solo 2 de los 22 títulos esperados de rag-casos.jsonl (6 de 81 en rag-casos-b) casan con un encabezado del canon de docs/rpgtarkor? WMF compara títulos de loreChunks.ts, otro corpus. a) tabla de correspondencia título → fact_ids del canon, guardada en el repo; b) indexar el corpus de loreChunks de WMF tal cual (compara 1:1 con WMF, pero no mide nuestro canon); c) casos nuevos escritos sobre el canon
- Recommendation: a: una tabla título de WMF → ids de hecho del canon, guardada en el repo; un script propone las parejas por encabezado y texto, y la persona revisa las dudosas. Así se mide el canon que Tarkor consumirá en W6. Los casos sin pareja quedan fuera y se cuentan aparte
- Answer: a
- Answered: 2026-11-29

## Q-55
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Con qué forma sale la medida? a) JSON con la forma de rag-eval --json de WMF, para gve record; b) un formato propio gworld.rageval/0 con su esquema; c) solo el resumen por pantalla
- Recommendation: a: la misma forma que rag-eval --json de WMF (config con topK, trozo y modelo; casos con pregunta, esperados, devueltos y puesto), para que gve record --work/--reserve la lea sin cambios. Cada devuelto lleva su encabezado como titulo y el fact_id como campo extra
- Answer: a
- Answered: 2026-11-29

## Q-56
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Qué umbral decide RAG-5, si el GVE no tiene umbral absoluto? a) línea base propia en la primera pasada real, luego la regla de compare del GVE, y todos los casos con debe_pasar en el top 4; b) no quedar por debajo de WMF con bge-m3 (0,815/0,665 en work, 0,875 en reserva); c) umbral fijo de recall@4 ≥ 0,9
- Recommendation: a: con otro corpus, los números de WMF no son comparables. La primera pasada real con bge-m3 fija la línea base de gworld (recall@4 y MRR por lote, apuntada en el registro); desde ahí se aplica la regla de compare del GVE (no bajar MRR ni recall@4 en work, ni MRR en reserva). Sale con 1 si un caso con debe_pasar no queda en el top 4, como rag-eval. Los 0,815/0,665 de WMF se apuntan solo como referencia
- Answer: a
- Answered: 2026-11-29

## Q-57
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿De dónde se leen los casos y qué corre en CI? a) en su sitio, en WMF (wmf_dir()); lotes work y reserva como WMF; en CI, Embedder falso; la pasada real, pendiente de la persona; b) copiar los casos al repo como fixture; c) solo la pasada real, sin tests
- Recommendation: a: los casos se leen en su sitio, en la carpeta de WMF (wmf_dir(), como PCK-7, sin copiar contenido CC BY-NC-SA). work = rag-casos + rag-casos-b y reserva aparte, como WMF. En CI, tests con Embedder falso y un canon de prueba; la pasada real con Ollama y bge-m3 queda pendiente de la persona en su equipo
- Answer: a
- Answered: 2026-11-29

## Q-58
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Se corrige el plan, que da el GVE por «sin acceso»? a) sí, con el motivo real del bloqueo de CHK-1 (no hay batería de contradicciones); b) no, se deja para CHK-1
- Recommendation: a: sí. Corregir el plan (el GVE está en ../galivelop-evaluator) y apuntar que no tiene batería de contradicciones (narration.py solo mide cobertura de entidades, D19): CHK-1 sigue bloqueado por ese motivo, no por falta de acceso
- Answer: a
- Answered: 2026-11-29

## Q-59
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Cómo se revisa la propuesta de la tabla? Son 90 títulos: 7 seguros (encabezado igual), 48 con un candidato claro (≥ 30 puntos y el triple que el segundo) y 25 flojos (< 10 puntos). a) un subagente decide por el texto de cada fragmento y tú revisas los dudosos y una muestra; b) tú revisas los 83 no seguros; c) se aceptan los 7 seguros y los 48 claros, y los 25 flojos quedan sin pareja
- Recommendation: a: un subagente sonnet compara el texto de cada fragmento de loreChunks.ts de WMF con el de sus candidatos del canon y deja cada título como pareja (una o varias ubicaciones), sin pareja (el canon no lo trae) o dudoso, con una línea de motivo. Tú revisas solo los dudosos y una muestra de 10 de los demás; lo que corrijas en la muestra dice si hay que mirar el resto
- Answer: a
- Answered: 2026-11-29

## Q-60
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Cómo se evita que un hecho grande compartido infle el acierto? 11 títulos apuntan al mismo hecho de npcs.md, que da 20 fragmentos: una consulta sobre un personaje acierta con un fragmento de cualquier otro. a) ubicaciones con «trozo» literal, que el devuelto tiene que contener, en los hechos compartidos; b) se deja así y se mira el acierto por tipo de caso en la pasada real; c) dejar sin pareja los títulos que caen en un hecho compartido
- Recommendation: a: una ubicación puede llevar «trozo», un fragmento literal del texto del hecho; con él, un devuelto solo acierta si su texto lo contiene. Se usa en los hechos que comparten varios títulos y se trocean en muchos fragmentos (npcs.md: 11 títulos sobre 20 fragmentos; Orcos de razas.md: 4 sobre 16); un subagente rellena los trozos. Las demás ubicaciones siguen igual
- Answer: a
- Answered: 2026-12-03

## Q-61
- Refs: RAG-5
- Status: answered
- Asked: 2026-11-29
- Question: ¿Qué se hace con el único dudoso de la tabla, «Relaciones entre facciones de Berig (posturas iniciales y conflicto abierto)»? a) sin pareja; b) pareja con sus dos candidatos de facciones-diplomacia.md
- Recommendation: a: sin pareja. Queda fuera de la medida y se cuenta aparte: el canon solo trae el bando del conflicto, no la matriz de posturas, y con esos candidatos el caso premiaría hechos que no responden la pregunta
- Answer: a
- Answered: 2026-12-03

## Q-62
- Refs: RAG-5
- Status: answered
- Asked: 2026-12-03
- Question: Dudoso 1, «Relaciones entre facciones de Berig»: a) sin pareja (fuera de la medida, contado aparte) o b) aceptar los dos candidatos de facciones-diplomacia.md como pareja?
- Recommendation: a) sin pareja: el canon solo tiene el bando del conflicto, no la matriz de posturas; con esos candidatos el caso premiaría hechos que no responden
- Answer: a
- Answered: 2026-12-03

## Q-63
- Refs: RAG-5
- Status: answered
- Asked: 2026-12-03
- Question: Muestra de 10 parejas al azar (semilla 59) en la hoja de revisión: ¿están bien (ok) o cuáles corriges?
- Recommendation: ok, si al mirar las 10 parejas de la muestra (docs/records/rag-5-revision-tabla.md) ninguna está mal; si corriges 2 o más, reviso la tabla entera
- Answer: ok
- Answered: 2026-12-03

## Q-64
- Refs: RAG-5
- Status: answered
- Asked: 2026-12-03
- Question: Parejas débiles: a) quitar la 2 y dejar la 1, b) dejar las dos, c) quitar las dos?
- Recommendation: a) quitar la pareja 2 (Ciénaga Troncal: Lodo Negro, Holdo y tributo), que encaja a medias y sin trozo; dejar la 1 (tormenta magnética), que el trozo ya acota
- Answer: a
- Answered: 2026-12-03

## Q-65
- Refs: RAG-6
- Status: answered
- Asked: 2026-12-03
- Question: ¿Qué leves entran en RAG-6? a) los 4: (1) espacios en los encabezados normalizados, que cambia ids si algún encabezado del canon tiene espacios dobles; (2) _FENCE sin comilla invertida en el info string y '# #' sin dar un encabezado '#'; (3) .md sin distinguir mayúsculas, y canon_digest hashea solo lo que da hechos; (4) el grep de escrituras de tests/test_canon.py sin falsos positivos con open() de lectura y viendo shutil.copy*, os.replace, unlink, touch y os.open; b) solo (2), (3) y (4), y (1) sigue como pendiente; c) otra selección (di los números)
- Recommendation: a) entran los 4; el de los espacios solo si no cambia ningún id del mundo de ejemplo, de Tarkor ni de la tabla de RAG-5 (lo compruebo con un test antes de tocar nada)
- Answer: a
- Answered: 2026-12-03

## Q-66
- Refs: RAG-5
- Status: answered
- Asked: 2026-12-03
- Question: Línea base de RAG-5 con bge-m3 (digest 79076464…, top 4, trozo 200): work n=466 recall@4 0,532 MRR 0,405 (6 sin pareja); reserva n=40 recall@4 0,425 MRR 0,350. Muy por debajo de la referencia de WMF (0,815 / 0,665; reserva 0,875). ¿a) apuntarla tal cual como línea base y cerrar RAG-5, o b) no cerrar y estudiar antes la diferencia?
- Recommendation: a) se apunta tal cual como línea base de gworld (Q-56 lo fija así) y la diferencia con WMF se abre como tarea aparte; los 6 debe_pasar quedan apuntados como fallos conocidos
- Answer: a
- Answered: 2026-12-03

## Q-67
- Refs: RAG-5
- Status: answered
- Asked: 2026-12-03
- Question: La orden sale con 1: 6 casos con debe_pasar quedan fuera del top 4 (lugar-acampar, p272-ulkha-maktor, su -compuesta y -en, a-hagar-kiugh-del-clan-helsig-amigo-de-gor-1 y su -en). ¿a) tarea nueva para estudiarlos (tabla o recuperación), o b) quitarles debe_pasar en gworld?
- Recommendation: a) investigar primero los 6 debe_pasar en una tarea nueva (RAG-7), sin tocar la línea base; la orden sigue saliendo con 1 hasta entonces
- Answer: a
- Answered: 2026-12-03

## Q-68
- Refs: RAG-7
- Status: answered
- Asked: 2026-12-03
- Question: Hagar (×2) y Maktor (×3) fallan porque la tabla solo admite una sección y los devueltos del top 4 también responden. Propuesta de parejas nuevas: «Hagar Kiugh, del Clan Helsig» → clanes-orcos.md > Clan Helsig (trozo «forjó una amistad real con un orco de la tribu») y personajes.md > 5. ORCOS — Gorhorn (trozo «con quien entabló amistad durante esos 3 meses»); «Clan Maktor — aniquilado dos veces» → clanes-orcos.md > Historia profunda > El primer golpe (sin trozo) y > Clan Serhu (trozo «aniquilaban lo que quedaba de los Maktor»). ¿a) añadirlas, b) añadir solo algunas (di cuáles), c) no tocar la tabla y llevar los 5 a RAG-8?
- Recommendation: a) se amplía la tabla con trozo (acotado a lo que responde, no a la sección entera); con eso pasan los 5 casos y la línea base solo puede subir. La revisas tú antes de medir
- Answer: a
- Answered: 2026-12-03

## Q-69
- Refs: RAG-7
- Status: answered
- Asked: 2026-12-03
- Question: lugar-acampar falla por recuperación: el texto de La Hondonada del Eco no contiene ni «Hondonada» ni «acampar» (solo el encabezado, que no se embebe). Embeber encabezados lo arregla pero no mejora el total (ruta entera: work 0,532 igual y reserva 0,425→0,400; solo el último: work 0,521 y rompe 3 debe_pasar). ¿a) dejarlo como fallo conocido y llevarlo a RAG-8, b) seguir probando variantes en RAG-7 (p. ej. encabezado solo en hechos cortos), c) otra?
- Recommendation: a) acampar se queda como fallo conocido y pasa a RAG-8 junto con el troceo de npcs.md; RAG-7 se cierra con la orden saliendo con 1 solo por ese caso (cambia su criterio de aceptación)
- Answer: a
- Answered: 2026-12-03

## Q-70
- Refs: RAG-7
- Status: answered
- Asked: 2026-12-03
- Question: ¿La 0.4 (W3 RAG) va a main a) antes de seguir con RAG-7, b) al cerrar RAG-7, o c) después de RAG-8?
- Recommendation: b) la 0.4 va a main al cerrar RAG-7, antes de RAG-8: RAG-8 es una investigación abierta y no tiene por qué retener lo ya revisado
- Answer: b
- Answered: 2026-12-03

## Q-71
- Refs: RAG-7
- Status: answered
- Asked: 2026-12-04
- Question: Retro de la 0.4 (docs/records/retro-2026-12-04-0-4-rag.md): a) aplicar 1 (regla de revisión en gw-selector.md) y 2 (notas de gw-opt-tokens), 3 y 4 al flujo y barrido RAG-9; b) otra selección; c) rechazar?
- Recommendation: a: aplicar 1 y 2, mandar 3 y 4 al flujo y abrir RAG-9
- Answer: a
- Answered: 2026-12-04

## Q-72
- Refs: RAG-7
- Status: answered
- Asked: 2026-12-04
- Question: ¿Con qué versión va la 0.4 a main? a) 0.4.0 con notas en docs/releases/v0.4.0.md; b) 0.3.0; c) sin subir versión (se queda 0.2.0)
- Recommendation: a: 0.4.0 (sigue la numeración del plan; la 0.3 queda pendiente)
- Answer: a
- Answered: 2026-12-04

## Q-73
- Refs: RAG-7
- Status: answered
- Asked: 2026-12-04
- Question: Hubo medidas con un modelo de IA local (bge-m3): a) lanzas /gw-opt-ai antes del PR; b) se sigue sin ella
- Recommendation: b: seguir sin ella; la 0.4 solo cambió la tabla de evaluación desde la última medida
- Answer: b
- Answered: 2026-12-04

## Q-74
- Refs:
- Status: answered
- Asked: 2026-12-09
- Question: Lo público (README, pyproject, notas de release): a) solo inglés; b) inglés primero y una copia en español (README.es.md)
- Recommendation: a: solo inglés; la documentación interna (bitácora, plan, ADR, tareas) sigue en español
- Answer: a
- Answered: 2026-12-09

## Q-75
- Refs:
- Status: answered
- Asked: 2026-12-09
- Question: Títulos y descripciones de PR, y mensajes de commit: a) PR en inglés, commits en español; b) PR y commits en inglés; c) todo sigue en español
- Recommendation: a: los PR y las releases nuevas en inglés; los commits siguen en español, como la bitácora
- Answer: a
- Answered: 2026-12-09

## Q-76
- Refs:
- Status: answered
- Asked: 2026-12-09
- Question: Releases ya publicadas (v0.1.0, v0.2.0): a) traducir su título y sus notas en GitHub; b) dejarlas como están y solo las nuevas en inglés
- Recommendation: a: sí, traducir títulos y notas de v0.1.0 y v0.2.0 en GitHub
- Answer: a
- Answered: 2026-12-09
