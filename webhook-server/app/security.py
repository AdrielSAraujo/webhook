from __future__ import annotations

import hmac
import hashlib


def compute_hmac_sha256_hex(secret: str, payload: bytes) -> str:
    mac = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256)
    return mac.hexdigest()


def verify_meta_x_hub_signature_256(app_secret: str, payload: bytes, header_value: str) -> bool:
    """Valida header X-Hub-Signature-256 (formato: 'sha256=<hex>').

    Para webhooks do ecossistema Meta (Facebook/Instagram/WhatsApp Cloud API).
    """
    if not app_secret:
        # Se não há segredo configurado, não valida assinatura.
        return True

    if not header_value:
        return False

    value = header_value.strip()
    if value.lower().startswith("sha256="):
        value = value.split("=", 1)[1].strip()

    expected = compute_hmac_sha256_hex(app_secret, payload)
    return hmac.compare_digest(expected, value.lower())
