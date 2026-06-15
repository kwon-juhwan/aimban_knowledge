from nicegui import ui
from app.storage.database import init_db
from app.ui.pages import ad_copy, brand_settings, detail_page, examples, product_name, product_settings, sns_content, voc_analysis

PAGES = {
    "브랜드 톤앤매너": brand_settings.render,
    "제품 정보": product_settings.render,
    "좋은 결과 예시": examples.render,
    "상세페이지 기획": detail_page.render,
    "상품명 생성": product_name.render,
    "광고문구 생성": ad_copy.render,
    "SNS 콘텐츠 생성": sns_content.render,
    "VOC 분석": voc_analysis.render,
}


def build_app() -> None:
    init_db()
    with ui.left_drawer().classes("bg-gray-50"):
        ui.label("aimban-ai-marketing").classes("text-lg font-bold p-2")
        for name in PAGES:
            ui.link(name, f"/{name}").classes("block p-2")
    for name, renderer in PAGES.items():
        @ui.page(f"/{name}")
        def page(renderer=renderer):
            renderer()
    @ui.page("/")
    def index():
        ui.label("aimban-ai-marketing").classes("text-3xl font-bold")
        ui.label("브랜드/제품/좋은 예시를 축적하고 다음 생성 프롬프트에 반영하는 로컬 AI 마케팅 작업 시스템입니다.")


build_app()

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="aimban-ai-marketing", reload=False)
