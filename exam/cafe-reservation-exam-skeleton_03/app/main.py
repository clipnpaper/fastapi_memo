# =====================================================================
# app/main.py  —  앱 조립 (테이블 생성 · 라우터 · 정적 파일 · SPA 첫 화면)   (뼈대 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-3] K3-1 · K3-2
# 실행 : 프로젝트 폴더에서  uvicorn app.main:app --reload

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401  — (제공) 불러와야 Base 가 Reservation 테이블을 알게 됨
from .database import Base, engine
from .routers import reservations

# (제공) 이 파일 기준 경로
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

# ★ [K3-1]
# 1) models 에 정의한 테이블이 없으면 만들기 (engine 사용)
# 2) FastAPI 앱 생성 — title "코린이 카페 예약 API", version "1.0.0"  → 변수 이름은 반드시 app
# 3) reservations.router 를 앱에 연결
Base.metadata.create_all(bind=engine)
app = FastAPI(title="코린이 카페 예약 API", version="1.0.0")
app.include_router(reservations.router)

# ★ [K3-2]
# 4) /static 주소에 static 폴더 마운트 (name="static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ★ [K3-2] 데코레이터 : GET "/", API 문서(/docs)에서는 숨김
@app.get("/", include_in_schema=False)
def index():
    # STATIC_DIR 의 index.html 파일을 그대로 응답
    return FileResponse(STATIC_DIR / "index.html")
