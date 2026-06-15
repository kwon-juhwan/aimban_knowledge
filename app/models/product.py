from dataclasses import dataclass

@dataclass
class Product:
    id: int | None = None
    brand_id: int | None = None
    name: str = ""
    category: str = ""
    description: str = ""
    features: str = ""
    benefits: str = ""
    target_customer: str = ""
    price_range: str = ""
    competitors: str = ""
    keywords: str = ""
    cautions: str = ""
