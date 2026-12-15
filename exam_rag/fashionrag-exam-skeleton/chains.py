# =====================================================================
# chains.py  —  LangChain 체인 (번역 / 비전) + 이미지 인코딩      (뼈대 버전)
# =====================================================================
# 관련 문항
#   · [빈칸 B-2]     setup_translation_chain (①~③), translate (⑥), setup_vision_chain (④~⑤)
#   · [코드블럭 K-2] encode_image, format_prompt_inputs
# ★ 표시 함수의 pass 를 지우고 주석 단계대로 코드를 작성하세요.
#
# LCEL : 입력 dict → 프롬프트(메시지 목록) → 모델(AIMessage) → 파서(str)
# data URL : data:<MIME 타입>;base64,<base64 문자열>

import base64

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from config import TRANSLATION_MODEL, VISION_MODEL, load_api_key
from utils import guess_mime

load_api_key()          # (제공) ChatOpenAI 를 만들기 전에 API 키를 환경변수에 등록


# =====================================================================
# PART 1. 번역 체인                                         ★ [B-2 ①~③]
# =====================================================================
def setup_translation_chain():
    """'프롬프트 | 모델 | 파서' 번역 체인을 반환합니다."""
    # ① 모델 : TRANSLATION_MODEL, 무작위성 인자를 0.0 으로
    # ② (역할, 내용) 튜플 리스트로 프롬프트 생성
    #    system : "You are a professional translator. Translate the following text to {target_lang}.
    #              Keep markdown formatting. Output only the translation."
    #    user   : "{text}"
    # ③ 프롬프트 → 모델 → StrOutputParser() 를 LCEL 연산자로 연결해 반환
    pass


translation_chain = setup_translation_chain()     # (제공) 모듈을 불러올 때 한 번만 생성


def translate(text, target_lang):
    """text 를 target_lang('English', 'Korean' …)으로 번역한 문자열을 반환합니다.  ★ [B-2 ⑥]"""
    # ⑥ translation_chain 을 실행하는 메서드에 {"text": ..., "target_lang": ...} 전달 후 결과 반환
    pass


# =====================================================================
# PART 2. 비전 체인                                         ★ [B-2 ④~⑤]
# =====================================================================
def setup_vision_chain():
    """텍스트 1개 + 이미지 2장을 비전 모델에 보내는 체인을 반환합니다."""
    # 1) 비전 모델 : VISION_MODEL, 무작위성 0.0
    # 2) system : 패션·스타일링 보조자 / 이미지의 특정 부분을 직접 언급 / 대화체, 목록 최소화 / 마크다운 사용
    #    (영문 원문: "You are a helpful fashion and styling assistant. Answer the user's question using the
    #     given image context with direct references to parts of the images provided. Maintain a more
    #     conversational tone, don't make too many lists. Use markdown formatting for highlights,
    #     emphasis, and structure.")
    # 3) user : 콘텐츠 블록 리스트
    #      · 텍스트 블록 : "What are some ideas for styling {user_query}"
    #      · 이미지 블록 2개 : ④ type 값 / url = "data:{image_mime_n};⑤,{image_data_n}"  (n = 1, 2)
    # 4) 프롬프트 → 비전 모델 → StrOutputParser() 체인 반환
    pass


# =====================================================================
# 함수 3. encode_image()                                    ★ [K-2 작성]
# =====================================================================
def encode_image(path):
    """이미지 파일 → base64 문자열(str)"""
    # 1) 파일을 바이너리 읽기 모드로 열기 (with 문)
    # 2) 읽은 bytes 를 base64 인코딩 → 아직 bytes
    # 3) utf-8 로 디코딩해 str 반환 (bytes 반환 시 감점)
    pass


# =====================================================================
# 함수 4. format_prompt_inputs()                            ★ [K-2 작성]
# =====================================================================
def format_prompt_inputs(data, user_query):
    """검색 결과 + 질문 → 비전 프롬프트 입력 dict
    반환 키 : user_query, image_data_1, image_mime_1, image_data_2, image_mime_2"""
    # 1) 첫 번째 검색어의 경로 목록 꺼내기 (결과는 2차원 리스트)
    # 2) 2개 미만이면 ValueError("이미지가 최소 2장이 필요합니다. 검색결과 N장")
    # 3) {"user_query": user_query} 로 시작
    # 4) 상위 2장, 번호 n 을 1부터 : image_data_n ← encode_image / image_mime_n ← guess_mime
    # 5) dict 반환
    pass


if __name__ == "__main__":
    from vector_db import query_db, setup_chroma_db

    print(translate("데이트할 때 입을 빨간 원피스", "English"))
    vision_chain = setup_vision_chain()
    sample = format_prompt_inputs(query_db(setup_chroma_db(), "black jacket"), "black jacket")
    print(list(sample.keys()))
    print(sample["image_mime_1"], sample["image_data_1"][:10])
    # [확인] 키 5개 / image/jpeg / "/9j/" 로 시작
