# =====================================================================
# app/schemas.py  —  요청 · 응답 데이터 검사 (Pydantic v2)            ★ 정답 버전
# =====================================================================
# 관련 문항 : [빈칸 B-2] ①~⑥
# 핵심 : 브라우저 검사(required · pattern · min · max)는 '친절', 서버 검사는 '보안'
#        → 개발자 도구로 HTML 검사를 꺼도 서버가 422 로 막아야 한다.

from datetime import date, datetime, time
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

# ① Literal : 정해진 값만 허용 (HTML radio · select 의 value 목록과 같게)
SeatType = Literal["window", "table", "terrace"]
MenuType = Literal["americano", "latte", "cake"]

OPEN_TIME = time(9, 0)      # 영업 시작 (HTML min="09:00")
CLOSE_TIME = time(21, 0)    # 영업 종료 (HTML max="21:00")


# 예약 정보의 '칸' 과 기본 검사 조건 (등록 · 수정 · 응답 공통 부모)
class ReservationFields(BaseModel):
    name: str = Field(min_length=1, max_length=50)                       # 빈 문자열 금지
    # ② pattern : 010-1234-5678 형식 (Pydantic v2, v1 의 regex 는 사용 불가)
    phone: str = Field(pattern=r"^[0-9]{3}-[0-9]{4}-[0-9]{4}$")
    email: Optional[str] = Field(default=None, max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    visit_date: date                                                     # "2026-12-24" → date
    visit_time: time                                                     # "14:30" → time
    # ③ ge=1 : 1 이상 (gt 는 '초과' 라 1명이 막힘) / le=8 : 8 이하
    people: int = Field(default=2, ge=1, le=8)
    seat: SeatType = "window"
    menu: Optional[MenuType] = None
    memo: Optional[str] = Field(default=None, max_length=100)


# 사용자가 '보내는' 예약 정보 = 기본 칸 + 날짜 · 시간 규칙
class ReservationIn(ReservationFields):
    # ④ field_validator : Pydantic v2 의 직접 만드는 검사 (v1 의 validator 는 사용 중단 예정)
    @field_validator("visit_date")
    @classmethod
    def check_date(cls, value: date) -> date:
        if value < date.today():
            # ⑤ ValueError : 검사 함수 안에서 발생시키면 FastAPI 가 422 응답으로 바꿔 줌
            #    (HTTPException 은 라우터에서 상태 코드를 직접 정할 때 사용)
            raise ValueError("지난 날짜는 예약할 수 없습니다.")
        return value

    @field_validator("visit_time")
    @classmethod
    def check_time(cls, value: time) -> time:
        if not (OPEN_TIME <= value <= CLOSE_TIME):
            raise ValueError("예약 시간은 09:00 ~ 21:00 사이여야 합니다.")
        if value.minute not in (0, 30) or value.second != 0:
            raise ValueError("예약 시간은 30분 단위(정각 또는 30분)로 선택해 주세요.")
        return value


# 등록(POST) = 보내는 정보 + 개인정보 동의 (동의는 검사만 하고 저장하지 않음)
class ReservationCreate(ReservationIn):
    agree: bool

    @field_validator("agree")
    @classmethod
    def must_agree(cls, value: bool) -> bool:
        if not value:
            raise ValueError("개인정보 수집에 동의해야 예약할 수 있습니다.")
        return value


# 수정(PUT) = 보내는 정보 그대로 (전체 교체)
class ReservationUpdate(ReservationIn):
    pass


# 응답 = 기본 칸 + id · created_at
#   ReservationIn 이 아니라 ReservationFields 를 물려받는 이유 : 지난 날짜 예약도 목록에 보여야 하므로
class ReservationOut(ReservationFields):
    # ⑥ from_attributes=True : SQLAlchemy 객체를 그대로 넣어도 변환 (v1 의 orm_mode)
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: Optional[datetime] = None
