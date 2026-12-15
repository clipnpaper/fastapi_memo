# =====================================================================
# app/schemas.py  —  요청 · 응답 데이터 검사 (Pydantic v2)            (뼈대 버전)
# =====================================================================
# 관련 문항 : [빈칸 B-2] ①~⑥  — 문제지 [보기]에서 골라 작성
# 핵심 : 브라우저 검사는 '친절', 서버 검사는 '보안' → HTML 검사를 꺼도 서버가 422 로 막아야 한다.
# ★ TODO 자리를 채우고, 검사 함수의 pass 를 지워 작성하세요.

from datetime import date, datetime, time
from typing import Optional
# TODO ①: 정해진 값만 허용하는 타입을 typing 에서 import
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
# TODO ④: Pydantic v2 의 필드 검사 데코레이터를 pydantic 에서 import
from pydantic import field_validator

# ① TODO: SeatType = 'window' · 'table' · 'terrace' 만 허용하는 타입
# ① TODO: MenuType = 'americano' · 'latte' · 'cake' 만 허용하는 타입
SeatType = Literal['window', 'table','terrace']
MenuType = Literal['americano','latte','cake']

OPEN_TIME = time(9, 0)      # (제공) 영업 시작
CLOSE_TIME = time(21, 0)    # (제공) 영업 종료


class ReservationFields(BaseModel):
    """예약 정보의 '칸' 과 기본 검사 조건 (등록 · 수정 · 응답 공통 부모)"""
    name: str = Field(min_length=1, max_length=50)                       # (제공)
    # ② TODO: phone — 010-1234-5678 형식 정규식 r"^[0-9]{3}-[0-9]{4}-[0-9]{4}$" 검사
    phone: str = Field(pattern=r"^[0-9]{3}-[0-9]{4}-[0-9]{4}$")
    email: Optional[str] = Field(default=None, max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")   # (제공)
    visit_date: date                                                     # (제공)
    visit_time: time                                                     # (제공)
    # ③ TODO: people — 기본값 2, 1 이상 8 이하
    people: int = Field(default=2, ge=1, le=8)
    seat: SeatType = "window"                                            # (제공)
    menu: Optional[MenuType] = None                                      # (제공)
    memo: Optional[str] = Field(default=None, max_length=100)           # (제공)


class ReservationIn(ReservationFields):
    """사용자가 '보내는' 예약 정보 = 기본 칸 + 날짜 · 시간 규칙"""

    # ④ TODO: visit_date 검사 데코레이터 + @classmethod
    @field_validator("visit_date")
    @classmethod
    def check_date(cls, value: date) -> date:
        # 1) 오늘보다 이전이면 ⑤ 예외 발생 — "지난 날짜는 예약할 수 없습니다."
        # 2) 통과하면 value 반환
        if value < date.today():
            raise ValueError("지난 날짜는 예약할 수 없습니다.")
        return value

    # ④ TODO: visit_time 검사 데코레이터 + @classmethod\
    @field_validator("visit_time")
    @classmethod
    def check_time(cls, value: time) -> time:
        # 1) OPEN_TIME ~ CLOSE_TIME 밖이면 ⑤ "예약 시간은 09:00 ~ 21:00 사이여야 합니다."
        # 2) 분이 0 · 30 이 아니거나 초가 0 이 아니면 ⑤ "예약 시간은 30분 단위(정각 또는 30분)로 선택해 주세요."
        # 3) 통과하면 value 반환
        if not (OPEN_TIME <= value <= CLOSE_TIME):
            raise ValueError("예약 시간은 09:00 ~ 21:00 사이여야 합니다.")
        if value.minute not in (0, 30) or value.second != 0:
            raise ValueError("예약 시간은 30분 단위(정각 또는 30분)로 선택해 주세요.")
        return value


class ReservationCreate(ReservationIn):
    """등록(POST) = 보내는 정보 + 개인정보 동의 (동의는 검사만 하고 저장하지 않음)"""
    agree: bool

    # ④ TODO: agree 검사 데코레이터 + @classmethod
    @field_validator("agree")
    @classmethod
    def must_agree(cls, value: bool) -> bool:
        # 1) False 면 ⑤ "개인정보 수집에 동의해야 예약할 수 있습니다."
        # 2) 통과하면 value 반환
        if not value:
            raise ValueError("개인정보 수집에 동의해야 예약할 수 있습니다.")
        return value


class ReservationUpdate(ReservationIn):
    """수정(PUT) = 보내는 정보 그대로 (전체 교체)"""
    pass


class ReservationOut(ReservationFields):
    """응답 = 기본 칸 + id · created_at  (지난 날짜도 보여야 하므로 ReservationIn 이 아닌 Fields 상속)"""
    # ⑥ TODO: SQLAlchemy 객체를 그대로 변환할 수 있도록 model_config 설정
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: Optional[datetime] = None
