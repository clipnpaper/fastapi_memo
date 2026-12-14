# =====================================================================
# app/routers/reservations.py  —  /api/reservations REST API          (주석 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-2]     배점 : 12점 (K2-1 ~ K2-4 각 3점)
#
# REST 원칙 : 주소는 명사(예약), 동작은 메서드, 결과는 상태 코드
#
#   메서드 | 주소                           | 성공 | 실패               | 구분
#   GET    | /api/reservations[?visit_date] | 200  | –                  | 제공
#   GET    | /api/reservations/{id}         | 200  | 404                | 제공
#   POST   | /api/reservations              | 201  | 409(중복) · 422    | ★ K2-2
#   PUT    | /api/reservations/{id}         | 200  | 404 · 409 · 422    | ★ K2-3
#   DELETE | /api/reservations/{id}         | 204  | 404                | ★ K2-4
#
# ---------------------------------------------------------------------
# [필요한 import]
#   · datetime 의 date / typing 의 Optional
#   · fastapi 의 APIRouter, Depends, HTTPException, Response, status
#   · sqlalchemy.orm 의 Session / 상위 패키지의 crud, schemas, database.get_db
#
# [라우터 만들기]                                          (제공 영역)
#   · prefix="/api/reservations" → 이 파일의 모든 주소 앞에 붙음 (경로에 / 를 중복하지 않기)
#   · tags=["reservations"] → /docs 에서 묶어 보여 줄 이름
#
# =====================================================================
# 함수 1. get_or_404(db, reservation_id)                  ★ [K2-1]
# =====================================================================
#   1) crud.get_reservation 으로 찾습니다.
#   2) None 이면 404 HTTPException — detail "예약을 찾을 수 없습니다."
#   3) 찾은 예약을 반환합니다.
#   · 찾기 + 404 를 함수로 묶어 하나 조회 · 수정 · 삭제에서 재사용
#
# =====================================================================
# 목록 조회 / 하나 조회                                     (제공 영역)
# =====================================================================
#   · 목록 : GET "", 응답 모델 = ReservationOut 리스트, 쿼리 매개변수 visit_date(선택)
#   · 하나 : GET "/{reservation_id}", 응답 모델 = ReservationOut, get_or_404 사용
#   · 두 함수 모두 db 는 get_db 의존성으로 받습니다.
#
# =====================================================================
# 함수 2. create_reservation(data, db)                     ★ [K2-2]
# =====================================================================
#   데코레이터 : POST "", 응답 모델 ReservationOut, 성공 상태 코드 201 Created
#   1) crud.find_duplicate 로 같은 전화번호 · 날짜 · 시간 예약이 있는지 확인
#   2) 있으면 409 Conflict — detail "같은 시간에 이미 예약이 있습니다."
#   3) 없으면 crud.create_reservation 결과를 반환
#   · 요청 본문 타입은 ReservationCreate (검사 실패 시 FastAPI 가 자동 422)
#
# =====================================================================
# 함수 3. update_reservation(reservation_id, data, db)     ★ [K2-3]
# =====================================================================
#   데코레이터 : PUT "/{reservation_id}", 응답 모델 ReservationOut
#   1) get_or_404 로 예약을 찾습니다. (없으면 404)
#   2) 자기 자신(exclude_id=reservation_id)을 뺀 중복이 있으면 409
#   3) crud.update_reservation 결과를 반환
#
# =====================================================================
# 함수 4. delete_reservation(reservation_id, db)           ★ [K2-4]
# =====================================================================
#   데코레이터 : DELETE "/{reservation_id}", 성공 상태 코드 204 No Content
#   1) get_or_404 로 예약을 찾습니다.
#   2) crud.delete_reservation 으로 삭제
#   3) 본문 없는 204 Response 를 반환 (204 는 JSON 을 돌려주지 않음)
#
# ---------------------------------------------------------------------
# 자주 하는 실수
#   · /count 같은 고정 주소를 /{reservation_id} 보다 아래에 두면 'count' 를 숫자로 바꾸려다 422
#     (라우트는 위에서부터 매칭 → 재평가 과제 ①)
# =====================================================================
