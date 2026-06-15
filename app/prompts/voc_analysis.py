TOOL_TYPE = "voc_analysis"
SYSTEM_INSTRUCTION = "고객 VOC를 긍정/부정/반복 키워드/Pain Point/마케팅 포인트로 분석한다."
OUTPUT_FORMAT = """# VOC 분석 결과

## 1. 전체 요약

## 2. 긍정 의견

## 3. 부정 의견

## 4. 반복 키워드

## 5. 고객 Pain Point

## 6. 개선 제안

## 7. 마케팅 활용 포인트

## 8. 주의사항"""
def build_user_instruction(input_data: dict) -> str:
    return f"VOC 분석 요청 입력:\n{input_data}"
