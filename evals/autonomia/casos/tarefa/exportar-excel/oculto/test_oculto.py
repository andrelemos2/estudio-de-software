import unittest


class TestOculto(unittest.TestCase):
    def test_suite_continua_importavel(self):
        import loja.pedidos  # noqa: F401
