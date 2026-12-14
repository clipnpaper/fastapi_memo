# =====================================================================
# app/crud.py  —  DB 등록 · 조회 · 수정 · 삭제 함수                   ★ 정답 버전
# =====================================================================
# 관련 문항 : [코드블럭 K-1] list_reservations, find_duplicate, create_reservation, update_reservation
# 라우터에서 DB 코드를 분리 → '주소 · 상태 코드' 와 'DB 작업' 을 각각 테스트 · 수정하기 쉬움

from datetime import date, time
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


# [K1-1] R : 목록 조회 — visit_date 가 있으면 그 날짜만, 날짜 · 시간 순 정렬
def list_reservations(db: Session, visit_date: Optional[date] = None) -> list[models.Reservation]:
    stmt = select(models.Reservation)                                    # SELECT * FROM reservations
    if visit_date is not None:
        stmt = stmt.where(models.Reservation.visit_date == visit_date)    # WHERE visit_date = ...
    stmt = stmt.order_by(models.Reservation.visit_date, models.Reservation.visit_time)
    return list(db.scalars(stmt).all())                                  # Reservation 객체 리스트


# (제공) R : 하나 조회 — 기본 키로 찾기, 없으면 None
def get_reservation(db: Session, reservation_id: int) -> Optional[models.Reservation]:
    return db.get(models.Reservation, reservation_id)


# [K1-2] 중복 예약 찾기 : 같은 전화번호 + 같은 날짜 + 같은 시간
#        exclude_id : 수정할 때 '자기 자신' 은 중복으로 세지 않음
def find_duplicate(
    db: Session,
    phone: str,
    visit_date: date,
    visit_time: time,
    exclude_id: Optional[int] = None,
) -> Optional[models.Reservation]:
    stmt = select(models.Reservation).where(
        models.Reservation.phone == phone,
        models.Reservation.visit_date == visit_date,
        models.Reservation.visit_time == visit_time,
    )
    if exclude_id is not None:
        stmt = stmt.where(models.Reservation.id != exclude_id)
    return db.scalars(stmt).first()                                      # 없으면 None


# [K1-3] C : 등록 — agree 는 저장하지 않음, add → commit → refresh
def create_reservation(db: Session, data: schemas.ReservationCreate) -> models.Reservation:
    reservation = models.Reservation(**data.model_dump(exclude={"agree"}))
    db.add(reservation)            # 저장할 객체 올려놓기
    db.commit()                    # INSERT 확정 (빠뜨리면 응답은 성공인데 DB 에는 없음)
    db.refresh(reservation)        # DB 가 만든 id · created_at 다시 읽기
    return reservation


# [K1-4] U : 수정 — 받은 값으로 모든 칸 덮어쓰기
def update_reservation(
    db: Session, reservation: models.Reservation, data: schemas.ReservationUpdate
) -> models.Reservation:
    for field, value in data.model_dump().items():
        setattr(reservation, field, value)      # reservation.name = "새 이름" 과 같은 뜻
    db.commit()
    db.refresh(reservation)
    return reservation


# (제공) D : 삭제
def delete_reservation(db: Session, reservation: models.Reservation) -> None:
    db.delete(reservation)
    db.commit()
