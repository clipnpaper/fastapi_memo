# =====================================================================
# app/database.py  —  DB 연결 (엔진 · 세션 · Base · get_db)          ★ 정답 버전
# =====================================================================
# 관련 문항 : [빈칸 B-1] ①~④
# 흐름 : .env 의 DATABASE_URL → engine(연결) → SessionLocal(세션 공장) → get_db(요청마다 세션 빌려주기)

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()                                   # 프로젝트 폴더의 .env 읽기 (없으면 무시)

# mysql+pymysql://아이디:비밀번호@서버:포트/DB이름?charset=utf8mb4  (없으면 기본 MySQL 주소)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://cafe_user:cafe_pass@localhost:3306/corin_cafe?charset=utf8mb4",
)

# SQLite 를 쓸 때만 필요한 옵션 (여러 요청이 같은 연결을 쓰도록 허용)
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# ① create_engine : 실제 DB 연결 엔진
#    pool_pre_ping=True : 오래 쉬어 끊긴 연결을 쓰기 전에 확인 (MySQL wait_timeout 대비)
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)

# ② sessionmaker : SessionLocal() 을 호출할 때마다 새 세션을 찍어 내는 '공장'
#    autoflush=False / autocommit=False → 저장 확정은 반드시 db.commit()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# ③ DeclarativeBase : SQLAlchemy 2.0 방식의 부모 클래스 (declarative_base() 는 옛 방식)
class Base(DeclarativeBase):
    pass


# 요청 하나마다 세션을 빌려주고, 끝나면 (에러가 나도) 반드시 닫기
#   라우터에서 db: Session = Depends(get_db) 로 사용
def get_db():
    db = SessionLocal()       # 창구 열기
    try:
        yield db              # ④ yield : 라우터 함수에 빌려주고, 응답이 끝나면 아래 finally 실행
    finally:
        db.close()            # 닫기 (return 을 쓰면 빌려주기도 전에 닫힘)
