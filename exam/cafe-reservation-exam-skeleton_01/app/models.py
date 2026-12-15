# =====================================================================
# app/models.py  —  reservations 테이블 ORM 모델                     (뼈대 버전)
# =====================================================================
# 관련 문항 : [빈칸 B-1] ⑤~⑥  — 문제지 [보기]에서 골라 작성
# 클래스 하나 = 테이블 하나 / 클래스 변수 하나 = 컬럼 하나 (SQLAlchemy 2.0 Mapped 문법)

from datetime import date, datetime, time
# TODO ⑤: NULL 허용 타입 힌트를 typing 에서 import
from typing import Optional

from sqlalchemy import Date, DateTime, Integer, String, Time, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Reservation(Base):
    # ⑥ TODO: DB 안의 테이블 이름을 "reservations" 로 지정하는 클래스 변수
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)   # (제공) 자동 증가 기본 키
    name: Mapped[str] = mapped_column(String(50))                     # (제공)
    phone: Mapped[str] = mapped_column(String(13))                    # (제공)
    # ⑤ TODO: email — 최대 100자, NULL 허용
    email: Mapped[Optional[str]] = mapped_column(String(100))
    visit_date: Mapped[date] = mapped_column(Date)                    # (제공)
    visit_time: Mapped[time] = mapped_column(Time)                    # (제공)
    people: Mapped[int] = mapped_column(Integer)                      # (제공)
    seat: Mapped[str] = mapped_column(String(10))                     # (제공)
    # ⑤ TODO: menu — 최대 20자, NULL 허용
    menu: Mapped[Optional[str]] = mapped_column(String(20))
    # ⑤ TODO: memo — 최대 100자, NULL 허용
    memo: Mapped[Optional[str]] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())   # (제공)
