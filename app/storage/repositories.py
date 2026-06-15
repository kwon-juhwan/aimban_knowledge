import json
from datetime import datetime
from typing import Any
from app.storage.database import db_session


def now() -> str:
    return datetime.utcnow().isoformat(timespec="seconds")


def rows(sql: str, params: tuple = ()) -> list[dict[str, Any]]:
    with db_session() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def row(sql: str, params: tuple = ()) -> dict[str, Any] | None:
    data = rows(sql, params)
    return data[0] if data else None


def insert(table: str, data: dict[str, Any]) -> int:
    keys = list(data)
    placeholders = ",".join("?" for _ in keys)
    with db_session() as conn:
        cur = conn.execute(f"INSERT INTO {table} ({','.join(keys)}) VALUES ({placeholders})", tuple(data[k] for k in keys))
        return int(cur.lastrowid)


def update(table: str, item_id: int, data: dict[str, Any]) -> None:
    sets = ",".join(f"{k}=?" for k in data)
    with db_session() as conn:
        conn.execute(f"UPDATE {table} SET {sets} WHERE id=?", (*data.values(), item_id))


def json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)
