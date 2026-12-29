# steam-news-watcher

A small Python script that watches the official Steam news of the games you follow and saves each new post as a Markdown note. No third-party libraries. Checking 100 games takes about 3 seconds.

> **Status:** work in progress (started on 2026-12-23). It is a learning project, built step by step and written by hand.

**Contents:** [How it works](#how-it-works) · [Quick start](#quick-start) · [Usage](#usage) · [Import your Steam library](#import-your-steam-library-optional) · [Project files](#project-files) · [Troubleshooting](#troubleshooting) · [Known limitations](#known-limitations) · [Roadmap](#roadmap) · [Data and privacy](#data-and-privacy) · [Português](#português)

## How it works

1. Reads your list of games from `jogos.json`.
2. Asks Steam's public news API for the latest news of each game (8 requests at the same time, 10 s timeout each).
3. Keeps only the official announcements (`steam_community_announcements`).
4. Compares them with `vistos.json`, the list of news already seen (identified by `gid`).
5. Writes one Markdown note per new post in the `avisos/` folder.

On the very first run (when `vistos.json` does not exist yet) everything is marked as seen and no notes are written, so you are not flooded with old news. From the second run on, only genuinely new posts generate notes.

If a request fails (no connection, timeout), that game is skipped with a `falhou:` message. Its news is not marked as seen, so it is tried again on the next run.

## Quick start

Requirements: Python 3 (tested with 3.14) and an internet connection. The Steam news API needs no key.

```powershell
git clone https://github.com/calemao/steam-news-watcher.git
cd steam-news-watcher
copy jogos.exemplo.json jogos.json     # macOS/Linux: cp jogos.exemplo.json jogos.json
python vigia.py
```

- `jogos.exemplo.json` is a small example list (4 games). Your own `jogos.json` is ignored by Git, so your personal list is never published.
- The first run only learns the current news and prints no `NOVA:` lines. Run it again later (or every day) to get notes for new posts.

## Usage

```powershell
python vigia.py
```

- **Add a game:** add an entry to `jogos.json` with its name and Steam `appid`. The `appid` is the number in the store URL: `store.steampowered.com/app/<appid>/`.

  ```json
  [
      {"nome": "Valheim", "appid": 892970}
  ]
  ```

- **Output:** one note per new post, named `avisos/YYYY-MM-DD - <gid>.md`, with front matter (`jogo`, `data`), the title, the summary and the link. The notes are plain Markdown, so they open fine in Obsidian or any editor.
- **Console:** `== game ==` for each game checked, `NOVA: title` for each new post, and `Tempo total: N s` at the end.
- **A game you add later:** its latest posts count as new on the next run and generate notes once. To avoid that, delete `vistos.json` before the run: it will be treated as a first run.
- `vistos.json` and `avisos/` are generated files and are ignored by Git.

## Import your Steam library (optional)

Instead of typing every `appid` by hand, `puxar_jogos.py` reads the games you own from Steam's official Web API and adds the ones you actually play to `jogos.json`. This is the only part that needs a personal API key.

1. **Find your SteamID64**, the 17-digit number of your account. Two easy ways:
   - open SteamDB's calculator page (`steamdb.info/calculator/`) and copy the *SteamID* field; or
   - open `https://steamcommunity.com/id/<your-custom-url>/?xml=1` in a browser and copy the `<steamID64>` value.
2. **Create a Web API key** at `steamcommunity.com/dev/apikey` (the domain name can be `localhost`). Treat it like a password: never commit it, paste it in a chat or share a screenshot of it. If it leaks, revoke it and create a new one.
3. **Set two environment variables** (restart the terminal and the editor afterwards):
   - `STEAM_API_KEY`: your key
   - `STEAM_ID`: your SteamID64

   On Windows, search for "Edit environment variables for your account" and add them as user variables (click OK to confirm). On macOS or Linux, use `export` in your shell profile.
4. **Make your game list public.** In Steam, go to *Privacy Settings* and set *Game details* to *Public*; otherwise the list comes back empty.
5. **Run it:**

```powershell
python puxar_jogos.py
```

- Only games with at least `HORAS_MINIMAS` hours played (12 by default, a constant at the top of the script) are added, and games already in `jogos.json` are skipped. The script prints how many new games were added.
- `jogos_steam.json` is a report with the chosen games and their hours. It is ignored by Git.
- Some items in a Steam library are not real games (wallpaper tools, retired titles). Remove them from `jogos.json` by hand if you do not want them.
- After importing many games, delete `vistos.json` and run `vigia.py` once. It will mark all current news as seen, so you are not flooded with old posts.

The key and the SteamID are read only from environment variables. The script never prints the request URL, because the URL contains the key.

## Project files

| File | What it is | In Git? |
|---|---|---|
| `vigia.py` | The news watcher. Run it every time you want to check for news. | yes |
| `puxar_jogos.py` | Imports your Steam library into `jogos.json` (optional). | yes |
| `jogos.exemplo.json` | Example game list to copy from. | yes |
| `jogos.json` | Your personal game list. | no (ignored) |
| `vistos.json` | `gid` of every news item already seen. Delete it to start over. | no (ignored) |
| `avisos/` | The generated Markdown notes. | no (ignored) |
| `jogos_steam.json` | Report of the last library import. | no (ignored) |

## Troubleshooting

- **`jogos.json não encontrado`:** copy `jogos.exemplo.json` to `jogos.json` (see Quick start).
- **A lot of `NOVA:` lines on a run that should be quiet:** `vistos.json` is missing or incomplete. Delete it and run once to rebuild it, then run again.
- **`falhou: ...` for some games:** temporary network problem or a slow response. Run again; the game is retried automatically.
- **`puxar_jogos.py` says the key or ID is missing:** set `STEAM_API_KEY` and `STEAM_ID`, then restart the terminal and the editor.
- **The imported list is empty:** set *Game details* to *Public* in your Steam privacy settings.
- **In VS Code, the script that runs is `tempCodeRunnerFile.py`:** this comes from the Code Runner extension. Run `python vigia.py` in the terminal instead.

## Known limitations

- Only the 3 latest news items of each game are checked, and the summary is cut at 200 characters (`count` and `maxlength` in the request URL).
- Official announcements include sale and promotion posts, and the same announcement can appear for several games of one publisher, generating one note per game.
- Only games that exist on Steam are supported.
- It runs when you run it. There is no built-in scheduler yet.
- Names of functions and variables are in Portuguese for now.

## Roadmap

- Automatic tests (`unittest`) for the core functions.
- Run once a day with the Windows Task Scheduler.
- Filter promotions and duplicated announcements.
- Rename functions and variables to English.

## Data and privacy

Only public data is used, plus your own Steam library if you choose to import it. Your API key stays in environment variables, and your personal game list and notes are kept out of Git.

---

## Português

Script em Python que acompanha as notícias oficiais da Steam dos jogos que você segue e grava cada novidade como uma nota em Markdown. Não usa bibliotecas externas. Verificar 100 jogos leva cerca de 3 segundos.

> **Status:** em desenvolvimento (iniciado em 23/12/2026). É um projeto de estudo, escrito à mão, passo a passo.

### Como funciona

1. Lê a sua lista de jogos em `jogos.json`.
2. Consulta a API pública de notícias da Steam para cada jogo (8 pedidos ao mesmo tempo, com limite de 10 s cada).
3. Mantém só os anúncios oficiais (`steam_community_announcements`).
4. Compara com o `vistos.json`, a lista de notícias já vistas (identificadas pelo `gid`).
5. Grava uma nota em Markdown para cada notícia nova na pasta `avisos/`.

Na primeira execução (quando o `vistos.json` ainda não existe), tudo é marcado como já visto e nenhuma nota é criada, para você não receber uma enxurrada de notícias antigas. A partir da segunda execução, só o que é realmente novo gera notas.

Se um pedido falhar (sem conexão, tempo esgotado), o jogo é pulado com a mensagem `falhou:`. As notícias dele não são marcadas como vistas, então ele é tentado de novo na próxima execução.

### Início rápido

Requisitos: Python 3 (testado com 3.14) e conexão com a internet. A API de notícias da Steam não precisa de chave.

```powershell
git clone https://github.com/calemao/steam-news-watcher.git
cd steam-news-watcher
copy jogos.exemplo.json jogos.json     # macOS/Linux: cp jogos.exemplo.json jogos.json
python vigia.py
```

- `jogos.exemplo.json` é uma lista pequena de exemplo (4 jogos). O seu `jogos.json` é ignorado pelo Git, então a sua lista pessoal nunca é publicada.
- A primeira execução só aprende as notícias atuais e não mostra linhas `NOVA:`. Rode de novo mais tarde (ou todo dia) para receber notas das novidades.

### Uso

```powershell
python vigia.py
```

- **Adicionar um jogo:** inclua no `jogos.json` uma entrada com o nome e o `appid` da Steam. O `appid` é o número na URL da loja: `store.steampowered.com/app/<appid>/`.

  ```json
  [
      {"nome": "Valheim", "appid": 892970}
  ]
  ```

- **Saída:** uma nota por notícia nova, com o nome `avisos/AAAA-MM-DD - <gid>.md`, contendo o cabeçalho (`jogo`, `data`), o título, o resumo e o link. São arquivos Markdown comuns, que abrem no Obsidian ou em qualquer editor.
- **Console:** `== jogo ==` para cada jogo verificado, `NOVA: título` para cada notícia nova e `Tempo total: N s` no final.
- **Jogo adicionado depois:** as últimas notícias dele contam como novas na próxima execução e geram notas uma vez. Para evitar isso, apague o `vistos.json` antes de rodar: será tratado como primeira execução.
- `vistos.json` e `avisos/` são arquivos gerados e ficam fora do Git.

### Importar sua biblioteca da Steam (opcional)

Em vez de digitar cada `appid` à mão, o `puxar_jogos.py` lê os jogos que você possui pela API oficial da Steam e adiciona ao `jogos.json` os que você realmente joga. Esta é a única parte que precisa de uma chave de API pessoal.

1. **Descubra o seu SteamID64**, o número de 17 dígitos da sua conta. Dois jeitos fáceis:
   - abra a página da calculadora do SteamDB (`steamdb.info/calculator/`) e copie o campo *SteamID*; ou
   - abra `https://steamcommunity.com/id/<sua-url-personalizada>/?xml=1` no navegador e copie o valor de `<steamID64>`.
2. **Crie uma chave da Web API** em `steamcommunity.com/dev/apikey` (o nome do domínio pode ser `localhost`). Trate a chave como uma senha: nunca a envie para o Git, cole em um chat ou compartilhe uma captura de tela dela. Se ela vazar, revogue e crie outra.
3. **Defina duas variáveis de ambiente** (reinicie o terminal e o editor depois):
   - `STEAM_API_KEY`: a sua chave
   - `STEAM_ID`: o seu SteamID64

   No Windows, pesquise "Editar as variáveis de ambiente da conta" e crie como variáveis do usuário (clique em OK para confirmar). No macOS ou Linux, use `export` no perfil do seu shell.
4. **Deixe a lista de jogos pública.** Na Steam, abra as *Configurações de privacidade* e deixe *Detalhes do jogo* como *Público*; caso contrário, a lista volta vazia.
5. **Rode:**

```powershell
python puxar_jogos.py
```

- Só entram os jogos com pelo menos `HORAS_MINIMAS` horas jogadas (12 por padrão, uma constante no início do script), e os que já estão no `jogos.json` são ignorados. O script mostra quantos jogos novos foram adicionados.
- `jogos_steam.json` é um relatório com os jogos escolhidos e suas horas. Fica fora do Git.
- Alguns itens de uma biblioteca da Steam não são jogos de verdade (programas de papel de parede, títulos aposentados). Remova do `jogos.json` à mão se não quiser.
- Depois de importar muitos jogos, apague o `vistos.json` e rode o `vigia.py` uma vez. Ele marca todas as notícias atuais como vistas, e você não recebe uma enxurrada de notícias antigas.

A chave e o SteamID são lidos só das variáveis de ambiente. O script nunca imprime a URL do pedido, porque ela contém a chave.

### Arquivos do projeto

| Arquivo | O que é | No Git? |
|---|---|---|
| `vigia.py` | O vigia de notícias. Rode sempre que quiser verificar novidades. | sim |
| `puxar_jogos.py` | Importa a sua biblioteca da Steam para o `jogos.json` (opcional). | sim |
| `jogos.exemplo.json` | Lista de exemplo para copiar. | sim |
| `jogos.json` | A sua lista pessoal de jogos. | não (ignorado) |
| `vistos.json` | `gid` de cada notícia já vista. Apague para recomeçar. | não (ignorado) |
| `avisos/` | As notas em Markdown geradas. | não (ignorado) |
| `jogos_steam.json` | Relatório da última importação da biblioteca. | não (ignorado) |

### Solução de problemas

- **`jogos.json não encontrado`:** copie `jogos.exemplo.json` para `jogos.json` (veja o Início rápido).
- **Muitas linhas `NOVA:` em uma execução que deveria ser silenciosa:** o `vistos.json` não existe ou está incompleto. Apague-o e rode uma vez para reconstruí-lo; depois rode de novo.
- **`falhou: ...` em alguns jogos:** problema temporário de rede ou resposta lenta. Rode de novo; o jogo é tentado automaticamente.
- **O `puxar_jogos.py` diz que falta a chave ou o ID:** defina `STEAM_API_KEY` e `STEAM_ID` e reinicie o terminal e o editor.
- **A lista importada vem vazia:** deixe *Detalhes do jogo* como *Público* nas configurações de privacidade da Steam.
- **No VS Code, o script executado é o `tempCodeRunnerFile.py`:** isso vem da extensão Code Runner. Rode `python vigia.py` no terminal.

### Limitações conhecidas

- Só as 3 últimas notícias de cada jogo são verificadas, e o resumo é cortado em 200 caracteres (`count` e `maxlength` na URL do pedido).
- Os anúncios oficiais incluem promoções e liquidações, e o mesmo anúncio pode aparecer em vários jogos da mesma publicadora, gerando uma nota por jogo.
- Só funciona com jogos que existem na Steam.
- Roda quando você manda rodar. Ainda não há agendador embutido.
- Os nomes de funções e variáveis estão em português por enquanto.

### Próximos passos

- Testes automáticos (`unittest`) para as funções principais.
- Rodar uma vez por dia com o Agendador de Tarefas do Windows.
- Filtrar promoções e anúncios repetidos.
- Traduzir os nomes de funções e variáveis para inglês.

### Dados e privacidade

Só dados públicos são usados, além da sua própria biblioteca da Steam, se você escolher importá-la. A chave de API fica em variáveis de ambiente, e a sua lista pessoal de jogos e as notas ficam fora do Git.
