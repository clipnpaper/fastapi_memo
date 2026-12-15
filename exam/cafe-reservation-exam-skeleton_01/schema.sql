-- ==============================================================
--  STEP 1. 프로젝트 구조와 준비  ·  schema.sql
-- ==============================================================
--  📍 학습 순서 : STEP 1 준비 → 2 DB 연결 → 3 모델 → 4 스키마 → 5 CRUD → 6 API 라우터 → 7 앱 조립 → 8 SPA 화면 → 9 실행·테스트
--  🎯 이 파일의 역할 : MySQL 에 DB · 전용 계정 · 테이블을 만드는 SQL
--  🔗 함께 보는 파일 : .env 의 아이디·비밀번호, app/models.py 의 테이블 구조
--  📖 교안 : 교안.html 의 'STEP 1' 탭
-- ==============================================================
-- 실행 방법 : MySQL 관리자(root)로 접속해서 이 파일 전체를 실행합니다.
--   (MySQL Workbench 에서 열어 번개 버튼 클릭, 또는 터미널에서 mysql -u root -p < schema.sql)

-- 1) 데이터베이스 만들기 (utf8mb4 : 한글 · 이모지까지 저장 가능한 문자 설정)
CREATE DATABASE IF NOT EXISTS corin_cafe
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2) 이 프로젝트 전용 계정 만들기 (.env 의 아이디 · 비밀번호와 같아야 합니다)
CREATE USER IF NOT EXISTS 'cafe_user'@'localhost' IDENTIFIED BY 'cafe_pass';

-- 3) 전용 계정에 corin_cafe DB 의 모든 권한 주기
GRANT ALL PRIVILEGES ON corin_cafe.* TO 'cafe_user'@'localhost';
FLUSH PRIVILEGES;

-- 4) 예약 테이블 (참고용)
--    서버를 처음 실행하면 app/models.py 를 보고 같은 테이블을 자동으로 만들어 줍니다.
--    직접 만들어 보고 싶을 때만 아래 문장을 실행하세요.
USE corin_cafe;

CREATE TABLE IF NOT EXISTS reservations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  phone VARCHAR(13) NOT NULL,
  email VARCHAR(100) NULL,
  visit_date DATE NOT NULL,
  visit_time TIME NOT NULL,
  people INT NOT NULL,
  seat VARCHAR(10) NOT NULL,
  menu VARCHAR(20) NULL,
  memo VARCHAR(100) NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 5) 확인용 조회
SELECT * FROM reservations;
-- ==============================================================
--  ✏️ 스스로 해보기 (STEP 1)
--    [과제 1] MySQL Workbench 에서 schema.sql 을 실행한 뒤, 왼쪽 목록에 corin_cafe 와 reservations 테이블이 생겼는지 확인해 보세요.
--    [과제 2] .env.example 을 복사해 .env 를 만들고, 내 MySQL 계정 정보로 바꿔 보세요.
--    [과제 3] (MySQL 이 없다면) .env 의 DATABASE_URL 을 SQLite 줄로 바꿔 보세요.
-- ==============================================================
