# =====================================================================
# config.py  —  [준비 단계] 실습 설정값 모음  (제공 영역)        (뼈대 버전 · 제공 코드)
# =====================================================================
# 경로·모델명·개수 같은 값을 한 곳에 모아, 이 파일만 고치면 전체 동작이 바뀌도록 합니다.

import os
from getpass import getpass

from dotenv import load_dotenv

# ---------------------------------------------------------------------
# [STEP 0-3] 경로 설정값
# ---------------------------------------------------------------------
# .py 파일에서는 __file__ 로 이 파일의 위치를 알 수 있음 (노트북에서는 os.getcwd() 사용)
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DATASET_FOLDER  = os.path.join(BASE_DIR, "fashion_dataset")   # 이미지 저장 폴더
VDB_PATH        = os.path.join(BASE_DIR, "img_vdb")           # Chroma DB 저장 폴더
CAPTURE_FOLDER  = os.path.join(BASE_DIR, "captures")          # 썸네일·화면 캡처 저장 폴더
COLLECTION_NAME = "fashion_images"                            # 3자 이상, 영문/숫자/._-

# ---------------------------------------------------------------------
# [STEP 0-4] 데이터 · 검색 설정값
# ---------------------------------------------------------------------
DATASET_ID = "detection-datasets/fashionpedia"
NUM_IMAGES = 500                          # 시간이 부족하면 100 으로 줄여도 됨
N_RESULTS  = 2                            # 비전 프롬프트에 이미지 2장이 들어감
IMAGE_EXTS = (".jpg", ".jpeg", ".png")

# ---------------------------------------------------------------------
# [STEP 0-5] 모델 설정값
# ---------------------------------------------------------------------
TRANSLATION_MODEL = "gpt-4o-mini"         # 한<->영 번역용
VISION_MODEL      = "gpt-4o-mini"         # 이미지를 이해하는 비전 모델 (gpt-4o 로 바꾸면 품질↑ 비용↑)


# ---------------------------------------------------------------------
# [STEP 0-2] OpenAI API 키 로드  (.env -> 환경변수 -> 직접 입력 순서)
# ---------------------------------------------------------------------
def load_api_key():
    """OPENAI_API_KEY 를 찾아 환경변수에 등록하고 키 문자열을 반환합니다."""
    load_dotenv(os.path.join(BASE_DIR, ".env"))          # 프로젝트 루트의 .env 읽기
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        # .env 도 환경변수도 없으면 화면에 노출되지 않게 직접 입력받음
        api_key = getpass("OpenAI API 키를 입력하세요 (sk-...): ").strip()

    if not api_key:
        raise ValueError("OPENAI_API_KEY 가 설정되지 않았습니다. .env 파일 또는 입력으로 설정하세요.")

    # ChatOpenAI 는 환경변수 OPENAI_API_KEY 를 자동으로 읽어 사용함
    os.environ["OPENAI_API_KEY"] = api_key
    return api_key


if __name__ == "__main__":
    key = load_api_key()
    print("API 키 설정 완료:", key[:6] + "...")        # 보안상 앞 6자리만 출력
    print("작업 폴더   :", BASE_DIR)
    print("이미지 폴더 :", DATASET_FOLDER)
    print("벡터DB 폴더 :", VDB_PATH)
