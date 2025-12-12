$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot

# Sempre execute a partir da raiz do projeto
Set-Location $root
$env:PYTHONPATH = $root

# Opcional: carregue variáveis de ambiente copiando .env.example para .env e setando aqui.

& (Join-Path $PSScriptRoot "setup.ps1")

$venvPython = Join-Path $root ".venv\Scripts\python.exe"

# Se você quiser setar o segredo aqui, descomente:
# $env:WEBHOOK_SECRET = "seu-segredo"

& $venvPython -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
