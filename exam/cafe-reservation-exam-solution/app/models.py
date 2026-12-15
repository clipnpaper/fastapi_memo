# =====================================================================
# app/models.py  —  reservations 테이블 ORM 모델                     ★ 정답 버전
# =====================================================================
# 관련 문항 : [빈칸 B-1] ⑤~⑥
# 클래스 하나 = 테이블 하나 / 클래스 변수 하나 = 컬럼 하나 (SQLAlchemy 2.0 Mapped 문법)

from datetime import date, datetime, time
from typing import Optional

from sqlalchemy import Date, DateTime, Integer, String, Time, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Reservation(Base):
    # ⑥ __tablename__ : DB 안의 테이블 이름
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)   # 자동 증가 기본 키
    name: Mapped[str] = mapped_column(String(50))                     # MySQL 은 VARCHAR 길이 필수
    phone: Mapped[str] = mapped_column(String(13))                    # 010-1234-5678
    # ⑤ Optional : NULL 허용 (기본은 NOT NULL)
    email: Mapped[Optional[str]] = mapped_column(String(100))
    visit_date: Mapped[date] = mapped_column(Date)
    visit_time: Mapped[time] = mapped_column(Time)
    people: Mapped[int] = mapped_column(Integer)
    seat: Mapped[str] = mapped_column(String(10))                     # window / table / terrace
    menu: Mapped[Optional[str]] = mapped_column(String(20))           # ⑤ 선택
    memo: Mapped[Optional[str]] = mapped_column(String(100))          # ⑤ 선택 Column(String(100))
    # DB 가 저장 순간의 시각을 자동으로 기록
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
