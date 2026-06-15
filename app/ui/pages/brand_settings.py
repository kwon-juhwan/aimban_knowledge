from nicegui import ui
from app.services.brand_service import list_brands, save_brand
from app.ui.layout import page_frame

FIELDS = [("name", "브랜드명"), ("description", "브랜드 설명"), ("target_customer", "타겟 고객"), ("tone_keywords", "톤앤매너 키워드"), ("writing_style", "작성 스타일"), ("brand_values", "브랜드 핵심 가치"), ("preferred_words", "선호 표현"), ("forbidden_words", "금지 표현")]

def render():
    page_frame("브랜드 톤앤매너")
    inputs = {k: ui.textarea(label).classes("w-full") if k != "name" else ui.input(label).classes("w-full") for k, label in FIELDS}
    def submit():
        save_brand({k: v.value for k, v in inputs.items()})
        ui.notify("브랜드가 저장되었습니다.")
    ui.button("브랜드 저장", on_click=submit)
    ui.separator()
    for b in list_brands():
        ui.label(f"#{b['id']} {b['name']} - {b.get('tone_keywords') or ''}")
