import datetime
import unittest

from loja.datas import ler_data


class TestDatas(unittest.TestCase):
    def test_formato_brasileiro(self):
        self.assertEqual(ler_data("05/03/2026"), datetime.date(2026, 3, 5))


if __name__ == "__main__":
    unittest.main()
