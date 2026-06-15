TOOL_TYPE = "product_name"
SYSTEM_INSTRUCTION = "검색성과 브랜드 톤을 함께 고려해 상품명을 제안한다."
OUTPUT_FORMAT = """# 상품명 제안

## 1. 네이밍 방향

## 2. 검색 최적화형 상품명

## 3. 프리미엄형 상품명

## 4. 감성형 상품명

## 5. 직관형 상품명

## 6. 추천 TOP 5

## 7. 사용 시 주의사항"""
def build_user_instruction(input_data: dict) -> str:
    return f"상품명 생성 요청 입력:\n{input_data}"
