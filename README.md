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

## Import your Steam library (optional)

Instead of typing every `appid` by hand, `puxar_jogos.py` reads the games you own from Steam's official Web API and adds the ones you actually play to `jogos.json`.

1. **Find your SteamID64**, the 17-digit number of your account. Two easy ways:
   - open your profile on SteamDB's calculator page (`steamdb.info/calculator/`) and copy the *SteamID* field; or
   - open `https://steamcommunity.com/id/<your-custom-url>/?xml=1` in a browser and copy the `<steamID64>` value.
2. **Create a Web API key** at `steamcommunity.com/dev/apikey` (the domain name can be `localhost`). Treat it like a password: never commit it, paste it in a chat or share a screenshot of it. If it leaks, revoke it and create a new one.
3. **Set two environment variables** (restart the terminal and the editor afterwards):
   - `STEAM_API_KEY`: your key
   - `STEAM_ID`: your SteamID64

   On Windows, search for "Edit environment variables for your account". On macOS or Linux, use `export` in your shell profile.
4. Run it:

```powershell
python puxar_jogos.py
```

- Only games with at least `HORAS_MINIMAS` hours played (12 by default, a constant at the top of the script) are added, and games already in `jogos.json` are skipped.
- `jogos_steam.json` is a report with the chosen games and their hours. It is ignored by Git.
- If the list comes back empty, check that *Game details* is set to *Public* in your Steam privacy settings.
- After importing many games, delete `vistos.json` and run `vigia.py` once. It will mark all current news as seen, so you are not flooded with old posts.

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
- **Importar sua biblioteca (opcional):** o `puxar_jogos.py` lê seus jogos pela API oficial da Steam e adiciona ao `jogos.json` os que você joga (12 horas ou mais, por padrão). Precisa de uma chave de API pessoal e do seu SteamID64, guardados em variáveis de ambiente (`STEAM_API_KEY` e `STEAM_ID`); nunca coloque a chave no código nem no GitHub.
