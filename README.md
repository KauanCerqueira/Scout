# Scout

Sistema local multi-perfil para discovery, avaliação e candidatura assistida a
vagas. A documentação de produto e arquitetura está em [docs/README.md](docs/README.md).

## Desenvolvimento local

O backend está em `backend/` e o painel em `panel/`.

```powershell
cd A:\Scout
python -m pip install -e ".[dev]"
python -m alembic upgrade head
python -m uvicorn backend.app.main:app --reload --port 8000
```

Em outro PowerShell:

```powershell
cd A:\Scout\panel
npm.cmd install
npm.cmd run dev
```

O Next.js usa `3000` ou `3001` quando a primeira porta está ocupada. A API
continua em `8000`. Redis deve rodar no WSL para workers e agendamento; API e
painel podem ser usados sem Redis durante edição e testes locais.

### Redis e workers no Windows

A instalação local validada usa a distro WSL `ScoutUbuntu`:

```powershell
wsl.exe -d ScoutUbuntu -u root -- systemctl start redis-server
python -c "from backend.app.workers.queue import redis_connection; print(redis_connection().ping())"
python -m rq.cli worker scout-discovery --url redis://localhost:6379/0
```

O segundo comando deve imprimir `True`. O serviço `redis-server` está
habilitado para iniciar com a distro, mas uma distro WSL parada não é iniciada
por uma conexão TCP do Windows; execute sempre o primeiro comando antes do
worker após reiniciar o Windows ou encerrar o WSL.

Para iniciar Redis, worker e agendador diário juntos (processos ocultos):

```powershell
cd A:\Scout
powershell.exe -ExecutionPolicy Bypass -File .\scripts\start-workers.ps1
```

Para enfileirar uma rodada imediatamente (funciona mesmo quando a pasta de
scripts do Python do usuário não está no `PATH`):

```powershell
python -m backend.app.workers.cli
```
