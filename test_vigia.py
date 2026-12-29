import unittest

from vigia import separar_novas


class TestSepararNovas(unittest.TestCase):
    def setUp(self):
        self.noticias = [
            {"gid": "1", "title": "A"},
            {"gid": "2", "title": "B"},
            {"gid": "3", "title": "C"},
        ]

    def test_devolve_so_as_nao_vistas(self):
        novas = separar_novas(self.noticias, {"1", "3"})
        self.assertEqual([n["gid"] for n in novas], ["2"])

    def test_tudo_visto_devolve_lista_vazia(self):
        novas = separar_novas(self.noticias, {"1", "2", "3"})
        self.assertEqual(novas, [])

    def test_nada_visto_devolve_todas(self):
        novas = separar_novas(self.noticias, set())
        self.assertEqual(novas, self.noticias)

    def test_sem_noticias_devolve_lista_vazia(self):
        novas = separar_novas([], {"1"})
        self.assertEqual(novas, [])


if __name__ == "__main__":
    unittest.main()
