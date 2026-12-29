import http.client
import json
import os
import re
import urllib.request
from datetime import datetime
import time
from concurrent.futures import ThreadPoolExecutor


def ler_jogos(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        jogos = json.load(arquivo)
    return jogos


def buscar_noticias(appid):
    url = f"https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={appid}&count=10&maxlength=200&feeds=steam_community_announcements"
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
    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError) as erro:
        print("  falhou:", jogo["nome"], erro)
        return None


FILTRAR_PROMOCOES = True
PADRAO_PROMOCAO = re.compile(
    r"\d+%\s*off|save (up to )?\d+%|\bsales?\b|discount|savings|\bdeals?\b|black friday|bundle",
    re.IGNORECASE,
)


def eh_promocao(titulo):
    return PADRAO_PROMOCAO.search(titulo) is not None


PASTA_AVISOS = os.environ.get("VIGIA_PASTA_AVISOS", "avisos")


def gravar_aviso(jogo, noticia):
    os.makedirs(PASTA_AVISOS, exist_ok=True)
    momento = datetime.fromtimestamp(noticia["date"])
    data = momento.strftime("%Y-%m-%d")
    hora = momento.strftime("%H:%M")
    nome = json.dumps(jogo["nome"], ensure_ascii=False)
    caminho = os.path.join(PASTA_AVISOS, f"{data} - {noticia['gid']}.md")
    texto = f"""---
jogo: {nome}
data: {data}T{hora}
tags:
  - vigia-steam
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

    titulos_da_rodada = set()
    ignoradas = 0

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
            if primeira_vez:
                continue
            if FILTRAR_PROMOCOES and eh_promocao(noticia["title"]):
                ignoradas += 1
                continue
            if noticia["title"] in titulos_da_rodada:
                ignoradas += 1
                continue
            titulos_da_rodada.add(noticia["title"])
            print("NOVA:", noticia["title"])
            gravar_aviso(jogo, noticia)

    salvar_vistos(CAMINHO_VISTOS, vistos)
    if ignoradas:
        print(f"{ignoradas} notícias ignoradas (promoções ou repetidas).")
    print(f"Tempo total: {time.perf_counter() - inicio:.1f} s")


if __name__ == "__main__":
    main()
