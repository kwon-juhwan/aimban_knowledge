from nicegui import ui
from app.services.feedback_service import rate_generation, save_generation_as_example
from app.services.generation_service import generate
from app.ui.components import brand_options, product_options
from app.ui.layout import page_frame
from app.ui.state import TOOL_LABELS


def render(tool_type: str):
    page_frame(TOOL_LABELS[tool_type])
    brand = ui.select(brand_options(), label="브랜드 선택").classes("w-full")
    product = ui.select(product_options(), label="제품 선택").classes("w-full")
    request = ui.textarea("추가 요청/입력값").classes("w-full")
    result_state = {"id": None}
    result = ui.markdown("생성 결과가 여기에 표시됩니다.").classes("w-full border p-4 rounded")

    def run_generate():
        try:
            data = generate(tool_type, brand.value, product.value, {"request": request.value})
            result_state["id"] = data["id"]
            result.content = data["output_markdown"]
            ui.notify("생성 완료")
        except Exception as exc:
            ui.notify(str(exc), type="negative")

    def rate(rating: str):
        if not result_state["id"]:
            ui.notify("먼저 생성해 주세요.", type="warning")
            return
        rate_generation(result_state["id"], rating)
        if rating == "good":
            save_generation_as_example(result_state["id"])
        ui.notify("평가가 저장되었습니다.")

    ui.button("생성", on_click=run_generate).props("color=primary")
    with ui.row():
        ui.button("복사", on_click=lambda: ui.run_javascript("navigator.clipboard.writeText(document.querySelector('.nicegui-markdown').innerText)"))
        ui.button("👍 좋음", on_click=lambda: rate("good"))
        ui.button("👎 별로", on_click=lambda: rate("bad"))
