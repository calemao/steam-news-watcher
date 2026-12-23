import json
import os
import urllib.request


def ler_jogos(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        jogos = json.load(arquivo)
    return jogos


lista = ler_jogos("jogos.json")
for jogo in lista:
    print(jogo["nome"], "->", jogo["appid"])


def buscar_noticias(appid):
    url = f"https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={appid}&count=3&maxlength=200"
    with urllib.request.urlopen(url) as resposta:
        texto = resposta.read().decode("utf-8")

    dados = json.loads(texto)
    return dados["appnews"]["newsitems"]


def ler_vistos(caminho):
    if not os.path.exists(caminho):
        return set()
    with open(caminho, encoding="utf-8") as arquivo:
        return set(json.load(arquivo))


def salvar_vistos(caminho, vistos):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(list(vistos), arquivo, ensure_ascii=False, indent=4)

def separar_novas(noticias, vistos):
    novas = []
    for noticia in noticias:
        if noticia["gid"] not in vistos:
            novas.append(noticia)
    return novas

CAMINHO_VISTOS = "vistos.json"

primeira_vez = not os.path.exists(CAMINHO_VISTOS)
vistos = ler_vistos(CAMINHO_VISTOS)

for jogo in lista:
    print("==", jogo["nome"], "==")
    oficiais = []
    for noticia in buscar_noticias(jogo["appid"]):
        if noticia["feedname"] == "steam_community_announcements":
            oficiais.append(noticia)
    for noticia in separar_novas(oficiais, vistos):
        vistos.add(noticia["gid"])
        if not primeira_vez:
            print("NOVA:", noticia["title"])

salvar_vistos(CAMINHO_VISTOS, vistos)