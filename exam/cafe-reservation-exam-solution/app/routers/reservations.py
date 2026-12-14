# =====================================================================
# app/routers/reservations.py  —  /api/reservations REST API          ★ 정답 버전
# =====================================================================
# 관련 문항 : [코드블럭 K-2] get_or_404, 등록(POST), 수정(PUT), 삭제(DELETE)
# 원칙 : 주소는 명사(예약), 동작은 메서드 / 결과는 상태 코드로 알려 준다
#
#   메서드 | 주소                         | 성공 | 실패
#   GET    | /api/reservations[?visit_date] | 200 | –
#   GET    | /api/reservations/{id}        | 200 | 404
#   POST   | /api/reservations             | 201 | 409(중복) · 422(검사)
#   PUT    | /api/reservations/{id}        | 200 | 404 · 409 · 422
#   DELETE | /api/reservations/{id}        | 204 | 404

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

# (제공) 모든 주소 앞에 /api/reservations, /docs 에서 reservations 로 묶음
router = APIRouter(prefix="/api/reservations", tags=["reservations"])


# [K2-1] 찾기 + 없으면 404 를 함수로 묶기
def get_or_404(db: Session, reservation_id: int):
    reservation = crud.get_reservation(db, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="예약을 찾을 수 없습니다.")
    return reservation


# (제공) 목록 조회 — 쿼리 매개변수 visit_date
@router.get("", response_model=list[schemas.ReservationOut])
def read_reservations(visit_date: Optional[date] = None, db: Session = Depends(get_db)):
    return crud.list_reservations(db, visit_date)


# (제공) 하나 조회 — 경로 매개변수 reservation_id
@router.get("/{reservation_id}", response_model=schemas.ReservationOut)
def read_reservation(reservation_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, reservation_id)


# [K2-2] 등록 — 201 Created, 중복이면 409 Conflict
@router.post("", response_model=schemas.ReservationOut, status_code=status.HTTP_201_CREATED)
def create_reservation(data: schemas.ReservationCreate, db: Session = Depends(get_db)):
    if crud.find_duplicate(db, data.phone, data.visit_date, data.visit_time):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="같은 시간에 이미 예약이 있습니다.")
    return crud.create_reservation(db, data)


# [K2-3] 수정 — 없으면 404, 자기 자신을 뺀 중복이면 409
@router.put("/{reservation_id}", response_model=schemas.ReservationOut)
def update_reservation(reservation_id: int, data: schemas.ReservationUpdate, db: Session = Depends(get_db)):
    reservation = get_or_404(db, reservation_id)
    if crud.find_duplicate(db, data.phone, data.visit_date, data.visit_time, exclude_id=reservation_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="같은 시간에 이미 예약이 있습니다.")
    return crud.update_reservation(db, reservation, data)


# [K2-4] 삭제 — 204 No Content (본문 없음)
@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reservation(reservation_id: int, db: Session = Depends(get_db)):
    reservation = get_or_404(db, reservation_id)
    crud.delete_reservation(db, reservation)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
