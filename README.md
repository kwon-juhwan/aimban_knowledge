# aimban-ai-marketing

브랜드 정보, 제품 정보, 좋은 결과 예시, 생성 평가를 SQLite에 축적하고 다음 생성 요청의 프롬프트에 few-shot 예시로 재활용하는 로컬 AI 마케팅 작업 시스템입니다.

## 주요 기능

- 브랜드 톤앤매너 저장
- 제품 정보 저장
- 좋은 결과 예시 직접 등록
- 5개 AI 생성 도구
  - 상세페이지 기획
  - 상품명 생성
  - 광고문구 생성
  - SNS 콘텐츠 생성
  - VOC 분석
- 도구별 프롬프트 템플릿 분리
- OpenAI API 연동
- Markdown 결과 표시
- 👍/👎 평가 저장
- 👍 결과를 좋은 예시로 자동 저장하여 다음 생성에 활용
- 로컬 SQLite 저장 (`data/aimban_marketing.sqlite3`)

## 실행 방법

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env에 OPENAI_API_KEY 입력
python -m app.main
```

## 설계 흐름

```text
브랜드 톤앤매너 저장
  ↓
제품 정보 저장
  ↓
도구별 입력폼 작성
  ↓
도구별 프롬프트 템플릿 적용
  ↓
좋은 결과 예시 few-shot 삽입
  ↓
정해진 섹션 구조로 결과 생성
  ↓
사용자 평가
  ↓
좋음 평가 결과를 예시 데이터로 축적
  ↓
다음 생성 품질 개선
```

## 계층 구조

- `app/ui`: NiceGUI 화면, 입력폼, 결과 표시, 평가 버튼
- `app/services`: 생성 흐름, 프롬프트 조립, 예시 선택, 평가 저장
- `app/prompts`: 도구별 프롬프트 템플릿과 고정 출력 구조
- `app/storage`: SQLite 연결, 스키마, 저장소 유틸
- `app/models`: 데이터 모델 dataclass
