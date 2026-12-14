# =====================================================================
# app/models.py  —  reservations 테이블 ORM 모델                     (주석 버전)
# =====================================================================
# 관련 문항 : [빈칸 B-1] ⑤~⑥     배점 : B-1 전체 12점 중 4점 (빈칸당 2점)
#
# 핵심 개념
#   · 클래스 하나 = 테이블 하나 / 클래스 변수 하나 = 컬럼 하나
#   · SQLAlchemy 2.0 문법 : 이름: Mapped[파이썬 타입] = mapped_column(DB 타입, 옵션)
#   · 기본은 NOT NULL, ⑤ 타입 힌트로 감싸면 NULL 허용
#   · HTML 폼의 입력 칸과 1:1 대응 (단, 동의 체크박스 agree 는 검사에만 쓰고 저장하지 않음)
#
# ---------------------------------------------------------------------
# [필요한 import]
#   · datetime 의 date, datetime, time
#   · typing 에서 ⑤ NULL 허용 타입 힌트
#   · sqlalchemy 의 Date, DateTime, Integer, String, Time, func
#   · sqlalchemy.orm 의 Mapped, mapped_column
#   · .database 의 Base
#
# ---------------------------------------------------------------------
# [클래스] Reservation(Base)
#   1) ⑥ 테이블 이름을 "reservations" 로 지정하는 클래스 변수를 맨 위에 씁니다.   ★ B-1 ⑥
#   2) 컬럼 정의 (위에서 아래 순서)
#
#      컬럼         | 파이썬 타입       | DB 타입         | 옵션 / 설명
#      -------------+-------------------+-----------------+------------------------------
#      id           | int               | (자동)          | 기본 키, 인덱스, 자동 증가
#      name         | str               | String(50)      | 필수
#      phone        | str               | String(13)      | 010-1234-5678
#      email        | ⑤ str (NULL 허용) | String(100)     | 선택          ★ B-1 ⑤
#      visit_date   | date              | Date            | 폼의 day → visit_date
#      visit_time   | time              | Time            | 폼의 at → visit_time
#      people       | int               | Integer         |
#      seat         | str               | String(10)      | window / table / terrace
#      menu         | ⑤ str (NULL 허용) | String(20)      | 선택          ★ B-1 ⑤
#      memo         | ⑤ str (NULL 허용) | String(100)     | 선택          ★ B-1 ⑤
#      created_at   | datetime          | DateTime        | DB 가 저장 순간의 시각을 자동 기록 (서버 기본값 = 현재 시각)
#
# ---------------------------------------------------------------------
# 자주 하는 실수
#   · String 에 길이를 빼먹음 → MySQL 은 VARCHAR 길이 필수라 오류
#   · 컬럼 이름을 date · time 으로 지어 파이썬 date · time 과 헷갈림
#   · 이미 만들어진 테이블에 컬럼을 추가해도 create_all 은 반영하지 않음 (ALTER TABLE 또는 재생성 필요)
# =====================================================================
