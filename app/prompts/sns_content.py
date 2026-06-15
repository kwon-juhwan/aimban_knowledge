TOOL_TYPE = "sns_content"
SYSTEM_INSTRUCTION = "SNS 게시글, 카드뉴스, 숏폼 아이디어를 브랜드 톤에 맞게 제안한다."
OUTPUT_FORMAT = """# SNS 콘텐츠 제안

## 1. 콘텐츠 방향

## 2. 게시글 본문

## 3. 짧은 버전

## 4. 카드뉴스 구성

## 5. 릴스/숏폼 아이디어

## 6. 해시태그

## 7. 업로드 시 주의사항"""
def build_user_instruction(input_data: dict) -> str:
    return f"SNS 콘텐츠 생성 요청 입력:\n{input_data}"
