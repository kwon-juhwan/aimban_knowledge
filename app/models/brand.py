from dataclasses import dataclass

@dataclass
class Brand:
    id: int | None = None
    name: str = ""
    description: str = ""
    target_customer: str = ""
    tone_keywords: str = ""
    writing_style: str = ""
    brand_values: str = ""
    forbidden_words: str = ""
    preferred_words: str = ""
