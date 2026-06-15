from nicegui import ui
from app.services.brand_service import list_brands
from app.services.product_service import list_products


def brand_options() -> dict[int, str]:
    return {b["id"]: b["name"] for b in list_brands()}


def product_options() -> dict[int, str]:
    return {p["id"]: p["name"] for p in list_products()}


def markdown_result_card(title: str = "Markdown 결과"):
    with ui.card().classes("w-full"):
        ui.label(title).classes("text-lg font-bold")
        result = ui.markdown("생성 결과가 여기에 표시됩니다.").classes("w-full")
        return result
