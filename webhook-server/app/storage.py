from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class StoredEvent:
    id: int
    received_at: str
    path: str
    method: str
    signature_valid: bool
    headers_json: str
    body_text: str


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def get_conn(db_path: str) -> sqlite3.Connection:
    _ensure_parent_dir(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    with get_conn(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                received_at TEXT NOT NULL,
                path TEXT NOT NULL,
                method TEXT NOT NULL,
                signature_valid INTEGER NOT NULL,
                headers_json TEXT NOT NULL,
                body_text TEXT NOT NULL
            );
            """
        )
        conn.commit()


def insert_event(
    db_path: str,
    *,
    path: str,
    method: str,
    signature_valid: bool,
    headers: Dict[str, str],
    body: bytes,
) -> int:
    received_at = datetime.now(timezone.utc).isoformat()
    headers_json = json.dumps(headers, ensure_ascii=False, sort_keys=True)

    # tenta armazenar body como texto UTF-8; se falhar, guarda repr
    try:
        body_text = body.decode("utf-8")
    except UnicodeDecodeError:
        body_text = repr(body)

    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO events (received_at, path, method, signature_valid, headers_json, body_text)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (received_at, path, method, 1 if signature_valid else 0, headers_json, body_text),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_events(db_path: str, limit: int = 50) -> List[StoredEvent]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, received_at, path, method, signature_valid, headers_json, body_text
            FROM events
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        StoredEvent(
            id=int(r["id"]),
            received_at=str(r["received_at"]),
            path=str(r["path"]),
            method=str(r["method"]),
            signature_valid=bool(int(r["signature_valid"])),
            headers_json=str(r["headers_json"]),
            body_text=str(r["body_text"]),
        )
        for r in rows
    ]


def get_event(db_path: str, event_id: int) -> Optional[StoredEvent]:
    with get_conn(db_path) as conn:
        r = conn.execute(
            """
            SELECT id, received_at, path, method, signature_valid, headers_json, body_text
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

    if not r:
        return None

    return StoredEvent(
        id=int(r["id"]),
        received_at=str(r["received_at"]),
        path=str(r["path"]),
        method=str(r["method"]),
        signature_valid=bool(int(r["signature_valid"])),
        headers_json=str(r["headers_json"]),
        body_text=str(r["body_text"]),
    )
