from app.storage.repositories import insert, now, row, update


def rate_generation(generation_id: int, rating: str, comment: str | None = None) -> None:
    if rating not in {"good", "bad"}:
        raise ValueError("rating은 good 또는 bad만 허용됩니다.")
    update("generations", generation_id, {"feedback": rating})
    insert("feedbacks", {"generation_id": generation_id, "rating": rating, "comment": comment or "", "created_at": now()})


def save_generation_as_example(generation_id: int) -> int:
    gen = row("SELECT * FROM generations WHERE id=?", (generation_id,))
    if not gen:
        raise ValueError("생성 이력을 찾을 수 없습니다.")
    return insert("examples", {
        "tool_type": gen["tool_type"], "brand_id": gen["brand_id"], "product_id": gen["product_id"],
        "title": f"좋음 평가 생성 결과 #{generation_id}", "input_snapshot": gen["input_data"],
        "output_markdown": gen["output_markdown"], "rating": "good", "is_favorite": 0, "created_at": now(),
    })
