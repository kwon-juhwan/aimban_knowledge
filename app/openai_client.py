from openai import OpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL


def generate_markdown(messages: list[dict], model: str = OPENAI_MODEL) -> str:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY가 설정되어 있지 않습니다. .env 또는 환경변수에 API 키를 설정하세요.")
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(model=model, messages=messages, temperature=0.7)
    return response.choices[0].message.content or ""
