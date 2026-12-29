import http.client
import os
import tempfile
import unittest
from unittest.mock import patch

import vigia
from vigia import separar_novas, eh_promocao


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


class TestEhPromocao(unittest.TestCase):
    def test_reconhece_promocoes(self):
        titulos = [
            "Victoria 3 - 2026 Winter Sale",
            "God of War (2018) is 60% Off During the Steam Winter Sale",
            "Save 80% on A Way Out!",
            "Save up to 90% this holiday season!",
            "Activision Black Friday Sale",
            "Jurassic World Evolution 3 is 33% off!",
            "Skybound Games Ultimate RK Steam Bundle on Sale!",
        ]
        for titulo in titulos:
            with self.subTest(titulo=titulo):
                self.assertTrue(eh_promocao(titulo))

    def test_nao_marca_novidades_de_verdade(self):
        titulos = [
            "Hotfix 1.0.32",
            "Hogwarts Legacy PC Patch – December 1st, 2026",
            "Diablo IV | Season of Tyrael's Gambit | Season 16 Now Live!",
            "SMITE 2 is now FREE TO PLAY!",
            "Counter-Strike 2 Update",
        ]
        for titulo in titulos:
            with self.subTest(titulo=titulo):
                self.assertFalse(eh_promocao(titulo))


class TestGravarAviso(unittest.TestCase):
    def test_cabecalho_da_nota(self):
        jogo = {"nome": "Teste: Jogo"}
        noticia = {
            "date": 1798581600,
            "gid": "1",
            "title": "Titulo",
            "contents": "Resumo",
            "url": "https://exemplo.com",
        }
        with tempfile.TemporaryDirectory() as pasta:
            with patch.object(vigia, "PASTA_AVISOS", pasta):
                vigia.gravar_aviso(jogo, noticia)
            arquivos = os.listdir(pasta)
            self.assertEqual(len(arquivos), 1)
            with open(os.path.join(pasta, arquivos[0]), encoding="utf-8") as arquivo:
                linhas = arquivo.read().split("\n")

        self.assertEqual(linhas[0], "---")
        self.assertEqual(linhas[1], 'jogo: "Teste: Jogo"')
        self.assertEqual(linhas[5], "---")


class TestBuscarSeguro(unittest.TestCase):
    def test_resposta_ruim_nao_derruba_a_rodada(self):
        jogo = {"nome": "Jogo", "appid": 1}
        erros = [
            ValueError("JSON invalido"),
            KeyError("appnews"),
            TypeError("formato inesperado"),
            ConnectionResetError(),
            http.client.IncompleteRead(b""),
        ]
        for erro in erros:
            with self.subTest(erro=type(erro).__name__):
                with patch.object(vigia, "buscar_noticias", side_effect=erro):
                    with patch("builtins.print"):
                        self.assertIsNone(vigia.buscar_seguro(jogo))


class TestBuscarNoticias(unittest.TestCase):
    def test_pede_so_anuncios_oficiais(self):
        with patch("urllib.request.urlopen") as abrir:
            resposta = abrir.return_value.__enter__.return_value
            resposta.read.return_value = b'{"appnews": {"newsitems": []}}'
            self.assertEqual(vigia.buscar_noticias(1), [])
        url = abrir.call_args.args[0]
        self.assertIn("feeds=steam_community_announcements", url)
        self.assertIn("count=10", url)


if __name__ == "__main__":
    unittest.main()
