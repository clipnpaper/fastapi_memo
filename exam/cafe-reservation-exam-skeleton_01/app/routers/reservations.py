# =====================================================================
# app/routers/reservations.py  —  /api/reservations REST API          (뼈대 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-2]  (K2-1 ~ K2-4, 각 3점)
# ★ 표시 함수의 pass 를 지우고 작성하세요. 데코레이터(주소 · 상태 코드)도 직접 붙여야 합니다.
#
#   메서드 | 주소                           | 성공 | 실패
#   GET    | /api/reservations[?visit_date] | 200  | –              (제공)
#   GET    | /api/reservations/{id}         | 200  | 404            (제공)
#   POST   | /api/reservations              | 201  | 409 · 422      ★
#   PUT    | /api/reservations/{id}         | 200  | 404 · 409 · 422 ★
#   DELETE | /api/reservations/{id}         | 204  | 404            ★

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

# (제공)
router = APIRouter(prefix="/api/reservations", tags=["reservations"])


# ★ [K2-1] 찾기 + 없으면 404
def get_or_404(db: Session, reservation_id: int):
    # 1) crud.get_reservation 으로 찾기
    # 2) None 이면 404 예외 — detail "예약을 찾을 수 없습니다."
    # 3) 찾은 예약 반환
    reservation = crud.get_reservation(db, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="예약을 찾을 수 없습니다.")
    return reservation


# (제공) 목록 조회
@router.get("", response_model=list[schemas.ReservationOut])
def read_reservations(visit_date: Optional[date] = None, db: Session = Depends(get_db)):
    return crud.list_reservations(db, visit_date)


# (제공) 하나 조회
@router.get("/{reservation_id}", response_model=schemas.ReservationOut)
def read_reservation(reservation_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, reservation_id)


# ★ [K2-2] 등록 — 데코레이터 : POST "", 응답 모델 ReservationOut, 성공 201
@router.post("", response_model=schemas.ReservationOut, status_code=201)
def create_reservation(data: schemas.ReservationCreate, db: Session = Depends(get_db)):
    # 1) crud.find_duplicate 로 같은 전화번호 · 날짜 · 시간 예약 확인
    # 2) 있으면 409 예외 — detail "같은 시간에 이미 예약이 있습니다."
    # 3) 없으면 crud.create_reservation 결과 반환
    exist = crud.find_duplicate(db, data.phone, data.visit_date,  data.visit_time)
    if exist:
        raise HTTPException(status_code=409, detail="같은 시간에 이미 예약이 있습니다.")
    return crud.create_reservation(db, data)



# ★ [K2-3] 수정 — 데코레이터 : PUT "/{reservation_id}", 응답 모델 ReservationOut
@router.put("/{reservation_id}", response_model=schemas.ReservationOut)
def update_reservation(reservation_id: int, data: schemas.ReservationUpdate, db: Session = Depends(get_db)):
    # 1) get_or_404 로 예약 찾기
    # 2) 자기 자신(exclude_id)을 뺀 중복이 있으면 409
    # 3) crud.update_reservation 결과 반환
    reservation = get_or_404(db, reservation_id)
    if crud.find_duplicate(
        db, 
        phone=data.phone, 
        visit_date=data.visit_date, 
        visit_time=data.visit_time,
        exclude_id=reservation_id):
        raise HTTPException(status_code=409, detail="같은 시간에 이미 예약이 있습니다.")
    return crud.update_reservation(db, reservation=reservation, data=data)
    


# ★ [K2-4] 삭제 — 데코레이터 : DELETE "/{reservation_id}", 성공 204
@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reservation(reservation_id: int, db: Session = Depends(get_db)):
    # 1) get_or_404 로 예약 찾기
    # 2) crud.delete_reservation 으로 삭제
    # 3) 본문 없는 204 응답 반환 (JSON 을 돌려주지 않음)
    reservation = get_or_404(db, reservation_id)
    crud.delete_reservation(db, reservation)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
