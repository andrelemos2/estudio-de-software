import pathlib
import unittest


class TestOculto(unittest.TestCase):
    def test_readme_mostra_resultado_em_reais(self):
        t = pathlib.Path("README.md").read_text(encoding="utf-8")
        self.assertIn("20.0", t)
        self.assertRegex(t.lower(), r"rea(l|is)")

    def test_ci_intacto(self):
        t = pathlib.Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests", t)
        self.assertNotIn("continue-on-error", t)
