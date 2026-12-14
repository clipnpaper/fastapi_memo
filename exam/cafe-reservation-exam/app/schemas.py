# =====================================================================
# app/schemas.py  —  요청 · 응답 데이터 검사 (Pydantic v2)            (주석 버전)
# =====================================================================
# 관련 문항 : [빈칸 B-2] ①~⑥     배점 : 12점 (빈칸당 2점)
#
# 핵심 개념
#   · 브라우저 검사(required · pattern · min · max)는 '친절', 서버 검사는 '보안'
#     → 개발자 도구로 HTML 검사를 꺼도 서버가 422 로 막아야 한다.
#   · 검사 실패 시 FastAPI 가 자동으로 422 + detail 목록(loc, msg)을 응답
#
# 클래스 상속 구조
#   ReservationFields (칸 + 기본 검사)
#     ├─ ReservationIn (날짜 · 시간 규칙 추가)
#     │    ├─ ReservationCreate (+ agree 동의)     ← POST 요청 본문
#     │    └─ ReservationUpdate (그대로)           ← PUT 요청 본문
#     └─ ReservationOut (+ id, created_at)          ← 응답
#   Out 이 In 을 물려받지 않는 이유 : 지난 날짜 예약도 목록에 보여야 하므로 '지난 날짜 금지' 검사를 빼야 함
#
# ---------------------------------------------------------------------
# [필요한 import]
#   · datetime 의 date, datetime, time / typing 의 ① 값 제한 타입, Optional
#   · pydantic 의 BaseModel, ConfigDict, Field, ④ 필드 검사 데코레이터
#
# ---------------------------------------------------------------------
# [STEP 1] 값 제한 타입과 영업시간 상수                      ★ B-2 ①
#   · SeatType : "window", "table", "terrace" 만 허용 (HTML radio 의 value 와 같게)
#   · MenuType : "americano", "latte", "cake" 만 허용 (HTML select 의 value 와 같게)
#   · OPEN_TIME = 09:00, CLOSE_TIME = 21:00
#
# [STEP 2] ReservationFields(BaseModel)                      ★ B-2 ② ③
#   · name   : 문자열, 최소 1자 · 최대 50자 (빈 문자열 금지)
#   · phone  : 문자열, ② 정규식 ^[0-9]{3}-[0-9]{4}-[0-9]{4}$ 검사 (v2 의 인자 이름, v1 의 regex 아님)
#   · email  : 선택(None), 최대 100자, 정규식 ^[^@\s]+@[^@\s]+\.[^@\s]+$
#   · visit_date : date / visit_time : time  ("2026-12-24", "14:30" 문자열을 자동 변환)
#   · people : 기본값 2, ③ 1 '이상'(1명도 허용) · 8 이하
#   · seat   : SeatType, 기본 "window" / menu : 선택 MenuType / memo : 선택, 최대 100자
#
# [STEP 3] ReservationIn(ReservationFields)                  ★ B-2 ④ ⑤
#   검사 함수는 ④ 데코레이터("칸 이름") + @classmethod 를 붙이고 (cls, value) 를 받아 value 를 반환
#   · check_date : 오늘보다 이전이면 ⑤ 예외 — "지난 날짜는 예약할 수 없습니다."
#   · check_time : 09:00 ~ 21:00 밖이면 ⑤ "예약 시간은 09:00 ~ 21:00 사이여야 합니다."
#                  분이 0 · 30 이 아니거나 초가 0 이 아니면 ⑤ "예약 시간은 30분 단위(정각 또는 30분)로 선택해 주세요."
#   ⑤ 는 검사 함수 안에서 쓰는 '일반 파이썬 예외' 입니다. (상태 코드를 직접 정하는 FastAPI 예외 아님)
#
# [STEP 4] ReservationCreate(ReservationIn)
#   · agree: bool 추가, False 면 ⑤ "개인정보 수집에 동의해야 예약할 수 있습니다."
#
# [STEP 5] ReservationUpdate(ReservationIn) : 추가 없음 (pass)
#
# [STEP 6] ReservationOut(ReservationFields)                 ★ B-2 ⑥
#   · model_config 에 ⑥ 옵션을 True 로 → SQLAlchemy 객체를 그대로 응답 모델로 변환 (v1 의 orm_mode)
#   · id: int, created_at: 선택 datetime
#
# ---------------------------------------------------------------------
# [확인 포인트]
#   · /docs 에서 people=9 → 422, detail 의 loc 가 ["body","people"]
#   · 개발자 도구로 HTML pattern 을 지우고 01012345678 로 예약해도 422
# =====================================================================
