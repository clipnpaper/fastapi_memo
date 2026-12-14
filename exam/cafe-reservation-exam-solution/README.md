# 코린이 카페 예약 API 실습평가 — 07. AI 서비스 백엔드 개발 (정답 버전 · 평가자용, 훈련생 배포 금지)

FastAPI · SQLAlchemy 2.0 · MySQL(또는 SQLite)로 카페 예약 REST API를 만들고, Pydantic v2로 서버 검사를 넣은 뒤
SPA 화면(index.html + app.js)과 pytest 자동 테스트로 검증합니다.

> 모든 문항이 구현된 **정답 버전**입니다. 코드 안 `①~⑥`, `[K1-1]` 같은 주석이 채점 항목 위치를 표시합니다.
> `pytest -v` → **16 passed**, 브라우저에서 등록 201 · 중복 409 · 수정 200 · 삭제 204 를 확인했습니다.

> 문제 안내는 `docs/문제안내.html` 을 브라우저로 열어 확인하세요.

## 프로젝트 구조

```
cafe_reservation/
├── requirements.txt · .env.example · schema.sql · pytest.ini   [제공]
├── app/
│   ├── database.py             [B-1] 엔진 · 세션 · Base · get_db
│   ├── models.py               [B-1] reservations 테이블
│   ├── schemas.py              [B-2] 요청 · 응답 검사 (Pydantic v2)
│   ├── crud.py                 [K-1] 목록 · 중복 · 등록 · 수정 (+ 제공: 하나 조회 · 삭제)
│   ├── routers/reservations.py [K-2] get_or_404 · POST · PUT · DELETE (+ 제공: GET 2개)
│   └── main.py                 [K-3] 테이블 생성 · 앱 · 라우터 · /static · 첫 화면
├── static/
│   ├── index.html · style.css  [제공]
│   └── app.js                  [K-3] 폼 submit 처리 (나머지 제공)
├── tests/test_reservations.py  [제공] 자동 테스트 16개
├── docs/문제안내.html
└── captures/                   캡처 제출 폴더
```

## 실행

```
pip install -r requirements.txt
copy .env.example .env          # (MySQL 이 없으면 DATABASE_URL 을 sqlite:///./cafe.db 로)
uvicorn app.main:app --reload   # 프로젝트 폴더에서 실행
pytest -v                       # 16 passed 가 목표
```

## 진행 순서와 배점

| 순서 | 파일 | 문항 | 배점 |
|---|---|---|---|
| 0 | schema.sql · .env | 준비 (제공) | – |
| 1 | database.py · models.py | 빈칸 B-1 | 12 |
| 2 | schemas.py | 빈칸 B-2 | 12 |
| 3 | crud.py | 코드블럭 K-1 | 12 |
| 4 | routers/reservations.py | 코드블럭 K-2 | 12 |
| 5 | main.py · static/app.js | 코드블럭 K-3 | 12 |
| 6 | 서버 · pytest | 시연 시나리오 S1~S5 | 10 |

과제 요구사항 충족 20점, 제출물 완성도 10점을 더해 총 100점입니다.

## 제출물

1. 프로젝트 폴더 압축 `07_AI서비스백엔드_카페예약_이름.zip` — `.env`, `*.db`, `__pycache__` 제외
2. `captures/` 에 pytest -v 결과 캡처, SPA 화면(등록 후 목록) + Network 탭 캡처
