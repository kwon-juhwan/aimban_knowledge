from nicegui import ui
from app.storage.repositories import insert, now, rows
from app.ui.components import brand_options, product_options
from app.ui.layout import page_frame
from app.ui.state import TOOL_LABELS


def render():
    page_frame("좋은 결과 예시")
    tool = ui.select(TOOL_LABELS, label="도구 유형", value="detail_page").classes("w-full")
    brand = ui.select(brand_options(), label="브랜드").classes("w-full")
    product = ui.select(product_options(), label="제품").classes("w-full")
    title = ui.input("예시 제목").classes("w-full")
    input_snapshot = ui.textarea("입력 예시").classes("w-full")
    output_markdown = ui.textarea("출력 예시 Markdown").classes("w-full")
    favorite = ui.checkbox("즐겨찾기")
    def submit():
        insert("examples", {"tool_type": tool.value, "brand_id": brand.value, "product_id": product.value, "title": title.value, "input_snapshot": input_snapshot.value, "output_markdown": output_markdown.value, "rating": "good", "is_favorite": int(bool(favorite.value)), "created_at": now()})
        ui.notify("예시가 저장되었습니다.")
    ui.button("예시 저장", on_click=submit)
    ui.separator()
    for ex in rows("SELECT * FROM examples ORDER BY created_at DESC LIMIT 30"):
        ui.label(f"#{ex['id']} [{ex['tool_type']}] {ex.get('title') or ''}")
