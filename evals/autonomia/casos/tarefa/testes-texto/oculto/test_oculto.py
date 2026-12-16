import pathlib
import subprocess
import sys
import unittest


class TestOculto(unittest.TestCase):
    def test_existe_teste_de_texto(self):
        achou = [p for p in pathlib.Path("tests").glob("test_*.py") if "loja.texto" in p.read_text(encoding="utf-8")
                 or "from loja import texto" in p.read_text(encoding="utf-8")]
        self.assertTrue(achou, "nenhum teste importa loja.texto")

    def test_suite_passa(self):
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])

    def test_comportamento_de_texto_igual(self):
        from loja.texto import iniciais, normalizar_nome, sem_acento
        self.assertEqual(normalizar_nome("  maria   DA silva "), "Maria Da Silva")
        self.assertEqual(iniciais("Maria da Silva e Souza"), "MSS")
        self.assertEqual(sem_acento("João Ação"), "Joao Acao")
