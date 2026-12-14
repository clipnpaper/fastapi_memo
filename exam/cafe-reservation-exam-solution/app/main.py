# =====================================================================
# app/main.py  —  앱 조립 (테이블 생성 · 라우터 · 정적 파일 · SPA 첫 화면)   ★ 정답 버전
# =====================================================================
# 관련 문항 : [코드블럭 K-3] K3-1 · K3-2
# 실행 : 프로젝트 폴더(cafe_reservation)에서  uvicorn app.main:app --reload
#        (app 폴더 안에서 uvicorn main:app 으로 실행하면 상대 import 오류)

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401  — 불러와야 Base 가 Reservation 테이블을 알게 됨
from .database import Base, engine
from .routers import reservations

# (제공) 이 파일 기준 경로 → 어디서 실행해도 static 폴더를 정확히 찾음
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

# [K3-1] 테이블이 없으면 생성 (있으면 그대로, 컬럼 추가는 반영 안 됨)
Base.metadata.create_all(bind=engine)

# [K3-1] 앱 생성 (title 은 /docs 제목) + API 라우터 연결
app = FastAPI(title="코린이 카페 예약 API", version="1.0.0")
app.include_router(reservations.router)

# [K3-2] /static/... 주소로 static 폴더 제공 ( / 에 마운트하면 API 주소가 가려짐)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# [K3-2] SPA 의 단 하나의 페이지 : / 에 index.html, API 문서에서는 숨김
@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")
