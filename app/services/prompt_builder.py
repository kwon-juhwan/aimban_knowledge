from app.prompts import get_prompt_module
from app.prompts.base import BASE_SYSTEM_PROMPT


def _section(title: str, mapping: dict) -> str:
    lines = [title]
    for key, value in mapping.items():
        lines.append(f"\n{key}:\n{value or '-'}")
    return "\n".join(lines)


def build_messages(tool_type: str, brand: dict | None, product: dict | None, examples: list[dict], input_data: dict) -> list[dict]:
    prompt = get_prompt_module(tool_type)
    parts = [prompt.SYSTEM_INSTRUCTION]
    if brand:
        parts.append(_section("다음 브랜드 정보를 반드시 반영하라.", {
            "브랜드명": brand.get("name"), "브랜드 설명": brand.get("description"), "타겟 고객": brand.get("target_customer"),
            "톤앤매너": brand.get("tone_keywords"), "작성 스타일": brand.get("writing_style"), "브랜드 핵심 가치": brand.get("brand_values"),
            "선호 표현": brand.get("preferred_words"), "금지 표현": brand.get("forbidden_words"),
        }))
    if product:
        parts.append(_section("다음 제품 정보를 반드시 반영하라.", {
            "제품명": product.get("name"), "카테고리": product.get("category"), "제품 설명": product.get("description"),
            "주요 특징": product.get("features"), "고객 혜택": product.get("benefits"), "타겟 고객": product.get("target_customer"),
            "가격대": product.get("price_range"), "경쟁 상품": product.get("competitors"), "핵심 키워드": product.get("keywords"), "주의사항": product.get("cautions"),
        }))
    if examples:
        ex_lines = ["아래는 이전에 사용자가 좋다고 평가한 좋은 결과 예시다. 형식과 톤을 참고하되 그대로 복사하지 마라."]
        for i, ex in enumerate(examples, 1):
            ex_lines.append(f"\n[좋은 예시 {i}]\n입력:\n{ex.get('input_snapshot') or '-'}\n\n출력:\n{ex.get('output_markdown')}")
        parts.append("\n".join(ex_lines))
    parts.append("출력 형식:\n" + prompt.OUTPUT_FORMAT)
    parts.append(prompt.build_user_instruction(input_data))
    return [{"role": "system", "content": BASE_SYSTEM_PROMPT}, {"role": "user", "content": "\n\n---\n\n".join(parts)}]
