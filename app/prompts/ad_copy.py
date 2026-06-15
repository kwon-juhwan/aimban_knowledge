TOOL_TYPE = "ad_copy"
SYSTEM_INSTRUCTION = "퍼포먼스 광고에 사용할 후킹, 전환, CTA 카피를 작성한다."
OUTPUT_FORMAT = """# 광고문구 제안

## 1. 광고 전략 요약

## 2. 후킹 문구

## 3. 구매 전환형 문구

## 4. 문제 해결형 문구

## 5. 혜택 강조형 문구

## 6. A/B 테스트 문구

## 7. CTA 문구

## 8. 사용 시 주의사항"""
def build_user_instruction(input_data: dict) -> str:
    return f"광고문구 생성 요청 입력:\n{input_data}"
