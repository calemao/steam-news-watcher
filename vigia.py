import json
import os
import urllib.request
from datetime import datetime
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor


def ler_jogos(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        jogos = json.load(arquivo)
    return jogos


def buscar_noticias(appid):
    url = f"https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={appid}&count=3&maxlength=200"
    with urllib.request.urlopen(url, timeout=10) as resposta:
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


def buscar_seguro(jogo):
    try:
        return buscar_noticias(jogo["appid"])
    except (urllib.error.URLError, TimeoutError) as erro:
        print("  falhou:", jogo["nome"], erro)
        return None


PASTA_AVISOS = "avisos"


def gravar_aviso(jogo, noticia):
    os.makedirs(PASTA_AVISOS, exist_ok=True)
    momento = datetime.fromtimestamp(noticia["date"])
    data = datetime.fromtimestamp(noticia["date"]).strftime("%Y-%m-%d")
    hora = momento.strftime("%H:%M")
    caminho = os.path.join(PASTA_AVISOS, f"{data} - {noticia['gid']}.md")
    texto = f"""---
jogo: {jogo["nome"]}
data: {data} {hora}
--- 



# {noticia["title"]}

{noticia["contents"]}

Link: {noticia["url"]}
"""

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)


CAMINHO_VISTOS = "vistos.json"


def main():
    if not os.path.exists("jogos.json"):
        print("jogos.json não encontrado. Copie jogos.exemplo.json para jogos.json.")
        raise SystemExit(1)

    lista = ler_jogos("jogos.json")
    primeira_vez = not os.path.exists(CAMINHO_VISTOS)
    vistos = ler_vistos(CAMINHO_VISTOS)

    inicio = time.perf_counter()

    with ThreadPoolExecutor(max_workers=8) as executor:
        resultados = list(executor.map(buscar_seguro, lista))

    for jogo, noticias in zip(lista, resultados):
        print("==", jogo["nome"], "==")
        if noticias is None:
            continue
        oficiais = []
        for noticia in noticias:
            if noticia["feedname"] == "steam_community_announcements":
                oficiais.append(noticia)
        for noticia in separar_novas(oficiais, vistos):
            vistos.add(noticia["gid"])
            if not primeira_vez:
                print("NOVA:", noticia["title"])
                gravar_aviso(jogo, noticia)

    salvar_vistos(CAMINHO_VISTOS, vistos)
    print(f"Tempo total: {time.perf_counter() - inicio:.1f} s")


if __name__ == "__main__":
    main()