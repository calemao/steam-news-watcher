# Changelog / Histórico de versões

All notable changes to this project are listed here, newest first. / Todas as mudanças importantes do projeto, da mais nova para a mais antiga.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/) while it is still in `0.x`.

## [Unreleased]

### Fixed
- An invalid response from a single game could crash the whole run; that game is now skipped and retried next time. / Uma resposta inválida de um único jogo podia derrubar a execução inteira; agora o jogo é pulado e tentado na próxima.
- Official announcements could be missed, because only 3 news items were requested before filtering by source. The script now asks for up to 10 official announcements. / Anúncios oficiais podiam ser perdidos, porque só 3 notícias eram pedidas antes do filtro por fonte. Agora o script pede até 10 anúncios oficiais.

### Upgrading / Ao atualizar
- The first run after updating may write notes for older announcements. To avoid it, delete `vistos.json` before running. / A primeira execução depois de atualizar pode gerar notas de anúncios antigos. Para evitar, apague o `vistos.json` antes de rodar.

## [0.4.0] - 2026-12-29

Notes go straight to your Obsidian vault. / Os avisos vão direto para o seu cofre do Obsidian.

### Added
- `VIGIA_PASTA_AVISOS` environment variable chooses where the notes are written (default: `avisos/`). / A variável de ambiente `VIGIA_PASTA_AVISOS` escolhe onde as notas são gravadas (padrão: `avisos/`).
- A test for the note header (15 tests in total). / Um teste para o cabeçalho da nota (15 testes no total).

### Changed
- The note header works as Obsidian properties: quoted game name, date and time in one field and the `vigia-steam` tag. / O cabeçalho da nota funciona como propriedades do Obsidian: nome do jogo entre aspas, data e hora em um só campo e a tag `vigia-steam`.

### Fixed
- The scheduled run could crash on news titles with emojis, because the log used the old Windows encoding; `rodar_vigia.bat` now forces UTF-8. / A execução agendada podia falhar em títulos com emoji, porque o log usava a codificação antiga do Windows; o `rodar_vigia.bat` agora força UTF-8.
- Commit count of the first version in the README progress table. / Número de commits da primeira versão na tabela de progresso do README.

## [0.3.0] - 2026-12-29

Faster, safer, tested and scheduled. / Mais rápido, mais seguro, testado e agendado.

### Added
- Requests to Steam run in parallel (8 at a time) with a 10 s timeout; checking 100 games dropped from 19.8 s to about 2.7 s. / Pedidos em paralelo (8 por vez) com limite de 10 s; verificar 100 jogos caiu de 19,8 s para cerca de 2,7 s.
- Games that fail to answer are skipped and retried on the next run. / Jogos que não respondem são pulados e tentados de novo na próxima execução.
- Promotion filter (`FILTRAR_PROMOCOES`) and one note per repeated announcement. / Filtro de promoções e uma nota só por anúncio repetido.
- 14 automatic tests (`python -m unittest -v`). / 14 testes automáticos.
- `rodar_vigia.bat` to run the watcher every day with the Windows Task Scheduler, logging to `vigia.log`. / `rodar_vigia.bat` para rodar todo dia no Agendador de Tarefas do Windows, com registro em `vigia.log`.
- `jogos.exemplo.json` as a starting list. / `jogos.exemplo.json` como lista inicial.
- Friendly message when `jogos.json` is missing. / Mensagem clara quando falta o `jogos.json`.
- Complete README in English and Portuguese. / README completo em inglês e português.

### Changed
- `vigia.py` and `puxar_jogos.py` have a `main()` and can be imported without running. / `vigia.py` e `puxar_jogos.py` têm `main()` e podem ser importados sem executar.
- `jogos.json` (your personal list) is no longer tracked by Git. / O `jogos.json` (sua lista pessoal) deixou de ser versionado.

## [0.2.0] - 2026-12-24

Import your Steam library. / Importar a biblioteca da Steam.

### Added
- `puxar_jogos.py`: reads the owned games from Steam's Web API, filters by hours played (12 h by default) and merges them into `jogos.json` without duplicates. / Lê os jogos da conta pela Web API da Steam, filtra por horas jogadas (12 h por padrão) e junta ao `jogos.json` sem duplicar.
- The key and the SteamID come from environment variables (`STEAM_API_KEY`, `STEAM_ID`). / A chave e o SteamID vêm de variáveis de ambiente.
- README section "Import your Steam library". / Seção do README sobre a importação.

## [0.1.0] - 2026-12-23

First working version. / Primeira versão funcional.

### Added
- `vigia.py`: reads a list of games, asks Steam's public news API for the official announcements and detects which ones are new. / Lê uma lista de jogos, consulta a API pública de notícias da Steam e detecta as novas.
- `vistos.json` remembers what was already seen; the first run only learns and writes nothing. / Memória do que já foi visto; a primeira execução só aprende.
- One Markdown note per new post in `avisos/`. / Uma nota em Markdown por notícia nova.
- First public release on GitHub with a bilingual README. / Primeira publicação no GitHub com README bilíngue.
