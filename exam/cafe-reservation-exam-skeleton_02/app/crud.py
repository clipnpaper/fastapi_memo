# =====================================================================
# app/crud.py  —  DB 등록 · 조회 · 수정 · 삭제 함수                   (뼈대 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-1]  (K1-1 ~ K1-4, 각 3점)
# ★ 표시 함수의 pass 를 지우고 주석 단계대로 작성하세요. (제공) 함수는 수정하지 않습니다.

from datetime import date, time
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


# ★ [K1-1] R : 목록 조회
def list_reservations(db: Session, visit_date: Optional[date] = None) -> list[models.Reservation]:
    # 1) select 로 Reservation 전체 조회문 만들기
    # 2) visit_date 가 None 이 아니면 그 날짜 조건(where) 추가
    # 3) visit_date, visit_time 순으로 정렬(order_by)
    # 4) db.scalars(...).all() 결과를 list 로 반환
    stmt = select(models.Reservation)
    if visit_date is not None:
        stmt = stmt.where(models.Reservation.visit_date==visit_date)
    stmt = stmt.order_by(models.Reservation.visit_date, models.Reservation.visit_time)
    return list(db.scalars(statement=stmt).all())


# (제공) R : 하나 조회 — 기본 키로 찾기, 없으면 None
def get_reservation(db: Session, reservation_id: int) -> Optional[models.Reservation]:
    return db.get(models.Reservation, reservation_id)


# ★ [K1-2] 중복 예약 찾기
def find_duplicate(
    db: Session,
    phone: str,
    visit_date: date,
    visit_time: time,
    exclude_id: Optional[int] = None,
) -> Optional[models.Reservation]:
    # 1) 전화번호 · 날짜 · 시간이 모두 같은 예약을 찾는 조회문
    # 2) exclude_id 가 있으면 그 id 는 제외 (수정할 때 자기 자신을 중복으로 세지 않기)
    # 3) 첫 번째 결과 반환 (없으면 None)
    stmt = select(models.Reservation).where(
        models.Reservation.phone == phone,
        models.Reservation.visit_date == visit_date,
        models.Reservation.visit_time == visit_time,
    )
    if exclude_id is not None:
        stmt = stmt.where(
            models.Reservation.id != exclude_id
        )
    return db.scalars(statement=stmt).first()


# ★ [K1-3] C : 등록
def create_reservation(db: Session, data: schemas.ReservationCreate) -> models.Reservation:
    # 1) data 를 딕셔너리로 바꾸되 agree 는 제외 → Reservation(**딕셔너리) 객체 생성
    # 2) 세션에 추가 → 저장 확정 → DB 가 만든 id · created_at 다시 읽기
    # 3) 객체 반환
    reservation = models.Reservation(**data.model_dump(exclude={"agree"}))
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation
            


# ★ [K1-4] U : 수정
def update_reservation(
    db: Session, reservation: models.Reservation, data: schemas.ReservationUpdate
) -> models.Reservation:
    # 1) data 딕셔너리의 (칸 이름, 새 값) 을 하나씩 객체에 대입 (setattr)
    # 2) 저장 확정 → 다시 읽기
    # 3) 객체 반환
    for name, value in data.model_dump().items():
        setattr(reservation, name, value)
    db.commit()
    db.refresh(reservation)
    return reservation


# (제공) D : 삭제
def delete_reservation(db: Session, reservation: models.Reservation) -> None:
    db.delete(reservation)
    db.commit()
