from dataclasses import dataclass

@dataclass
class Feedback:
    id: int | None = None
    generation_id: int | None = None
    rating: str = "none"
    comment: str = ""
