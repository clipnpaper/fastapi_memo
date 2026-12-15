# FashionRAG 실습평가 — 06. 멀티모달 AI 활용 (뼈대 버전 · 훈련생 배포용)

Fashionpedia 패션 이미지를 CLIP으로 임베딩해 Chroma에 저장하고, 한국어 질문을 받아
**번역 → 이미지 검색 → GPT 비전 생성 → 번역** 순서로 스타일링 조언을 주는 멀티모달 RAG 챗봇을 만들고 Gradio로 서비스합니다.

> 각 `.py` 파일에는 import · 제공 코드 · **함수 정의 줄과 `pass`** 만 들어 있습니다.
> `★` 표시 함수의 `pass` 를 지우고 함수 안 주석 단계대로 코드를 작성하세요. `(제공)` 표시 코드는 수정하지 않습니다.
> 자세한 설명은 `docs/실습가이드.html` 을 브라우저로 열어 확인하세요.

## 프로젝트 구조

```
fashionrag-exam/
├── README.md              프로젝트 안내 (이 파일)
├── requirements.txt       필요 패키지 목록
├── .env.example           API 키 예시 → .env 로 복사해 사용
├── config.py              [준비] 설정값 · API 키 로드          (제공)
├── utils.py               [준비] 보조 함수 3개                 (제공)
├── data_loader.py         [K-1] 스트리밍 데이터셋 → JPEG 저장
├── vector_db.py           [B-1][K-1] Chroma 컬렉션 · 증분 등록 · 검색
├── chains.py              [B-2][K-2] 번역 체인 · 비전 체인 · base64 인코딩
├── pipeline.py            [K-3] 번역→검색→생성→번역 전체 파이프라인
├── app.py                 [K-3] Gradio 웹 UI
├── scenarios.py           시연 시나리오 S1~S5 검증
├── docs/
│   └── 실습가이드.html     단계별 실습 가이드
├── fashion_dataset/       이미지 저장 폴더 (실행 시 500장 생성)
├── img_vdb/               Chroma 벡터 DB 폴더 (실행 시 생성)
└── captures/              Gradio 화면 캡처 제출 폴더
```

## 진행 순서

| 순서 | 파일 | 문항 | 배점 |
|---|---|---|---|
| 0 | config.py · utils.py | 준비 (제공) | – |
| 1 | vector_db.py | 빈칸 B-1 | 12 |
| 2 | chains.py | 빈칸 B-2 | 12 |
| 3 | data_loader.py · vector_db.py | 코드블럭 K-1 | 12 |
| 4 | chains.py | 코드블럭 K-2 | 12 |
| 5 | pipeline.py · app.py | 코드블럭 K-3 | 12 |
| 6 | scenarios.py · app.py | 시연 시나리오 S1~S5 | 10 |

과제 요구사항 충족(20점)과 제출물 완성도(10점)를 더하면 총 100점입니다.

## 제출물

1. 완성한 프로젝트 폴더 (압축 파일명: `06_멀티모달AI_FashionRAG_이름.zip`) — `.env` · `img_vdb/` · `fashion_dataset/` 는 제외
2. `captures/` 에 Gradio 실행 화면 캡처 1장 (질문 · 이미지 2장 · 한국어 답변이 함께 보이도록)
