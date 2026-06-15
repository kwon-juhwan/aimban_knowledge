from app.config import OPENAI_MODEL
from app.openai_client import generate_markdown
from app.services.example_selector import select_examples
from app.services.prompt_builder import build_messages
from app.storage.repositories import insert, json_dumps, now, row


def generate(tool_type: str, brand_id: int | None, product_id: int | None, input_data: dict) -> dict:
    brand = row("SELECT * FROM brand_profiles WHERE id=?", (brand_id,)) if brand_id else None
    product = row("SELECT * FROM products WHERE id=?", (product_id,)) if product_id else None
    examples = select_examples(tool_type, brand_id, product_id)
    messages = build_messages(tool_type, brand, product, examples, input_data)
    output = generate_markdown(messages)
    generation_id = insert("generations", {
        "tool_type": tool_type, "brand_id": brand_id, "product_id": product_id, "input_data": json_dumps(input_data),
        "prompt_messages": json_dumps(messages), "output_markdown": output, "model": OPENAI_MODEL, "feedback": "none", "created_at": now(),
    })
    return {"id": generation_id, "tool_type": tool_type, "output_markdown": output, "model": OPENAI_MODEL}
