import json
import os
import urllib.request


def ler_credenciais():
    chave = os.environ.get("STEAM_API_KEY")
    steam_id = os.environ.get("STEAM_ID")
    if not chave or not steam_id:
        print("Faltam as variáveis de ambiente STEAM_API_KEY e STEAM_ID.")
        raise SystemExit(1)
    return chave, steam_id


def buscar_jogos(chave, steam_id):
    url = (
        "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
        f"?key={chave}&steamid={steam_id}"
        "&include_appinfo=1&include_played_free_games=1&format=json"
    )
    with urllib.request.urlopen(url) as resposta:
        texto = resposta.read().decode("utf-8")
    dados = json.loads(texto)
    return dados["response"]["games"]


chave, steam_id = ler_credenciais()
HORAS_MINIMAS = 12
CAMINHO_SAIDA = "jogos_steam.json"


def filtrar_por_horas(jogos, horas_minimas):
    escolhidos = []
    for jogo in jogos:
        horas = jogo["playtime_forever"] / 60
        if horas >= horas_minimas:
            escolhidos.append(
                {
                    "nome": jogo["name"],
                    "appid": jogo["appid"],
                    "horas": round(horas, 1),
                }
            )
    return escolhidos


def pegar_horas(jogo):
    return jogo["horas"]


def ordenar_por_horas(jogos):
    return sorted(jogos, key=pegar_horas, reverse=True)


def salvar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)


# Teste
jogos = buscar_jogos(chave, steam_id)
escolhidos = ordenar_por_horas(filtrar_por_horas(jogos, HORAS_MINIMAS))
salvar_json(CAMINHO_SAIDA, escolhidos)
print(
    f"{len(escolhidos)} de {len(jogos)} jogos com {HORAS_MINIMAS} h ou mais gravados em {CAMINHO_SAIDA}"
)
