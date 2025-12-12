from __future__ import annotations

import json
from typing import Any, Dict

from fastapi import FastAPI, Request, Response, HTTPException

from app.settings import get_settings
from app.security import verify_meta_x_hub_signature_256
from app import storage

settings = get_settings()
app = FastAPI(title="Webhook Server", version="1.0.0")


@app.on_event("startup")
def _startup() -> None:
    storage.init_db(settings.database_path)


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "ok": True,
        "service": "webhook-server",
    }


@app.get("/webhook")
async def webhook_verify(request: Request) -> Response:
    """Verificação do WhatsApp Cloud API (Meta).

    A Meta chama GET com query params:
    - hub.mode
    - hub.verify_token
    - hub.challenge

    Se verify_token bater, devolvemos o challenge (texto puro).
    """

    mode = request.query_params.get("hub.mode", "")
    verify_token = request.query_params.get("hub.verify_token", "")
    challenge = request.query_params.get("hub.challenge", "")

    if mode != "subscribe":
        raise HTTPException(status_code=400, detail="invalid hub.mode")

    if not settings.whatsapp_verify_token:
        # Ajuda a diagnosticar: se você esqueceu de configurar a env.
        raise HTTPException(status_code=500, detail="WHATSAPP_VERIFY_TOKEN not configured")

    if verify_token != settings.whatsapp_verify_token:
        raise HTTPException(status_code=403, detail="invalid verify token")

    return Response(content=challenge, media_type="text/plain")


@app.post("/webhook")
async def webhook_receive(request: Request) -> Dict[str, Any]:
    raw_body = await request.body()

    # Assinatura Meta (opcional, depende de você configurar META_APP_SECRET)
    signature_header = request.headers.get("x-hub-signature-256", "")
    signature_valid = verify_meta_x_hub_signature_256(settings.meta_app_secret, raw_body, signature_header)

    if settings.meta_app_secret and not signature_valid:
        raise HTTPException(status_code=401, detail="invalid signature")

    headers: Dict[str, str] = {k: v for k, v in request.headers.items()}

    event_id = storage.insert_event(
        settings.database_path,
        path=str(request.url.path),
        method=str(request.method),
        signature_valid=signature_valid,
        headers=headers,
        body=raw_body,
    )

    # tenta interpretar JSON (só pra retornar um resumo)
    parsed: Any = None
    try:
        parsed = json.loads(raw_body.decode("utf-8")) if raw_body else None
    except Exception:
        parsed = None

    return {
        "ok": True,
        "event_id": event_id,
        "signature_valid": signature_valid,
        "json": parsed,
    }


@app.get("/events")
def events(limit: int = 50) -> Dict[str, Any]:
    items = storage.list_events(settings.database_path, limit=limit)
    return {
        "count": len(items),
        "items": [
            {
                "id": e.id,
                "received_at": e.received_at,
                "path": e.path,
                "method": e.method,
                "signature_valid": e.signature_valid,
            }
            for e in items
        ],
    }


@app.get("/events/{event_id}")
def event_detail(event_id: int) -> Dict[str, Any]:
    e = storage.get_event(settings.database_path, event_id)
    if not e:
        raise HTTPException(status_code=404, detail="not found")

    # headers são retornados já como JSON string também (pra facilitar copiar/colar)
    try:
        headers_obj = json.loads(e.headers_json)
    except Exception:
        headers_obj = e.headers_json

    return {
        "id": e.id,
        "received_at": e.received_at,
        "path": e.path,
        "method": e.method,
        "signature_valid": e.signature_valid,
        "headers": headers_obj,
        "body": e.body_text,
    }
