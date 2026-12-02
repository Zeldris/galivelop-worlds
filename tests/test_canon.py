import ast
import os
import shutil
import stat
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from gworld.canon import canon_index, normalize, read_facts
from gworld.pack import PackError, load_pack
from tests.test_pack import make

DOC = b"""intro

# Reino
Texto del reino.

## Ciudad
Una ciudad.

## Ciudad
Otra ciudad.

## Ciudad
Una ciudad.
"""


_WRITE_METHODS = {"write_text", "write_bytes", "unlink", "touch"}  # métodos de Path, cualquier dueño
_WRITE_FUNCS = {"os": {"replace", "rename", "remove", "unlink", "open"},
                "shutil": {"copy", "copy2", "copyfile", "copyfileobj", "copytree", "move", "rmtree"}}


def write_calls(code: str) -> list[int]:
    """Líneas de las llamadas que escriben: open con modo de escritura, os.open, shutil, etc."""
    found = []
    for node in ast.walk(ast.parse(code)):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        name = fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else ""
        owner = fn.value.id if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) else ""
        if name == "open" and owner != "os":
            # open(file, mode) y io.open(file, mode) llevan el modo en segundo lugar; Path.open(mode), en primero
            pos = 0 if isinstance(fn, ast.Attribute) and owner not in {"io", "codecs"} else 1
            mode = node.args[pos] if len(node.args) > pos else next(
                (k.value for k in node.keywords if k.arg == "mode"), None)
            if mode is not None and not (isinstance(mode, ast.Constant) and isinstance(mode.value, str)
                                         and not set(mode.value) & set("wax+")):
                found.append(node.lineno)
        elif name in _WRITE_METHODS or name in _WRITE_FUNCS.get(owner, ()):
            found.append(node.lineno)
    return found


class CanonTest(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.d = Path(self._t.name)
        self.canon = self.d / "canon"
        self.canon.mkdir()
        (self.canon / "a.md").write_bytes(DOC)
        (self.canon / "sub").mkdir()
        (self.canon / "sub" / "b.md").write_bytes(b"# B\nhola\n")

    def ids(self, path=None):
        return {(f.file, f.headings, f.text): f.id for f in read_facts(path or self.canon)}

    def test_sections(self):
        facts = read_facts(self.canon)
        self.assertEqual([(f.file, f.headings) for f in facts], [
            ("a.md", ()), ("a.md", ("Reino",)), ("a.md", ("Reino", "Ciudad")),
            ("a.md", ("Reino", "Ciudad")), ("a.md", ("Reino", "Ciudad")), ("sub/b.md", ("B",))])
        self.assertEqual(facts[1].text, "Texto del reino.")

    def test_stable_ids_invariant5(self):
        self.assertEqual(self.ids(), self.ids())

    def test_edit_changes_only_that_section(self):
        before = self.ids()
        cp = self.d / "copy"
        shutil.copytree(self.canon, cp)
        p = cp / "a.md"
        p.write_bytes(p.read_bytes().replace(b"Texto del reino.", b"Texto cambiado."))
        after = self.ids(cp)
        changed = {k for k in after if after[k] != before.get(k)}
        self.assertEqual(len(changed), 1)
        (k,) = changed
        self.assertEqual(k[1], ("Reino",))
        unchanged = {k: v for k, v in after.items() if k not in changed}
        self.assertTrue(all(before[k] == v for k, v in unchanged.items()))

    def test_duplicate_headings_distinct_ids(self):
        ids = [f.id for f in read_facts(self.canon) if f.headings == ("Reino", "Ciudad")]
        self.assertEqual(len(ids), 3)
        self.assertEqual(len(set(ids)), 3)  # incluso con el mismo texto (1.ª y 3.ª)

    def test_headings_in_code_ignored(self):
        (self.canon / "c.md").write_bytes(b"# T\n```\n# no\n```\n~~~\n## tampoco\n~~~\nfin\n")
        facts = [f for f in read_facts(self.canon) if f.file == "c.md"]
        self.assertEqual([f.headings for f in facts], [("T",)])
        self.assertIn("# no", facts[0].text)
        self.assertIn("fin", facts[0].text)

    def test_normalize(self):
        self.assertEqual(normalize("a \t b  \r\n\r\n\r\n\r\n c \r"), "a b\n\nc")
        (self.canon / "w.md").write_bytes(b"# X\r\nuno   dos\r\n")
        (self.d / "o").mkdir()
        (self.d / "o" / "w.md").write_bytes(b"# X\nuno dos")
        self.assertEqual({f.id for f in read_facts(self.canon / "w.md")},
                         {f.id for f in read_facts(self.d / "o" / "w.md")})

    def test_read_only_invariant4(self):
        before = self.ids()
        for p in [*self.canon.rglob("*"), self.canon]:
            p.chmod(p.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
        try:
            self.assertEqual(self.ids(), before)
        finally:
            for p in [self.canon, *self.canon.rglob("*")]:
                p.chmod(p.stat().st_mode | stat.S_IWUSR)

    def test_no_write_modes_in_module(self):
        # Invariante 4: ningún módulo del kit escribe en disco. Cuando un módulo tenga
        # que escribir artefactos derivados, se añade aquí con su motivo.
        root = Path(__file__).resolve().parent.parent / "gworld"
        allowed = {"machine_lock.py"}  # abre el archivo de candado (os.open O_RDWR|O_CREAT), no el canon
        for src in sorted(root.rglob("*.py")):
            if src.name in allowed:
                continue
            with self.subTest(module=str(src.relative_to(root))):
                self.assertEqual(write_calls(src.read_text(encoding="utf-8")), [])

    def test_write_detector_sees_writes(self):
        bad = ("import shutil, os\n"
               "open('a', 'w')\nopen('a', mode='ab')\nopen('a', 'r+')\n"
               "shutil.copyfile(1, 2)\nos.replace(1, 2)\np.unlink()\np.touch()\n"
               "os.open('a', 1)\np.write_text('x')\np.write_bytes(b'')\n"
               "p.open('w')\nPath('a').open('a')\nio.open('a', 'w')\n")
        self.assertEqual(len(write_calls(bad)), 13)
        self.assertEqual(write_calls("open('a')\nopen('a', 'rb')\nopen('a', mode='r')\nx.read_bytes()\n"
                                     "p.open()\np.open('rb')\nio.open('a', 'r')\n"), [])

    def test_heading_spaces_normalized(self):
        a = self.ids_of(b"# A   B\nx\n")
        self.assertEqual(a, self.ids_of(b"# A B\nx\n"))
        self.assertEqual(a[0].headings, ("A B",))

    def test_backtick_info_string_does_not_open_fence(self):
        (self.canon / "f.md").write_bytes(b"# T\n```a`b\n## real\n~~~a`b\n# oculto\n~~~\n")
        f = [f for f in read_facts(self.canon) if f.file == "f.md"]
        self.assertEqual([x.headings for x in f], [("T",), ("T", "real")])
        self.assertIn("# oculto", f[1].text)

    def test_closing_sequence_alone(self):
        (self.canon / "h.md").write_bytes(b"# #\na\n## ##\nb\n# c #\nd\n# e#\nf\n")
        f = [f for f in read_facts(self.canon) if f.file == "h.md"]
        self.assertEqual([x.headings for x in f], [("",), ("", ""), ("c",), ("e#",)])

    def test_uppercase_extension_not_a_fact_source(self):
        (self.canon / "U.MD").write_bytes(b"# U\nhola\n")
        self.assertIn("U.MD", [f.file for f in read_facts(self.canon)])

    def ids_of(self, data):
        (self.canon / "z.md").write_bytes(data)
        return [f for f in read_facts(self.canon) if f.file == "z.md"]

    def test_index_valid(self):
        make(self.d, canon_files={"a.md": DOC, "sub/b.md": b"# B\nhola\n"})
        idx = canon_index(load_pack(self.d))
        self.assertEqual(idx["kind"], "gworld.canon/0")
        self.assertEqual(len(idx["facts"]), 6)
        self.assertRegex(idx["facts"][0]["id"], r"^fact:[0-9a-f]{32}$")

    def test_bad_encoding_reason(self):
        (self.canon / "x.md").write_bytes(b"\xff\xfe")
        with self.assertRaises(PackError) as cm:
            read_facts(self.canon)
        self.assertEqual(cm.exception.code, "bad_encoding")
        self.assertIn("no es UTF-8", str(cm.exception))

    def test_fact_ids_unambiguous(self):
        (self.canon / "x.md").write_bytes("texto\n\n#\ntexto\n".encode())
        ids = [f.id for f in read_facts(self.canon) if f.file == "x.md"]
        self.assertEqual(len(ids), 2)
        self.assertEqual(len(set(ids)), 2)

    def test_bom_ignored(self):
        (self.canon / "x.md").write_bytes(b"# T\nhola\n")
        a = tuple(f for f in read_facts(self.canon) if f.file == "x.md")
        (self.canon / "x.md").write_bytes(b"\xef\xbb\xbf# T\nhola\n")
        self.assertEqual(tuple(f for f in read_facts(self.canon) if f.file == "x.md"), a)
        self.assertEqual(a[0].headings, ("T",))

    def test_index_rejects_changed_canon(self):
        make(self.d, canon_files={"a.md": b"# A\nhola\n"})
        pack = load_pack(self.d)
        (self.d / "canon" / "a.md").write_bytes(b"# A\ncambiado\n")
        with self.assertRaises(PackError) as cm:
            canon_index(pack)
        self.assertEqual(cm.exception.code, "canon_hash")
        self.assertIn("huella del canon", str(cm.exception))

    def test_unreadable_subdir_raises(self):
        err = OSError(13, "Permission denied", str(self.canon / "sub"))

        def fake_walk(top, followlinks=False, onerror=None):
            onerror(err)
            return iter(())
        with mock.patch("gworld.canon.os.walk", fake_walk):
            with self.assertRaises(PackError) as cm:
                read_facts(self.canon)
        self.assertEqual(cm.exception.code, "unreadable")
        self.assertIn("Permission denied", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
