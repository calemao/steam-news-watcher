# steam-news-watcher

A small Python script that watches the official Steam news of the games I follow and saves each new post as a Markdown note. No API key and no third-party libraries.

> **Status:** work in progress (started on 2026-12-23). It is a learning project, built step by step and written by hand.

## How it works

1. Reads the list of games from `jogos.json`.
2. Asks Steam's public news API for the latest news of each game.
3. Keeps only the official announcements (`steam_community_announcements`).
4. Compares them with `vistos.json`, the list of news already seen (by `gid`).
5. Writes one Markdown note per new post in the `avisos/` folder.

On the very first run (when `vistos.json` does not exist yet) everything is marked as seen and no notes are written, so you are not flooded with old news.

## Requirements

- Python 3 (tested with 3.14)
- Internet connection

## Usage

```powershell
python vigia.py
```

- **Add a game:** add an entry to `jogos.json` with its name and Steam `appid`. The `appid` is the number in the store URL: `store.steampowered.com/app/<appid>/`.
- **Output:** one note per new post, named `avisos/YYYY-MM-DD - <gid>.md`, with front matter (`jogo`, `data`), the title, the summary and the link.
- `vistos.json` and `avisos/` are generated files and are ignored by Git.

## Known limitations

- Only the 3 latest news items of each game are checked, and the summary is cut at 200 characters (`count` and `maxlength` in the request URL).
- Only games that exist on Steam are supported.
- Names of functions and variables are in Portuguese for now.

## Data

Only public data is used. No private or company data.

---

## Português

Script em Python que acompanha as notícias oficiais da Steam dos jogos que eu jogo e grava cada novidade como uma nota em Markdown. Não precisa de chave de API nem de bibliotecas externas.

- **Como usar:** rode `python vigia.py` na pasta do projeto. Para incluir um jogo, adicione o nome e o `appid` (o número na URL da loja) em `jogos.json`.
- **Primeira execução:** tudo é marcado como já visto e nenhuma nota é criada; só as notícias seguintes geram avisos em `avisos/`.
- **Status:** em desenvolvimento. É um projeto de estudo, escrito à mão, passo a passo.
