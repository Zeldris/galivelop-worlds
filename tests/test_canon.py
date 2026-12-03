import os
import ast
import re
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

_WRITE_ATTRS = {"write_text", "write_bytes", "unlink", "touch", "mkdir", "makedirs", "rmtree",
                "copy2", "copyfile", "copyfileobj", "copymode", "copystat", "copytree",
                "rmdir", "removedirs", "truncate", "symlink_to", "hardlink_to", "chmod"}
# Nombres que también tiene ``str`` o un almacén propio: solo cuentan sobre ``os``/``shutil``.
_WRITE_ATTRS_MODULE = {"replace", "rename", "copy", "move", "remove"}
# Módulos que escriben a propósito, con su motivo (fuera del canon, que es de solo lectura).
_WRITES_ALLOWED = {"machine_lock.py": "fichero de cerrojo en el estado de la máquina, nunca en el canon"}


def write_calls(code: str) -> list[int]:
    """Líneas de las llamadas que escriben en disco (AST: no mira comentarios ni cadenas)."""
    def writes_mode(call: ast.Call, pos: int) -> bool:
        mode = call.args[pos] if len(call.args) > pos else next(
            (k.value for k in call.keywords if k.arg == "mode"), None)
        if mode is None:
            return False
        if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
            return any(c in mode.value for c in "wax+")
        return True  # modo no literal: no se puede garantizar que sea de lectura

    hits = []
    for node in ast.walk(ast.parse(code)):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Name) and f.id == "open":
            bad = writes_mode(node, 1)
        elif isinstance(f, ast.Attribute) and f.attr == "open":
            # os.open(path, flags): cualquier llamada; Path.open(mode) / io.open(path, mode)
            if isinstance(f.value, ast.Name) and f.value.id == "os":
                bad = True
            elif isinstance(f.value, ast.Name) and f.value.id in {"io", "codecs"}:
                bad = writes_mode(node, 1)
            else:
                bad = writes_mode(node, 0)
        elif isinstance(f, ast.Attribute):
            bad = f.attr in _WRITE_ATTRS or (
                f.attr in _WRITE_ATTRS_MODULE and isinstance(f.value, ast.Name) and f.value.id in {"os", "shutil"}
            ) or (f.attr in {"replace", "rename"} and len(node.args) + len(node.keywords) == 1
                  and not (isinstance(f.value, ast.Constant) or isinstance(f.value, ast.JoinedStr)))
        else:
            bad = False
        if bad:
            hits.append(node.lineno)
    return hits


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
        # Invariante 4: ningún módulo del kit escribe en disco. Cuando un
        # módulo tenga que escribir artefactos derivados, se añade aquí con su motivo.
        root = Path(__file__).resolve().parent.parent / "gworld"
        for src in sorted(root.rglob("*.py")):
            if src.name in _WRITES_ALLOWED:
                continue
            with self.subTest(module=str(src.relative_to(root))):
                self.assertEqual(write_calls(src.read_text(encoding="utf-8")), [])

    def test_write_detector_sees_writes(self):
        for code in ("open(p, 'w')", "open(p, mode='a+')", "os.open(p, 1)", "shutil.copyfile(a, b)",
                     "shutil.copytree(a, b)", "os.replace(a, b)", "os.rename(a, b)", "p.unlink()",
                     "p.touch()", "p.mkdir()", "shutil.rmtree(p)", "p.write_text('x')",
                     "p.write_bytes(b'x')", "p.open('wb')", "p.replace(q)", "p.rename(q)", "shutil.move(a, b)"):
            with self.subTest(code=code):
                self.assertEqual(len(write_calls(code)), 1, code)

    def test_write_detector_ignores_reads(self):
        code = "open(p)\nopen(p, 'rb')\nopen(p, mode='r')\np.read_bytes()\n'a'.replace('a', 'b')\ns.replace('a', 'b')\n# open(p, 'w')\ns = \"open(p, 'w')\""
        self.assertEqual(write_calls(code), [])

    def test_heading_whitespace_collapsed(self):
        (self.canon / "x.md").write_bytes(b"# A   B\t C\nhola\n")
        (self.canon / "y.md").write_bytes(b"# A B C\nhola\n")
        fx = [f for f in read_facts(self.canon) if f.file == "x.md"]
        fy = [f for f in read_facts(self.canon) if f.file == "y.md"]
        self.assertEqual(fx[0].headings, ("A B C",))
        self.assertEqual([f.headings for f in fx], [f.headings for f in fy])

    def test_backtick_fence_with_backtick_info_is_not_a_fence(self):
        (self.canon / "x.md").write_bytes(b"# T\n``` a`b\n# Real\ntexto\n")
        facts = [f for f in read_facts(self.canon) if f.file == "x.md"]
        self.assertEqual([f.headings for f in facts], [("T",), ("Real",)])
        # con info string sin comilla invertida, sigue siendo cerca
        (self.canon / "x.md").write_bytes(b"# T\n```py\n# no\n```\nfin\n")
        facts = [f for f in read_facts(self.canon) if f.file == "x.md"]
        self.assertEqual([f.headings for f in facts], [("T",)])

    def test_hash_hash_is_empty_heading(self):
        (self.canon / "x.md").write_bytes(b"# T\n# #\ntexto\n## ##\notro\n")
        facts = [f for f in read_facts(self.canon) if f.file == "x.md"]
        self.assertEqual([f.headings for f in facts], [("",), ("", "")])

    def test_md_extension_case_insensitive(self):
        (self.canon / "m.MD").write_bytes(b"# M\nhola\n")
        (self.canon / "n.Md").write_bytes(b"# N\nhola\n")
        files = {f.file for f in read_facts(self.canon)}
        self.assertTrue({"m.MD", "n.Md"} <= files)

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
