from app.storage.repositories import insert, now, rows, update

FIELDS = ["brand_id", "name", "category", "description", "features", "benefits", "target_customer", "price_range", "competitors", "keywords", "cautions"]

def list_products(brand_id: int | None = None) -> list[dict]:
    if brand_id:
        return rows("SELECT * FROM products WHERE brand_id=? ORDER BY updated_at DESC", (brand_id,))
    return rows("SELECT * FROM products ORDER BY updated_at DESC")

def save_product(data: dict, item_id: int | None = None) -> int:
    payload = {k: data.get(k) for k in FIELDS}
    payload["updated_at"] = now()
    if item_id:
        update("products", item_id, payload)
        return item_id
    payload["created_at"] = payload["updated_at"]
    return insert("products", payload)
