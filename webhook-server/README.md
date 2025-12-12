# Webhook Server (WhatsApp Cloud API / Meta)

Servidor local para receber webhooks do WhatsApp Cloud API (Meta), salvar tudo em SQLite e permitir inspecionar via API.

## Endpoints
- `GET /health`
- `GET /webhook` (verificação: `hub.challenge`)
- `POST /webhook` (recebimento de eventos)
- `GET /events?limit=50`
- `GET /events/{id}`

## Pré-requisitos
- Python 3.10+ (recomendado 3.12)
- VS Code com a extensão oficial de Python

## Configuração
Este projeto usa variáveis de ambiente (o VS Code já injeta algumas via `.vscode/launch.json`).

Variáveis:
- `WHATSAPP_VERIFY_TOKEN` (obrigatório para validar o GET de verificação)
- `META_APP_SECRET` (opcional, recomendado: valida `X-Hub-Signature-256` no POST)
- `DATABASE_PATH` (default: `data/events.db`)

Arquivo exemplo:
- `.env.example`

Importante:
- Não commite `.env` com segredos (já está no `.gitignore`).

## Rodar no VS Code (mais simples)
1) Abra a pasta `webhook-server` no VS Code.
2) Primeira vez: `Terminal -> Run Task -> Webhook: Setup`
3) Depois aperte **F5** e escolha **Webhook Server (uvicorn)**.

Servidor:
- http://localhost:8000
- Swagger: http://localhost:8000/docs

## Testes locais (PowerShell)
### 1) Health
```powershell
Invoke-RestMethod http://localhost:8000/health
```

### 2) Teste da verificação (GET /webhook)
```powershell
Invoke-WebRequest "http://localhost:8000/webhook?hub.mode=subscribe&hub.verify_token=meu_token_12345&hub.challenge=999" | Select-Object -Expand Content
```

### 3) Teste de recebimento (POST /webhook)
```powershell
Invoke-RestMethod -Method POST -Uri http://localhost:8000/webhook -ContentType 'application/json' -Body '{"object":"whatsapp_business_account","entry":[{"changes":[{"field":"messages","value":{"messages":[{"from":"5511999999999","id":"wamid.TESTE","timestamp":"123","type":"text","text":{"body":"oi"}}]}}]}]}'
```

### 4) Ver eventos salvos
```powershell
Invoke-RestMethod http://localhost:8000/events
```

## WhatsApp Cloud API (Meta)
### Verificação do webhook (obrigatório)
A Meta valida seu endpoint chamando:
- `GET /webhook?hub.mode=subscribe&hub.verify_token=...&hub.challenge=...`

Se o `hub.verify_token` bater com `WHATSAPP_VERIFY_TOKEN`, o servidor responde com o `hub.challenge` (texto puro).

### Assinatura (opcional, recomendado)
Se você configurar `META_APP_SECRET`, o servidor valida:
- `X-Hub-Signature-256: sha256=<hex>`

## Publicar no GitHub (passo a passo)
### 1) Inicializar o repositório local
Abra um PowerShell na pasta do projeto:
```powershell
cd "C:\Users\adrie\Documents\webhook-server"
git init
git add .
git commit -m "Initial webhook server (WhatsApp Cloud API)"
```

Se o Git pedir nome/email:
```powershell
git config --global user.name "Seu Nome"
git config --global user.email "seuemail@exemplo.com"
```

### 2) Criar o repositório no GitHub
No site do GitHub:
- New repository
- Nome: `webhook-server` (ou o que você quiser)
- Não marque para criar README (você já tem)

### 3) Fazer push
Troque `SEU_USUARIO` pelo seu usuário:
```powershell
git remote add origin https://github.com/SEU_USUARIO/webhook-server.git
git branch -M main
git push -u origin main
```
