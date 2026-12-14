# ==============================================================
#  STEP 9. 실행 · 테스트 (pytest)  ·  tests/test_reservations.py
# ==============================================================
#  📍 학습 순서 : STEP 1 준비 → 2 DB 연결 → 3 모델 → 4 스키마 → 5 CRUD → 6 API 라우터 → 7 앱 조립 → 8 SPA 화면 → 9 실행·테스트
#  🎯 이 파일의 역할 : API 가 제대로 동작하는지 자동으로 확인하는 테스트
#  🔗 함께 보는 파일 : app/main.py, pytest.ini
#  📖 교안 : 교안.html 의 'STEP 9' 탭
# ==============================================================
import os
from datetime import date, timedelta

# ★ app 을 불러오기 '전에' DB 주소를 테스트용 SQLite 파일로 바꿉니다
#   → MySQL 이 없어도 테스트할 수 있고, 실제 예약 데이터도 건드리지 않습니다
os.environ["DATABASE_URL"] = "sqlite:///./test_cafe.db"

import pytest  # noqa: E402
# TestClient : 서버를 띄우지 않고 API 를 호출해 보는 도구
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)

# 항상 '미래' 날짜로 테스트 (지난 날짜 검사에 걸리지 않도록)
TOMORROW = (date.today() + timedelta(days=1)).isoformat()


# 테스트 하나가 끝날 때마다 테이블을 비우고 다시 만들어, 서로 영향을 주지 않게 함
@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


# 올바른 예약 데이터 (필요한 칸만 바꿔 가며 재사용)
def sample(**changes):
    data = {
        "name": "홍길동",
        "phone": "010-1234-5678",
        "email": "corin@example.com",
        "visit_date": TOMORROW,
        "visit_time": "14:30",
        "people": 2,
        "seat": "window",
        "menu": "latte",
        "memo": "창가 자리 부탁드려요",
        "agree": True,
    }
    data.update(changes)
    return data


def test_index_page():
    # SPA 첫 화면(/)이 index.html 을 돌려주는지
    res = client.get("/")
    assert res.status_code == 200
    assert "코린이 카페 자리 예약" in res.text


def test_static_files():
    # CSS · JS 파일이 /static 주소로 제공되는지
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200


def test_create_and_read():
    # C : 등록 → 201 Created
    res = client.post("/api/reservations", json=sample())
    assert res.status_code == 201
    created = res.json()
    assert created["id"] == 1
    assert created["visit_time"] == "14:30:00"
    assert "agree" not in created            # 동의 여부는 저장 · 응답하지 않음

    # R : 목록 · 하나 조회
    assert len(client.get("/api/reservations").json()) == 1
    assert client.get("/api/reservations/1").json()["name"] == "홍길동"


def test_filter_by_date():
    later = (date.today() + timedelta(days=2)).isoformat()
    client.post("/api/reservations", json=sample())
    client.post("/api/reservations", json=sample(visit_date=later, phone="010-0000-0000"))
    res = client.get("/api/reservations", params={"visit_date": later})
    assert [r["visit_date"] for r in res.json()] == [later]


def test_not_found():
    assert client.get("/api/reservations/999").status_code == 404
    assert client.delete("/api/reservations/999").status_code == 404


# 서버 검사 : HTML 의 required · pattern · min · max 를 꺼도 서버가 막아 주는지 (422)
@pytest.mark.parametrize(
    "changes",
    [
        {"phone": "01012345678"},             # 형식 틀림
        {"people": 9},                        # 8명 초과
        {"visit_time": "08:30"},              # 영업시간 전
        {"visit_time": "14:15"},              # 30분 단위 아님
        {"visit_date": "2000-01-01"},         # 지난 날짜
        {"seat": "rooftop"},                  # 없는 좌석
        {"agree": False},                     # 동의 안 함
        {"name": ""},                         # 빈 이름
        {"email": "corin"},                   # 이메일 형식 틀림
    ],
)
def test_validation_errors(changes):
    res = client.post("/api/reservations", json=sample(**changes))
    assert res.status_code == 422


def test_duplicate_is_rejected():
    client.post("/api/reservations", json=sample())
    res = client.post("/api/reservations", json=sample())   # 같은 전화 · 날짜 · 시간
    assert res.status_code == 409


def test_update_and_delete():
    client.post("/api/reservations", json=sample())
    # U : 수정 (agree 없이 전체 값 보내기)
    changed = sample(people=4, seat="terrace", menu=None)
    del changed["agree"]
    res = client.put("/api/reservations/1", json=changed)
    assert res.status_code == 200
    assert res.json()["people"] == 4
    assert res.json()["menu"] is None

    # D : 삭제 → 204, 이후 조회하면 404
    assert client.delete("/api/reservations/1").status_code == 204
    assert client.get("/api/reservations/1").status_code == 404
# ==============================================================
#  ✏️ 스스로 해보기 (STEP 9)
#    [과제 1] pytest -v 를 실행해 16개 테스트가 모두 통과하는지 확인해 보세요.
#    [과제 2] schemas.py 의 people 최댓값을 10 으로 바꾸고 다시 테스트해 보세요. 어떤 테스트가 실패하나요?
#    [과제 3] '예약 시간 21:30 은 거절되어야 한다' 를 검사 목록(parametrize)에 추가해 보세요.
# ==============================================================
