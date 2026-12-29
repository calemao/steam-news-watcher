import unittest

from puxar_jogos import filtrar_por_horas, ordenar_por_horas, juntar_jogos


class TestFiltrarPorHoras(unittest.TestCase):
    def test_mantem_so_quem_atinge_o_minimo(self):
        jogos = [
            {"name": "Pouco", "appid": 1, "playtime_forever": 60},
            {"name": "Muito", "appid": 2, "playtime_forever": 1200},
        ]
        escolhidos = filtrar_por_horas(jogos, 12)
        self.assertEqual([j["nome"] for j in escolhidos], ["Muito"])

    def test_exatamente_no_minimo_entra(self):
        jogos = [{"name": "Justo", "appid": 1, "playtime_forever": 720}]
        self.assertEqual(len(filtrar_por_horas(jogos, 12)), 1)

    def test_converte_minutos_em_horas_arredondadas(self):
        jogos = [{"name": "A", "appid": 1, "playtime_forever": 1000}]
        escolhidos = filtrar_por_horas(jogos, 1)
        self.assertEqual(escolhidos[0], {"nome": "A", "appid": 1, "horas": 16.7})


class TestOrdenarPorHoras(unittest.TestCase):
    def test_do_mais_jogado_para_o_menos(self):
        jogos = [
            {"nome": "A", "appid": 1, "horas": 5},
            {"nome": "B", "appid": 2, "horas": 50},
            {"nome": "C", "appid": 3, "horas": 20},
        ]
        ordenados = ordenar_por_horas(jogos)
        self.assertEqual([j["nome"] for j in ordenados], ["B", "C", "A"])


class TestJuntarJogos(unittest.TestCase):
    def test_adiciona_so_os_que_ainda_nao_existem(self):
        existentes = [{"nome": "A", "appid": 1}]
        novos = [
            {"nome": "A", "appid": 1, "horas": 10},
            {"nome": "B", "appid": 2, "horas": 20},
        ]
        todos, adicionados = juntar_jogos(existentes, novos)
        self.assertEqual(adicionados, ["B"])
        self.assertEqual([j["appid"] for j in todos], [1, 2])

    def test_guarda_so_nome_e_appid(self):
        todos, _ = juntar_jogos([], [{"nome": "B", "appid": 2, "horas": 20}])
        self.assertEqual(todos, [{"nome": "B", "appid": 2}])

    def test_nao_altera_a_lista_original(self):
        existentes = [{"nome": "A", "appid": 1}]
        juntar_jogos(existentes, [{"nome": "B", "appid": 2, "horas": 20}])
        self.assertEqual(len(existentes), 1)

    def test_sem_novos_nada_muda(self):
        existentes = [{"nome": "A", "appid": 1}]
        todos, adicionados = juntar_jogos(existentes, [])
        self.assertEqual(todos, existentes)
        self.assertEqual(adicionados, [])


if __name__ == "__main__":
    unittest.main()
