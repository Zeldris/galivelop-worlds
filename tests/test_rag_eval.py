"""RAG-5: ``gworld.rag_eval``, ``tools.rag_eval`` y ``tools.rag_mapa`` con un ``Embedder`` falso."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gworld.canon import read_facts
from gworld.rag import EmbedError, Embedder, RagError
from gworld.rag_eval import evaluate, load_cases, load_mapping, resolve
from gworld.retrieval import index
from tests.test_rag import MemStore
from tests.wmf import ROOT, wmf_dir
from tools import rag_eval as tool
from tools import rag_mapa

FIX = Path(__file__).resolve().parent / "fixtures" / "rag_eval"
WORDS = ("gato", "perro", "luna", "sol", "alumbra")


class WordEmbedder(Embedder):
    """Un vector por texto: cuántas veces sale cada palabra clave (más una constante para que no sea nulo)."""
    model, version = "palabras", "1"

    def __init__(self):
        self.queries = []

    def embed(self, texts):
        self.queries.extend(texts)
        return [tuple(float(t.lower().count(w)) for w in WORDS) + (0.01,) for t in texts]


class BrokenEmbedder(WordEmbedder):
    def embed(self, texts):
        raise EmbedError("Ollama no responde")


def setup(k=4, files=("casos.jsonl",), mapping="mapa.json"):
    facts = read_facts(FIX / "canon")
    emb = WordEmbedder()
    store = MemStore()
    index(facts, store, emb)
    cases = [c for f in files for c in load_cases(FIX / f)]
    return evaluate(cases, load_mapping(FIX / mapping), facts, store, emb, k=k), emb


def by_id(out):
    return {c["id"]: c for c in out["casos"]}


class EvaluateTest(unittest.TestCase):
    def test_puesto_recall_y_mrr(self):
        out, _ = setup()
        cases = by_id(out)
        self.assertEqual(cases["gato"]["puesto"], 1)
        self.assertEqual(cases["sol"]["puesto"], 1)
        self.assertEqual(cases["luna"]["puesto"], 1)
        s = out["resumen"]
        self.assertEqual((s["n"], s["k"], s["recall"], s["mrr"]), (3, 4, 1.0, 1.0))
        self.assertEqual(s["fallan_obligatorios"], ["dragon"])  # obligatorio sin pareja

    def test_fuera_del_top_k_es_null_y_cuenta_cero(self):
        extra = dict(load_cases(FIX / "casos.jsonl")[0], id="x", esperados=["Amanecer"])
        facts = read_facts(FIX / "canon")
        emb, store = WordEmbedder(), MemStore()
        index(facts, store, emb)
        out = evaluate([extra], load_mapping(FIX / "mapa.json"), facts, store, emb, k=1)
        self.assertIsNone(out["casos"][0]["puesto"])
        self.assertEqual(out["resumen"]["recall"], 0.0)
        self.assertEqual(out["resumen"]["mrr"], 0.0)
        self.assertEqual(out["resumen"]["fallan_obligatorios"], ["x"])

    def test_mrr_con_puesto_segundo(self):
        facts = read_facts(FIX / "canon")
        emb, store = WordEmbedder(), MemStore()
        index(facts, store, emb)
        # el perro (primero) no es lo esperado; lo esperado, la luna, sale segunda
        case = {"id": "p", "pregunta": "perro luna", "esperados": ["Luna llena"], "debe_pasar": False}
        out = evaluate([case], load_mapping(FIX / "mapa.json"), facts, store, emb, k=4)
        rank = out["casos"][0]["puesto"]
        self.assertGreater(rank, 1)
        self.assertAlmostEqual(out["resumen"]["mrr"], 1 / rank)

    def test_region_se_añade_a_la_consulta(self):
        _, emb = setup()
        self.assertIn("¿qué alumbra el bosque? — el valle", emb.queries)
        self.assertIn("¿dónde duerme el gato?", emb.queries)

    def test_sin_pareja_queda_fuera_de_n(self):
        out, _ = setup()
        self.assertEqual(out["resumen"]["sin_pareja"], ["dragon"])
        self.assertNotIn("dragon", by_id(out))
        self.assertEqual(out["resumen"]["n"], 3)

    def test_obligatorio_sin_pareja_es_fallo_obligatorio(self):
        out, _ = setup()
        self.assertEqual(out["resumen"]["fallan_obligatorios"], ["dragon"])
        self.assertEqual(out["resumen"]["sin_pareja"], ["dragon"])  # sigue listado como sin pareja

    def test_ubicacion_inexistente_es_tabla_desfasada(self):
        facts = read_facts(FIX / "canon")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapa.json"
            path.write_text(json.dumps({"Viejo": [{"file": "animales.md", "headings": ["Animales", "Lobo"]}]}),
                            encoding="utf-8")
            with self.assertRaises(RagError) as cm:
                resolve(load_mapping(path), facts)
        self.assertIn("desfasada", str(cm.exception))
        self.assertIn("Lobo", str(cm.exception))

    def _trozo(self, piece, max_words=3):
        facts = read_facts(FIX / "canon")
        emb, store = WordEmbedder(), MemStore()
        index(facts, store, emb, max_words=max_words)
        mapping = {"el gato dormilón": [("animales.md", ("Animales", "Gato"), piece)]}
        case = load_cases(FIX / "casos.jsonl")[0]
        return evaluate([case], mapping, facts, store, emb, k=4, max_words=max_words)["casos"][0]

    def test_trozo_acierta_solo_con_el_fragmento_que_lo_contiene(self):
        got = self._trozo("gato\n  duerme")  # los espacios se colapsan
        self.assertEqual(got["puesto"], 1)
        got = self._trozo("de la torre.")
        first = got["devueltos"][0]
        self.assertNotEqual(first["titulo"], "El Gato Dormilón")  # mismo hecho, otro fragmento: no acierta
        self.assertNotEqual(got["puesto"], 1)
        self.assertEqual(sum(d["titulo"] == "El Gato Dormilón" for d in got["devueltos"]),
                         1 if got["puesto"] else 0)  # el GVE saca el mismo puesto por título

    def test_trozo_que_no_esta_es_tabla_desfasada(self):
        with self.assertRaises(RagError) as cm:
            self._trozo("el gato vuela")
        self.assertIn("desfasada", str(cm.exception))
        self.assertIn("el gato vuela", str(cm.exception))

    def test_trozo_partido_entre_fragmentos_es_tabla_desfasada(self):
        with self.assertRaises(RagError) as cm:
            self._trozo("duerme en")  # «El gato duerme» | «en el tejado»
        self.assertIn("troceado a 3 palabras", str(cm.exception))

    def test_trozo_vacio_o_no_texto_falla_al_cargar(self):
        for bad in ("  ", 3):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "mapa.json"
                path.write_text(json.dumps({"Gato": [{"file": "a.md", "headings": [], "trozo": bad}]}),
                                encoding="utf-8")
                with self.assertRaises(RagError) as cm:
                    load_mapping(path)
            self.assertIn("«trozo»", str(cm.exception))

    def test_titulos_se_comparan_sin_mayusculas_ni_bordes(self):
        facts = read_facts(FIX / "canon")
        ids = resolve(load_mapping(FIX / "mapa.json"), facts)
        self.assertIn("luna llena", ids)
        self.assertEqual(len(ids["el perro nocturno"]), 2)  # dos hechos con los mismos encabezados

    def test_devueltos_con_titulo_distancia_y_fact_id(self):
        out, _ = setup()
        gato = by_id(out)["gato"]
        first = gato["devueltos"][0]
        self.assertEqual(first["titulo"], "El Gato Dormilón")
        self.assertAlmostEqual(first["distancia"], 0.0, places=3)
        self.assertTrue(first["fact_id"].startswith("fact:"))
        self.assertTrue(all(0 <= d["distancia"] <= 2 for d in gato["devueltos"]))
        self.assertLessEqual(len(gato["devueltos"]), 4)

    def test_hecho_sin_titulo_en_la_tabla_da_su_ultimo_encabezado(self):
        facts = read_facts(FIX / "canon")
        emb, store = WordEmbedder(), MemStore()
        index(facts, store, emb)
        mapping = {"el gato dormilón": [("animales.md", ("Animales", "Gato"))]}
        case = load_cases(FIX / "casos.jsonl")[0]
        out = evaluate([case], mapping, facts, store, emb)
        self.assertEqual({d["titulo"] for d in out["casos"][0]["devueltos"]}, {"El Gato Dormilón", "Perro", "Sol", "Luna"})

    def test_encabezado_igual_a_un_esperado_sin_pareja_no_lo_cuenta_el_gve(self):
        facts = read_facts(FIX / "canon")
        emb, store = WordEmbedder(), MemStore()
        index(facts, store, emb)
        mapping = {"perro": [("animales.md", ("Animales", "Gato"))]}
        case = {"id": "p", "pregunta": "¿a qué ladra el perro?", "esperados": ["Perro"], "debe_pasar": False}
        got = evaluate([case], mapping, facts, store, emb)["casos"][0]
        by_title = next((i for i, d in enumerate(got["devueltos"], 1) if d["titulo"] in got["esperados"]), None)
        self.assertEqual(by_title, got["puesto"])  # el GVE cuenta por título exacto
        self.assertIn("Perro (animales.md)", {d["titulo"] for d in got["devueltos"]})

    def test_forma_del_json(self):
        out, _ = setup()
        self.assertEqual({"modelo", "digest", "topK", "trozo", "forma_consulta"} - set(out["config"]), set())
        case = out["casos"][0]
        for key in ("id", "idioma", "par", "origen", "causa", "debe_pasar", "pregunta", "esperados", "devueltos",
                    "puesto"):
            self.assertIn(key, case)
        json.dumps(out)


class LoadTest(unittest.TestCase):
    def test_linea_mala_nombra_archivo_y_linea(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "malos.jsonl"
            path.write_text('{"id": "a", "pregunta": "q", "esperados": ["t"], "debe_pasar": true}\n'
                            '{"id": "b", "pregunta": "q", "esperados": [], "debe_pasar": true}\n', encoding="utf-8")
            with self.assertRaises(RagError) as cm:
                load_cases(path)
        self.assertIn("malos.jsonl:2", str(cm.exception))
        self.assertIn("esperados", str(cm.exception))

    def test_sin_debe_pasar_vale_false_como_wmf(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "c.jsonl"
            f.write_text(json.dumps({"id": "a", "pregunta": "¿gato?", "esperados": ["Gato"]}) + "\n", encoding="utf-8")
            self.assertIs(load_cases(f)[0]["debe_pasar"], False)

    def test_json_roto_y_debe_pasar_malo(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "c.jsonl"
            for line, word in (("{no", "JSON"), ('{"id":"a","pregunta":"q","esperados":["t"],"debe_pasar":"si"}', "debe_pasar")):
                path.write_text(line + "\n", encoding="utf-8")
                with self.subTest(word=word), self.assertRaises(RagError) as cm:
                    load_cases(path)
                self.assertIn(word, str(cm.exception))


def run_tool(*argv, embedder=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tool.main(list(argv), embedder=embedder or WordEmbedder(), store=MemStore())
    return code, out.getvalue(), err.getvalue()


def base_args(cases="casos.jsonl", mapa="mapa.json"):
    return ["--canon", str(FIX / "canon"), "--casos", str(FIX / cases), "--reserva", str(FIX / "reserva.jsonl"),
            "--mapa", str(FIX / mapa)]


def sin_dragon(tmp):
    """Los casos del fixture sin el obligatorio sin pareja (``dragon``), para una pasada que sale con 0."""
    lines = [ln for ln in (FIX / "casos.jsonl").read_text(encoding="utf-8").splitlines() if '"dragon"' not in ln]
    path = Path(tmp) / "sin-dragon.jsonl"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


class ToolTest(unittest.TestCase):
    def test_sale_con_0_y_escribe_un_json_por_lote(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _ = run_tool(*base_args(sin_dragon(tmp)), "--json", tmp)
            self.assertEqual(code, 0, out)
            self.assertTrue((Path(tmp) / "rag-eval-work.json").is_file())
            reserve = json.loads((Path(tmp) / "rag-eval-reserve.json").read_text(encoding="utf-8"))
        self.assertEqual(reserve["resumen"]["n"], 1)

    def test_sale_con_1_si_un_debe_pasar_queda_fuera(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases = Path(tmp) / "c.jsonl"
            cases.write_text(json.dumps({"id": "malo", "pregunta": "¿dónde duerme el gato?",
                                         "esperados": ["Amanecer"], "debe_pasar": True}) + "\n", encoding="utf-8")
            args = base_args()
            args[args.index("--casos") + 1] = str(cases)
            code, out, _ = run_tool(*args, "--k", "1")
        self.assertEqual(code, 1)
        self.assertIn("malo", out)

    def test_obligatorio_sin_pareja_sale_con_1_y_dice_el_motivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases = Path(tmp) / "c.jsonl"
            cases.write_text(json.dumps({"id": "huerfano", "pregunta": "¿dónde vive el dragón?",
                                         "esperados": ["Dragón de Berig"], "debe_pasar": True}) + "\n",
                             encoding="utf-8")
            args = base_args()
            args[args.index("--casos") + 1] = str(cases)
            code, out, _ = run_tool(*args)
        self.assertEqual(code, 1)
        self.assertIn("no tiene pareja en la tabla: huerfano", out)

    def test_lote_vacio_borra_su_salida_vieja(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "rag-eval-reserve.json"
            old.write_text("{}", encoding="utf-8")
            empty = Path(tmp) / "vacio.jsonl"
            empty.write_text("", encoding="utf-8")
            args = base_args(sin_dragon(tmp))
            args[args.index("--reserva") + 1] = str(empty)
            code, out, _ = run_tool(*args, "--json", tmp)
            self.assertEqual(code, 0, out)
            self.assertFalse(old.exists(), "quedó el rag-eval-reserve.json de una pasada anterior")
            self.assertTrue((Path(tmp) / "rag-eval-work.json").is_file())

    def test_sale_con_2_y_dice_por_que(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "old.json"
            old.write_text(json.dumps({"Amanecer": [{"file": "cielo.md", "headings": ["Cielo", "Nube"]}]}),
                           encoding="utf-8")
            bad = Path(tmp) / "bad.jsonl"
            bad.write_text("no es json\n", encoding="utf-8")
            cases = (
                ("tabla desfasada", base_args(mapa=str(old)), None, "desfasada"),
                ("casos malos", base_args(cases=str(bad)), None, "bad.jsonl:1"),
                ("sin canon", ["--canon", str(Path(tmp) / "nada")] + base_args()[2:], None, "canon"),
                ("embed falla", base_args(), BrokenEmbedder(), "Ollama no responde"),
            )
            for name, argv, emb, word in cases:
                with self.subTest(name):
                    code, _, err = run_tool(*argv, embedder=emb)
                    self.assertEqual(code, 2)
                    self.assertIn(word, err)

    def test_tabla_desfasada_falla_antes_de_indexar(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "old.json"
            old.write_text(json.dumps({"Amanecer": [{"file": "cielo.md", "headings": ["Cielo", "Nube"]}]}),
                           encoding="utf-8")
            emb = WordEmbedder()
            code, _, err = run_tool(*base_args(mapa=str(old)), embedder=emb)
            self.assertEqual((code, emb.queries), (2, []))
            self.assertIn("desfasada", err)

    def test_sin_wmf_sale_con_2(self):
        old = os.environ.get("GW_WMF_DIR")
        os.environ["GW_WMF_DIR"] = str(FIX / "no-existe")
        try:
            code, _, err = run_tool("--mapa", str(FIX / "mapa.json"))
        finally:
            if old is None:
                del os.environ["GW_WMF_DIR"]
            else:
                os.environ["GW_WMF_DIR"] = old
        self.assertEqual(code, 2)
        self.assertIn("World-Maker-Fantasy", err)


class MapaTest(unittest.TestCase):
    def test_propone_seguro_solo_con_encabezado_igual(self):
        facts = list(read_facts(FIX / "canon"))
        out = rag_mapa.propose(["gato", "Amanecer del sol", "Dragón"], facts)
        self.assertEqual(out["gato"][0]["marca"], "seguro")
        self.assertEqual(out["gato"][0]["headings"], ["Animales", "Gato"])
        self.assertEqual(out["Amanecer del sol"][0]["headings"], ["Cielo", "Sol"])
        self.assertEqual(out["Amanecer del sol"][0]["marca"], "dudoso")
        self.assertEqual(out["Dragón"], [])

    def test_escribe_la_propuesta_y_la_carga_load_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "p.json"
            with contextlib.redirect_stdout(io.StringIO()):
                code = rag_mapa.main(["--canon", str(FIX / "canon"), "--casos", str(FIX / "casos.jsonl"),
                                      "--out", str(dest)])
            self.assertEqual(code, 0)
            self.assertIn("el gato dormilón", load_mapping(dest))


class ImportTest(unittest.TestCase):
    def test_importar_no_trae_fuera_de_stdlib(self):
        code = ("import sys, gworld.rag_eval;"
                "bad = [m for m in sys.modules if m.split('.')[0] in ('grun','requests','numpy','psycopg','psycopg2','pgvector')];"
                "assert not bad, bad")
        r = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


def gve_dir():
    base = Path(os.environ.get("GW_GVE_DIR") or ROOT.parent / "galivelop-evaluator")
    return base if (base / "gve" / "evidence.py").is_file() else None


@unittest.skipUnless(gve_dir(), "no hay galivelop-evaluator (GW_GVE_DIR)")
class GveTest(unittest.TestCase):
    def test_read_rag_eval_saca_el_mismo_recall_y_mrr(self):
        sys.path.insert(0, str(gve_dir()))
        try:
            from gve import evidence
        finally:
            sys.path.remove(str(gve_dir()))
        out, _ = setup(k=2, files=("casos.jsonl", "reserva.jsonl"))
        data = json.loads(json.dumps(out))
        config, cases = evidence.read_rag_eval(data)
        self.assertEqual(config["top_k"], 2)
        ranks = [evidence.rank_of(c) for c in cases]
        self.assertEqual(ranks, [c["puesto"] for c in out["casos"]])
        n = len(ranks)
        recall = sum(r is not None and r <= 2 for r in ranks) / n
        mrr = sum(1 / r for r in ranks if r is not None and r <= 2) / n
        self.assertAlmostEqual(recall, out["resumen"]["recall"])
        self.assertAlmostEqual(mrr, out["resumen"]["mrr"])


class WmfTest(unittest.TestCase):
    @unittest.skipUnless(wmf_dir(), "no hay World-Maker-Fantasy (GW_WMF_DIR)")
    def test_la_tabla_de_tarkor_resuelve(self):
        table = ROOT / "tools" / "rag_mapa_tarkor.json"
        if not table.is_file():
            self.skipTest("la tabla de Tarkor aún no existe (RAG-5 paso 2)")
        canon = wmf_dir() / "docs" / "rpgtarkor"
        self.assertTrue(resolve(load_mapping(table), read_facts(canon)))


if __name__ == "__main__":
    unittest.main()
