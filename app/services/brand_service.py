from app.storage.repositories import insert, now, rows, update

FIELDS = ["name", "description", "target_customer", "tone_keywords", "writing_style", "brand_values", "forbidden_words", "preferred_words"]

def list_brands() -> list[dict]:
    return rows("SELECT * FROM brand_profiles ORDER BY updated_at DESC")

def save_brand(data: dict, item_id: int | None = None) -> int:
    payload = {k: data.get(k, "") for k in FIELDS}
    payload["updated_at"] = now()
    if item_id:
        update("brand_profiles", item_id, payload)
        return item_id
    payload["created_at"] = payload["updated_at"]
    return insert("brand_profiles", payload)
