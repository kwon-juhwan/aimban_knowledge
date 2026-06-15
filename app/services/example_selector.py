from app.storage.repositories import rows


def select_examples(tool_type: str, brand_id: int | None, product_id: int | None, limit: int = 3) -> list[dict]:
    candidates: list[dict] = []
    seen: set[int] = set()
    queries = [
        ("product_id=? AND rating='good'", (product_id,)) if product_id else None,
        ("brand_id=? AND rating='good'", (brand_id,)) if brand_id else None,
        ("is_favorite=1", ()),
        ("rating='good'", ()),
    ]
    for query in [q for q in queries if q]:
        condition, params = query
        for ex in rows(f"SELECT * FROM examples WHERE tool_type=? AND {condition} ORDER BY created_at DESC", (tool_type, *params)):
            if ex["id"] not in seen:
                seen.add(ex["id"])
                candidates.append(ex)
            if len(candidates) >= limit:
                return candidates
    return candidates
