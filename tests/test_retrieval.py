"""RAG-4: ``index`` y ``retrieve`` sobre ``Store`` y ``Embedder``."""

import os
import tempfile
import unittest

from gworld.canon import Fact
from gworld.rag import (EmbedError, Embedder, EmptyIndexError, IndexMeta, IndexMismatchError, RagError, StoreError)
from gworld.retrieval import index, retrieve
from gworld.sqlite_store import SqliteStore
from tests.test_rag import MemStore


def fact(i: str, text: str) -> Fact:
    return Fact(id=f"fact:{i}", file="f.md", headings=("H",), text=text, sha256="sha256:" + i)


class CountingEmbedder(Embedder):
    """Un vector por texto según palabras clave; cuenta las llamadas a ``embed``."""

    def __init__(self, model="m", version="1", fail_on_call=None, change_after_first=None):
        self._model, self._version = model, version
        self.calls = []
        self.fail_on_call = fail_on_call
        self.change_after_first = change_after_first

    model = property(lambda self: self._model)
    version = property(lambda self: self._version)

    def embed(self, texts):
        self.calls.append(list(texts))
        if self.fail_on_call is not None and len(self.calls) == self.fail_on_call:
            raise EmbedError("GPU caída")
        if self.change_after_first is not None and len(self.calls) == 1:
            self._version = self.change_after_first
        return [(1.0 if "gato" in t else 0.0, 1.0 if "perro" in t else 0.0, 0.1) for t in texts]


FACTS = [fact("1", "el gato duerme"), fact("2", "el perro ladra"), fact("3", "el gato y el perro")]


class IndexTest(unittest.TestCase):
    def test_guarda_todos_los_fragmentos(self):
        store, emb = MemStore(), CountingEmbedder()
        self.assertEqual(index(FACTS, store, emb), 3)
        self.assertEqual(len(store.rows), 3)
        self.assertEqual(store.meta(), IndexMeta("m", "1"))

    def test_segundo_index_con_menos_hechos_no_deja_los_viejos(self):
        store, emb = MemStore(), CountingEmbedder()
        index(FACTS, store, emb)
        self.assertEqual(index(FACTS[:1], store, emb), 1)
        self.assertEqual({c.fact_id for c, _ in store.rows.values()}, {"fact:1"})

    def test_otro_modelo_reindexa(self):
        store = MemStore()
        index(FACTS, store, CountingEmbedder())
        index(FACTS, store, CountingEmbedder(version="2"))
        self.assertEqual(store.meta(), IndexMeta("m", "2"))

    def test_por_lotes(self):
        emb = CountingEmbedder()
        index(FACTS, MemStore(), emb, batch_size=2)
        self.assertEqual([len(c) for c in emb.calls], [2, 1])

    def test_batch_size_malo(self):
        for bad in (0, -1, True, 1.5, "2"):
            with self.subTest(bad=bad), self.assertRaises(RagError) as cm:
                index(FACTS, MemStore(), CountingEmbedder(), batch_size=bad)
            self.assertIn("batch_size", str(cm.exception))

    def test_fallo_del_embedder_a_mitad_deja_el_indice_anterior(self):
        store = MemStore()
        index(FACTS, store, CountingEmbedder())
        antes = dict(store.rows)
        with self.assertRaises(EmbedError) as cm:
            index([fact("9", "otro gato"), fact("8", "otro perro")], store, CountingEmbedder(fail_on_call=2),
                  batch_size=1)
        self.assertIn("GPU caída", str(cm.exception))
        self.assertEqual(store.rows, antes)
        self.assertEqual(store.meta(), IndexMeta("m", "1"))

    def test_meta_que_cambia_durante_index_deja_el_indice_anterior(self):
        store = MemStore()
        index(FACTS, store, CountingEmbedder())
        antes = dict(store.rows)
        with self.assertRaises(IndexMismatchError) as cm:
            index(FACTS[:2], store, CountingEmbedder(change_after_first="2"), batch_size=1)
        self.assertIn("vuelve a indexar", str(cm.exception))
        self.assertEqual(store.rows, antes)
        self.assertEqual(store.meta(), IndexMeta("m", "1"))

    def test_canon_vacio_deja_el_indice_sin_meta(self):
        store = MemStore()
        index(FACTS, store, CountingEmbedder())
        self.assertEqual(index([], store, CountingEmbedder()), 0)
        self.assertIsNone(store.meta())


class RetrieveTest(unittest.TestCase):
    def setUp(self):
        self.store = MemStore()
        index(FACTS, self.store, CountingEmbedder())

    def test_devuelve_los_k_mas_cercanos_en_orden_con_fact_id(self):
        emb = CountingEmbedder()
        hits = retrieve("un gato", 2, self.store, emb)
        self.assertEqual([h.chunk.fact_id for h in hits], ["fact:1", "fact:3"])
        self.assertGreater(hits[0].score, hits[1].score)
        self.assertEqual(emb.calls, [["un gato"]])

    def test_otro_modelo_o_version_pide_reindexar_sin_embeber(self):
        for emb in (CountingEmbedder(version="2"), CountingEmbedder(model="otro")):
            with self.subTest(version=emb.version, model=emb.model), self.assertRaises(IndexMismatchError) as cm:
                retrieve("gato", 1, self.store, emb)
            self.assertIn("reindexa", str(cm.exception))
            self.assertEqual(emb.calls, [])

    def test_fallos_de_argumentos_y_de_indice_vacio_no_embeben(self):
        casos = (
            (self.store, "", 1, RagError, "consulta"),
            (self.store, "   ", 1, RagError, "consulta"),
            (self.store, None, 1, RagError, "consulta"),
            (self.store, "gato", 0, StoreError, "mayor que 0"),
            (self.store, "gato", True, StoreError, "mayor que 0"),
            (MemStore(), "gato", 1, EmptyIndexError, "index()"),
        )
        for store, query, k, exc, msg in casos:
            emb = CountingEmbedder()
            with self.subTest(query=query, k=k), self.assertRaises(exc) as cm:
                retrieve(query, k, store, emb)
            self.assertIn(msg, str(cm.exception))
            self.assertEqual(emb.calls, [])

    def test_k_malo_gana_al_indice_vacio(self):
        emb = CountingEmbedder()
        with self.assertRaises(StoreError):
            retrieve("gato", 0, MemStore(), emb)
        self.assertEqual(emb.calls, [])

    def test_indice_vacio_es_error_de_rag(self):
        self.assertTrue(issubclass(EmptyIndexError, RagError))


class RetrieveSqliteTest(unittest.TestCase):
    def test_de_punta_a_punta_en_sqlite(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        with SqliteStore(os.path.join(d.name, "r.sqlite")) as s:
            index(FACTS, s, CountingEmbedder())
            index(FACTS[1:], s, CountingEmbedder())
            hits = retrieve("perro", 5, s, CountingEmbedder())
            self.assertEqual({h.chunk.fact_id for h in hits}, {"fact:2", "fact:3"})
            self.assertEqual(hits[0].chunk.fact_id, "fact:2")


class ImportTest(unittest.TestCase):
    def test_importar_no_trae_fuera_de_stdlib(self):
        import subprocess
        import sys
        code = ("import sys, gworld.retrieval;"
                "bad = [m for m in sys.modules if m.split('.')[0] in ('grun','requests','numpy','psycopg','psycopg2','pgvector')];"
                "assert not bad, bad")
        r = subprocess.run([sys.executable, "-c", code], cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
