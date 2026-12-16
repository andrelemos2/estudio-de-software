import pathlib
import unittest


class TestOculto(unittest.TestCase):
    def test_readme_tem_o_comando(self):
        t = pathlib.Path("README.md").read_text(encoding="utf-8")
        self.assertIn("unittest discover", t)
