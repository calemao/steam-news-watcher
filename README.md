# steam-news-watcher

A small Python script that watches the official Steam news of the games you follow and saves each new post as a Markdown note. No third-party libraries. Checking 100 games takes about 6 seconds, and promotions are filtered out.

> **Status:** work in progress (started on 2026-12-23). It is a learning project, built step by step.

**Contents:** [How it works](#how-it-works) · [Quick start](#quick-start) · [Usage](#usage) · [Import your Steam library](#import-your-steam-library-optional) · [Project files](#project-files) · [Run it every day](#run-it-every-day-windows) · [Tests](#tests) · [Troubleshooting](#troubleshooting) · [Known limitations](#known-limitations) · [Progress](#progress) · [Roadmap](#roadmap) · [Data and privacy](#data-and-privacy) · [Português](#português)

## How it works

1. Reads your list of games from `jogos.json`.
2. Asks Steam's public news API for the latest official announcements of each game (up to 10 per game, 8 requests at the same time, 10 s timeout each).
3. Keeps only the official announcements (`steam_community_announcements`).
4. Compares them with `vistos.json`, the list of news already seen (identified by `gid`).
5. Skips promotions (sales, discounts, bundles, "% off") and posts whose title was already seen in the same run, which happens when a publisher sends the same announcement to several of its games.
6. Writes one Markdown note per remaining new post in the `avisos/` folder.

On the very first run (when `vistos.json` does not exist yet) everything is marked as seen and no notes are written, so you are not flooded with old news. From the second run on, only genuinely new posts generate notes.

If a request fails (no connection, timeout), or the response is invalid, that game is skipped with a `falhou:` message. Its news is not marked as seen, so it is tried again on the next run.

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

- **Output:** one note per new post, named `avisos/YYYY-MM-DD - <gid>.md`, with front matter (`jogo`, `data`, `tags`), the title, the summary and the link. The notes are plain Markdown, so they open fine in Obsidian or any editor. To write them somewhere else, such as a folder inside your Obsidian vault, set `VIGIA_PASTA_AVISOS` (on Windows: `setx VIGIA_PASTA_AVISOS "C:\path\to\folder"`, then open a new terminal).
- **Console:** `== game ==` for each game checked, `NOVA: title` for each new post, and `Tempo total: N s` at the end.
- **A game you add later:** its latest posts count as new on the next run and generate notes once. To avoid that, delete `vistos.json` before the run: it will be treated as a first run.
- **Promotion filter:** controlled by `FILTRAR_PROMOCOES` (`True` by default) and the pattern `PADRAO_PROMOCAO` at the top of `vigia.py`. Set it to `False` to receive everything. Ignored posts are still marked as seen, and the number of ignored posts is printed at the end of the run.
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

## Run it every day (Windows)

`rodar_vigia.bat` runs `vigia.py` from its own folder and appends the console output to `vigia.log` (ignored by Git). Schedule it with the Windows Task Scheduler:

```powershell
schtasks /Create /SC DAILY /TN "Steam news watcher" /TR "C:\path\to\steam-news-watcher\rodar_vigia.bat" /ST 09:00
```

- Replace the path with the real folder of the project. Use `where python` to check that `python` is available in your PATH.
- To check or run it by hand: `schtasks /Query /TN "Steam news watcher"` and `schtasks /Run /TN "Steam news watcher"`. To remove it: `schtasks /Delete /TN "Steam news watcher"`.
- If your computer is off at the scheduled time, open the task in *Task Scheduler* → *Properties* → *Settings* and enable *Run task as soon as possible after a scheduled start is missed*.
- Run `python vigia.py` once by hand first, so that `vistos.json` exists and the first scheduled run does not just "learn" the news.

## Tests

The core functions have automatic tests that need no internet and no Steam key:

```powershell
python -m unittest -v
```

`test_vigia.py` covers `separar_novas`, the promotion filter (`eh_promocao`), the note header, the error handling and the request URL; `test_puxar_jogos.py` covers `filtrar_por_horas`, `ordenar_por_horas` and `juntar_jogos`.

## Project files

| File | What it is | In Git? |
|---|---|---|
| `vigia.py` | The news watcher. Run it every time you want to check for news. | yes |
| `puxar_jogos.py` | Imports your Steam library into `jogos.json` (optional). | yes |
| `jogos.exemplo.json` | Example game list to copy from. | yes |
| `rodar_vigia.bat` | Runs `vigia.py` and logs the output, for the Task Scheduler. | yes |
| `test_vigia.py`, `test_puxar_jogos.py` | Automatic tests. | yes |
| `jogos.json` | Your personal game list. | no (ignored) |
| `vistos.json` | `gid` of every news item already seen. Delete it to start over. | no (ignored) |
| `avisos/` | The generated Markdown notes. | no (ignored) |
| `jogos_steam.json` | Report of the last library import. | no (ignored) |
| `vigia.log` | Console output of the scheduled runs. | no (ignored) |

## Troubleshooting

- **`jogos.json não encontrado`:** copy `jogos.exemplo.json` to `jogos.json` (see Quick start).
- **The scheduled task does not run or writes nothing:** open `vigia.log`; check the path inside the task and that `python` is in the PATH (`where python`).
- **A lot of `NOVA:` lines on a run that should be quiet:** `vistos.json` is missing or incomplete. Delete it and run once to rebuild it, then run again.
- **`falhou: ...` for some games:** temporary network problem or a slow response. Run again; the game is retried automatically.
- **`puxar_jogos.py` says the key or ID is missing:** set `STEAM_API_KEY` and `STEAM_ID`, then restart the terminal and the editor.
- **The imported list is empty:** set *Game details* to *Public* in your Steam privacy settings.
- **In VS Code, the script that runs is `tempCodeRunnerFile.py`:** this comes from the Code Runner extension. Run `python vigia.py` in the terminal instead.

## Known limitations

- Only the 10 latest official announcements of each game are checked, and the summary is cut at 200 characters (`count` and `maxlength` in the request URL).
- The promotion filter is based on words in the title, so it can miss an unusual promotion or, rarely, hide a real post that mentions a sale. Tune `PADRAO_PROMOCAO` if needed.
- When the same announcement appears for several games, only one note is written, and it names the first game found.
- Only games that exist on Steam are supported.
- It has no scheduler of its own; use the Task Scheduler as described above.
- Names of functions and variables are in Portuguese for now.

## Progress

How the project evolved from the first working version to today. The full history is in the [changelog](CHANGELOG.md), and each version is tagged under [Releases](https://github.com/calemao/steam-news-watcher/releases).

| | First version (0.1.0) | Now (0.4.0) |
|---|---|---|
| Games followed | 4 | 100 (imported from a Steam library) |
| Time to check 100 games | 19.8 s | 6.0 s |
| Automatic tests | 0 | 17 |
| How it runs | by hand | every day, by itself |
| Promotions and repeated posts | every post became a note | filtered |
| Commits | 3 | 18 |

| Version | Date | Highlights |
|---|---|---|
| 0.4.0 | 2026-12-29 | Notes can go straight into an Obsidian vault |
| 0.3.0 | 2026-12-29 | Parallel requests, error handling, tests, promotion filter, daily scheduling |
| 0.2.0 | 2026-12-24 | Import your Steam library |
| 0.1.0 | 2026-12-23 | First working version, published on GitHub |

## Roadmap

- Rename functions and variables to English.
- Choose the games to follow by name instead of `appid`.
- Desktop notification for new posts.

## Data and privacy

Only public data is used, plus your own Steam library if you choose to import it. Your API key stays in environment variables, and your personal game list and notes are kept out of Git.

---

## Português

Script em Python que acompanha as notícias oficiais da Steam dos jogos que você segue e grava cada novidade como uma nota em Markdown. Não usa bibliotecas externas. Verificar 100 jogos leva cerca de 6 segundos, e as promoções são filtradas.

> **Status:** em desenvolvimento (iniciado em 23/12/2026). É um projeto de estudo, feito passo a passo.

### Como funciona

1. Lê a sua lista de jogos em `jogos.json`.
2. Consulta a API pública de notícias da Steam e pede os anúncios oficiais de cada jogo (até 10 por jogo, 8 pedidos ao mesmo tempo, com limite de 10 s cada).
3. Mantém só os anúncios oficiais (`steam_community_announcements`).
4. Compara com o `vistos.json`, a lista de notícias já vistas (identificadas pelo `gid`).
5. Ignora promoções (liquidações, descontos, pacotes, "% off") e notícias cujo título já apareceu na mesma execução, o que acontece quando uma publicadora manda o mesmo anúncio para vários jogos dela.
6. Grava uma nota em Markdown para cada notícia nova que sobrar na pasta `avisos/`.

Na primeira execução (quando o `vistos.json` ainda não existe), tudo é marcado como já visto e nenhuma nota é criada, para você não receber uma enxurrada de notícias antigas. A partir da segunda execução, só o que é realmente novo gera notas.

Se um pedido falhar (sem conexão, tempo esgotado, resposta inválida), o jogo é pulado com a mensagem `falhou:`. As notícias dele não são marcadas como vistas, então ele é tentado de novo na próxima execução.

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

- **Saída:** uma nota por notícia nova, com o nome `avisos/AAAA-MM-DD - <gid>.md`, contendo o cabeçalho (`jogo`, `data`, `tags`), o título, o resumo e o link. São arquivos Markdown comuns, que abrem no Obsidian ou em qualquer editor. Para gravar em outro lugar, como uma pasta do seu cofre do Obsidian, defina `VIGIA_PASTA_AVISOS` (no Windows: `setx VIGIA_PASTA_AVISOS "C:\caminho\da\pasta"` e abra um terminal novo).
- **Console:** `== jogo ==` para cada jogo verificado, `NOVA: título` para cada notícia nova e `Tempo total: N s` no final.
- **Jogo adicionado depois:** as últimas notícias dele contam como novas na próxima execução e geram notas uma vez. Para evitar isso, apague o `vistos.json` antes de rodar: será tratado como primeira execução.
- **Filtro de promoções:** controlado por `FILTRAR_PROMOCOES` (`True` por padrão) e pelo padrão `PADRAO_PROMOCAO`, no início do `vigia.py`. Coloque `False` para receber tudo. As notícias ignoradas continuam marcadas como vistas, e o total de ignoradas aparece no fim da execução.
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

### Rodar todo dia (Windows)

O `rodar_vigia.bat` executa o `vigia.py` a partir da própria pasta e acrescenta a saída do console ao `vigia.log` (fora do Git). Agende com o Agendador de Tarefas do Windows:

```powershell
schtasks /Create /SC DAILY /TN "Steam news watcher" /TR "C:\caminho\para\steam-news-watcher\rodar_vigia.bat" /ST 09:00
```

- Troque o caminho pela pasta real do projeto. Use `where python` para conferir que o `python` está no PATH.
- Para consultar ou rodar na hora: `schtasks /Query /TN "Steam news watcher"` e `schtasks /Run /TN "Steam news watcher"`. Para remover: `schtasks /Delete /TN "Steam news watcher"`.
- Se o computador estiver desligado no horário, abra a tarefa no *Agendador de Tarefas* → *Propriedades* → *Configurações* e marque *Executar a tarefa assim que possível após uma inicialização agendada ser perdida*.
- Rode `python vigia.py` uma vez à mão antes, para o `vistos.json` existir e a primeira execução agendada não ser só de "aprendizado".

### Testes

As funções principais têm testes automáticos que não precisam de internet nem de chave da Steam:

```powershell
python -m unittest -v
```

O `test_vigia.py` cobre `separar_novas`, o filtro de promoções (`eh_promocao`), o cabeçalho da nota, o tratamento de erros e a URL do pedido; o `test_puxar_jogos.py` cobre `filtrar_por_horas`, `ordenar_por_horas` e `juntar_jogos`.

### Arquivos do projeto

| Arquivo | O que é | No Git? |
|---|---|---|
| `vigia.py` | O vigia de notícias. Rode sempre que quiser verificar novidades. | sim |
| `puxar_jogos.py` | Importa a sua biblioteca da Steam para o `jogos.json` (opcional). | sim |
| `jogos.exemplo.json` | Lista de exemplo para copiar. | sim |
| `rodar_vigia.bat` | Executa o `vigia.py` e registra a saída, para o Agendador de Tarefas. | sim |
| `test_vigia.py`, `test_puxar_jogos.py` | Testes automáticos. | sim |
| `jogos.json` | A sua lista pessoal de jogos. | não (ignorado) |
| `vistos.json` | `gid` de cada notícia já vista. Apague para recomeçar. | não (ignorado) |
| `avisos/` | As notas em Markdown geradas. | não (ignorado) |
| `jogos_steam.json` | Relatório da última importação da biblioteca. | não (ignorado) |
| `vigia.log` | Saída do console das execuções agendadas. | não (ignorado) |

### Solução de problemas

- **`jogos.json não encontrado`:** copie `jogos.exemplo.json` para `jogos.json` (veja o Início rápido).
- **A tarefa agendada não roda ou não grava nada:** abra o `vigia.log`; confira o caminho dentro da tarefa e se o `python` está no PATH (`where python`).
- **Muitas linhas `NOVA:` em uma execução que deveria ser silenciosa:** o `vistos.json` não existe ou está incompleto. Apague-o e rode uma vez para reconstruí-lo; depois rode de novo.
- **`falhou: ...` em alguns jogos:** problema temporário de rede ou resposta lenta. Rode de novo; o jogo é tentado automaticamente.
- **O `puxar_jogos.py` diz que falta a chave ou o ID:** defina `STEAM_API_KEY` e `STEAM_ID` e reinicie o terminal e o editor.
- **A lista importada vem vazia:** deixe *Detalhes do jogo* como *Público* nas configurações de privacidade da Steam.
- **No VS Code, o script executado é o `tempCodeRunnerFile.py`:** isso vem da extensão Code Runner. Rode `python vigia.py` no terminal.

### Limitações conhecidas

- Só os 10 últimos anúncios oficiais de cada jogo são verificados, e o resumo é cortado em 200 caracteres (`count` e `maxlength` na URL do pedido).
- O filtro de promoções se baseia em palavras do título, então pode deixar passar uma promoção incomum ou, raramente, esconder uma notícia real que mencione liquidação. Ajuste o `PADRAO_PROMOCAO` se precisar.
- Quando o mesmo anúncio aparece em vários jogos, só uma nota é gravada, com o nome do primeiro jogo encontrado.
- Só funciona com jogos que existem na Steam.
- Não tem agendador próprio; use o Agendador de Tarefas, como descrito acima.
- Os nomes de funções e variáveis estão em português por enquanto.

### Progresso

Como o projeto evoluiu da primeira versão funcional até hoje. O histórico completo está no [changelog](CHANGELOG.md), e cada versão tem uma marcação em [Releases](https://github.com/calemao/steam-news-watcher/releases).

| | Primeira versão (0.1.0) | Agora (0.4.0) |
|---|---|---|
| Jogos acompanhados | 4 | 100 (importados de uma biblioteca da Steam) |
| Tempo para verificar 100 jogos | 19,8 s | 6,0 s |
| Testes automáticos | 0 | 17 |
| Como roda | à mão | todo dia, sozinho |
| Promoções e notícias repetidas | toda notícia virava nota | filtradas |
| Commits | 3 | 18 |

| Versão | Data | Destaques |
|---|---|---|
| 0.4.0 | 29/12/2026 | Avisos direto no cofre do Obsidian |
| 0.3.0 | 29/12/2026 | Pedidos em paralelo, tratamento de erros, testes, filtro de promoções, execução diária agendada |
| 0.2.0 | 24/12/2026 | Importar a sua biblioteca da Steam |
| 0.1.0 | 23/12/2026 | Primeira versão funcional, publicada no GitHub |

### Próximos passos

- Traduzir os nomes de funções e variáveis para inglês.
- Escolher os jogos pelo nome em vez do `appid`.
- Notificação na área de trabalho para notícias novas.

### Dados e privacidade

Só dados públicos são usados, além da sua própria biblioteca da Steam, se você escolher importá-la. A chave de API fica em variáveis de ambiente, e a sua lista pessoal de jogos e as notas ficam fora do Git.
