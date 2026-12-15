# =====================================================================
# app/database.py  —  DB 연결 (엔진 · 세션 · Base · get_db)          (뼈대 버전)
# =====================================================================
# 관련 문항 : [빈칸 B-1] ①~④  — 문제지 [보기]에서 골라 작성
# 흐름 : .env 의 DATABASE_URL → engine(연결) → SessionLocal(세션 공장) → get_db(요청마다 세션 빌려주기)
# ★ TODO 자리를 채우고, get_db 의 pass 를 지워 작성하세요.

import os

from dotenv import load_dotenv
# TODO: sqlalchemy 에서 엔진 생성 함수, sqlalchemy.orm 에서 2.0 방식 부모 클래스와 세션 공장을 import
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


load_dotenv()                                   # (제공) 프로젝트 폴더의 .env 읽기

# (제공) DB 주소 — .env 에 없으면 기본 MySQL 주소
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://cafe_user:cafe_pass@localhost:3306/corin_cafe?charset=utf8mb4",
)

# (제공) SQLite 를 쓸 때만 필요한 옵션
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# ① TODO: DATABASE_URL 로 연결 엔진 만들기 (pool_pre_ping=True, connect_args=connect_args)
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)

# ② TODO: engine 에 묶인 세션 공장 만들기 (autoflush=False, autocommit=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# ③ TODO: SQLAlchemy 2.0 방식 부모 클래스를 상속하도록 괄호 안을 채우기
class Base(DeclarativeBase):
    pass


def get_db():
    """요청 하나마다 세션을 빌려주고, 끝나면 (에러가 나도) 반드시 닫습니다."""
    # 1) SessionLocal() 로 세션 열기
    # 2) try 블록에서 ④ 세션을 라우터 함수에 '빌려주기' (return 이 아님 — 응답 후 다시 돌아와야 함)
    # 3) finally 블록에서 세션 닫기
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
