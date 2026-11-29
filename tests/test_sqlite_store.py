"""RAG-3: ``SqliteStore`` pasa el contrato, persiste y pide reindexar con otro modelo."""

import os
import sqlite3
import tempfile
import unittest
from unittest import mock

from gworld.rag import IndexMismatchError, StoreError
from gworld.sqlite_store import SqliteStore
from tests.store_contract import M1, M2, StoreContract, chunk


class SqliteStoreContractTest(StoreContract, unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = os.path.join(d.name, "rag.sqlite")

    def make_store(self):
        s = SqliteStore(self.path)
        self.addCleanup(s.close)
        return s


class SqlitePersistenceTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = os.path.join(d.name, "rag.sqlite")

    def test_persiste_entre_aperturas_con_meta(self):
        with SqliteStore(self.path) as s:
            s.add(M1, [chunk("a", 3)], [(0.5, 0.25)])
        with SqliteStore(self.path) as s:
            self.assertEqual((s.meta(), s.dimension()), (M1, 2))
            (hit,) = s.search(M1, (0.5, 0.25), 1)
            self.assertEqual(hit.chunk, chunk("a", 3))
            with self.assertRaises(IndexMismatchError) as cm:
                s.search(M2, (0.5, 0.25), 1)
            self.assertIn("reindexa", str(cm.exception))

    def test_add_fallido_no_deja_meta_a_medias(self):
        with SqliteStore(self.path) as s:
            with self.assertRaises(StoreError):
                s.add(M1, [chunk("a")], [])
        with SqliteStore(self.path) as s:
            self.assertIsNone(s.meta())

    def test_fallo_a_mitad_de_add_revierte_todo(self):
        with SqliteStore(self.path) as s:
            bad = chunk("b")
            object.__setattr__(bad, "text", object())  # tipo que sqlite3 no sabe guardar: falla en la 2.ª fila
            with self.assertRaises(sqlite3.ProgrammingError) as cm:
                s.add(M1, [chunk("a"), bad], [(1.0, 0.0), (0.0, 1.0)])
            self.assertIn("not supported", str(cm.exception))
            self.assertIsNone(s.meta())
            self.assertEqual(s._db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0], 0)

    def test_replace_a_medias_revierte_todo(self):
        with SqliteStore(self.path) as s:
            s.add(M1, [chunk("a")], [(1.0, 0.0)])
            bad = chunk("b")
            object.__setattr__(bad, "text", object())
            with self.assertRaises(sqlite3.ProgrammingError):
                s.replace(M2, [chunk("c"), bad], [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0)])
            self.assertEqual((s.meta(), s.dimension()), (M1, 2))
            self.assertEqual([h.chunk.id for h in s.search(M1, (1.0, 0.0), 5)], ["chunk:a"])

    def test_rollback_no_tapa_el_error_si_sqlite_ya_revirtio(self):
        with SqliteStore(self.path) as s:
            def fn():
                s._db.execute("ROLLBACK")  # como SQLITE_FULL: la transacción ya no existe
                raise RuntimeError("error real")

            with self.assertRaises(RuntimeError) as cm:
                s._transaction("BEGIN IMMEDIATE", fn)
            self.assertEqual(str(cm.exception), "error real")

    def test_search_comprueba_y_lee_en_la_misma_transaccion(self):
        with SqliteStore(self.path) as s:
            s.add(M1, [chunk("a")], [(1.0, 0.0)])
            vistos = []
            real = s.check_search

            def espia(*args):
                vistos.append(s._db.in_transaction)
                return real(*args)

            s.check_search = espia
            s.search(M1, (1.0, 0.0), 1)
            self.assertEqual(vistos, [True])
            self.assertFalse(s._db.in_transaction)
            with self.assertRaises(StoreError):
                s.search(M1, (1.0, 0.0), 0)
            self.assertFalse(s._db.in_transaction)

    def test_si_falla_el_esquema_se_cierra_la_conexion(self):
        conexion = mock.MagicMock()
        conexion.executescript.side_effect = sqlite3.OperationalError("disco lleno")
        with mock.patch.object(sqlite3, "connect", return_value=conexion):
            with self.assertRaises(sqlite3.OperationalError):
                SqliteStore(self.path)
        conexion.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
