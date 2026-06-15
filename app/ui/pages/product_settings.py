from nicegui import ui
from app.services.product_service import list_products, save_product
from app.ui.components import brand_options
from app.ui.layout import page_frame

FIELDS = [("name", "제품명"), ("category", "카테고리"), ("description", "제품 설명"), ("features", "주요 특징"), ("benefits", "고객 혜택"), ("target_customer", "타겟 고객"), ("price_range", "가격대"), ("competitors", "경쟁 상품"), ("keywords", "핵심 키워드"), ("cautions", "주의사항")]

def render():
    page_frame("제품 정보")
    brand = ui.select(brand_options(), label="브랜드 선택").classes("w-full")
    inputs = {k: ui.textarea(label).classes("w-full") if k != "name" else ui.input(label).classes("w-full") for k, label in FIELDS}
    def submit():
        data = {k: v.value for k, v in inputs.items()}
        data["brand_id"] = brand.value
        save_product(data)
        ui.notify("제품이 저장되었습니다.")
    ui.button("제품 저장", on_click=submit)
    ui.separator()
    for p in list_products():
        ui.label(f"#{p['id']} {p['name']} - {p.get('category') or ''}")
