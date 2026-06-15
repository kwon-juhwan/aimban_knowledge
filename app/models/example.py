from dataclasses import dataclass

@dataclass
class Example:
    id: int | None = None
    tool_type: str = ""
    brand_id: int | None = None
    product_id: int | None = None
    title: str = ""
    input_snapshot: str = ""
    output_markdown: str = ""
    rating: str = "good"
    is_favorite: int = 0
