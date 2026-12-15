# =====================================================================
# chains.py  —  LangChain 체인 (번역 / 비전) + 이미지 인코딩      ★ 정답 버전
# =====================================================================
# 관련 문항
#   · [빈칸 B-2]     setup_translation_chain (①~③), translate (⑥), setup_vision_chain (④~⑤)
#   · [코드블럭 K-2] encode_image, format_prompt_inputs

import base64

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from config import TRANSLATION_MODEL, VISION_MODEL, load_api_key
from utils import guess_mime

load_api_key()          # ChatOpenAI 를 만들기 전에 API 키를 환경변수에 등록


# =====================================================================
# PART 1. 번역 체인                                         ★ [B-2 ①~③]
# =====================================================================
def setup_translation_chain():
    """'프롬프트 | 모델 | 파서' 번역 체인을 반환합니다. 목표 언어도 변수로 받아 재사용."""
    # ① temperature=0.0 : 무작위성 최소화 → 일관된 번역
    translation_model = ChatOpenAI(model=TRANSLATION_MODEL, temperature=0.0)

    # ② from_messages : (역할, 내용) 튜플 리스트로 대화형 프롬프트 생성
    translation_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a professional translator. "
                   "Translate the following text to {target_lang}. "
                   "Keep markdown formatting. Output only the translation."),
        ("user", "{text}"),
    ])

    # ③ | : 입력 dict → 메시지 목록 → AIMessage → str
    return translation_prompt | translation_model | StrOutputParser()


translation_chain = setup_translation_chain()     # 모듈을 불러올 때 한 번만 생성


def translate(text, target_lang):
    """text 를 target_lang('English', 'Korean' …)으로 번역한 문자열을 반환합니다."""
    # ⑥ invoke : 체인 실행
    return translation_chain.invoke({"text": text, "target_lang": target_lang})


# =====================================================================
# PART 2. 비전 체인                                         ★ [B-2 ④~⑤]
# =====================================================================
def setup_vision_chain():
    """텍스트 1개 + 이미지 2장을 비전 모델에 보내는 '프롬프트 | 모델 | 파서' 체인을 반환합니다."""
    vision_model = ChatOpenAI(model=VISION_MODEL, temperature=0.0)

    image_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a helpful fashion and styling assistant. "
         "Answer the user's question using the given image context with direct references "
         "to parts of the images provided. Maintain a more conversational tone, "
         "don't make too many lists. Use markdown formatting for highlights, emphasis, and structure."),
        # user 메시지 = 콘텐츠 블록 리스트 (텍스트 1 + 이미지 2)
        # ④ "image_url" : OpenAI 콘텐츠 블록의 이미지 타입
        # ⑤ base64     : data:<MIME>;base64,<데이터>
        ("user", [
            {"type": "text", "text": "What are some ideas for styling {user_query}"},
            {"type": "image_url", "image_url": {"url": "data:{image_mime_1};base64,{image_data_1}"}},
            {"type": "image_url", "image_url": {"url": "data:{image_mime_2};base64,{image_data_2}"}},
        ]),
    ])
    return image_prompt | vision_model | StrOutputParser()


# =====================================================================
# 함수 3. encode_image()                                    ★ [K-2]
# =====================================================================
def encode_image(path):
    """이미지 파일 → base64 문자열(str)
    bytes --b64encode--> base64 bytes --decode('utf-8')--> str"""
    with open(path, "rb") as f:                              # 'rb' = 바이너리 읽기
        return base64.b64encode(f.read()).decode("utf-8")


# =====================================================================
# 함수 4. format_prompt_inputs()                            ★ [K-2]
# =====================================================================
def format_prompt_inputs(data, user_query):
    """검색 결과 + 질문 → 비전 프롬프트 입력 dict (Augmentation)
    반환 키 : user_query, image_data_1, image_mime_1, image_data_2, image_mime_2"""
    uris = data["uris"][0]                                   # [K2-2] 첫 번째 검색어의 결과

    if len(uris) < 2:                                        # [K2-3] IndexError 대신 명확한 안내
        raise ValueError(f"이미지가 최소 2장이 필요합니다. 검색결과 {len(uris)}장")

    inputs = {"user_query": user_query}
    for n, path in enumerate(uris[:2], start=1):             # [K2-4] 상위 2장 (n = 1, 2)
        inputs[f"image_data_{n}"] = encode_image(path)
        inputs[f"image_mime_{n}"] = guess_mime(path)
    return inputs


if __name__ == "__main__":
    from vector_db import query_db, setup_chroma_db

    print(translate("데이트할 때 입을 빨간 원피스", "English"))
    vision_chain = setup_vision_chain()
    sample = format_prompt_inputs(query_db(setup_chroma_db(), "black jacket"), "black jacket")
    print(list(sample.keys()))
    print(sample["image_mime_1"], sample["image_data_1"][:10])
