# =====================================================================
# chains.py  —  LangChain 체인 (번역 체인 / 비전 체인) + 이미지 인코딩
# =====================================================================
# 관련 문항
#   · [빈칸 B-2]     번역 체인 · 비전 프롬프트 · translate       12점 (빈칸당 2점 × 6)
#   · [코드블럭 K-2] encode_image, format_prompt_inputs         12점
#
# 핵심 개념 — LCEL (LangChain Expression Language)
#   파이프 연산자로 구성요소를 이어 "체인"을 만들고, 앞 단계의 출력이 다음 단계의 입력이 된다.
#
#     입력 dict  {"text": "...", "target_lang": "English"}
#        │  ChatPromptTemplate  : {변수} 를 채워 메시지 목록 생성
#        ▼
#     [SystemMessage, HumanMessage]
#        │  ChatOpenAI          : OpenAI API 호출
#        ▼
#     AIMessage(content="...")
#        │  StrOutputParser     : content 만 꺼냄
#        ▼
#     "..." (str)
#
# 핵심 개념 — base64 와 data URL
#   · 이미지 파일은 바이너리라 JSON 텍스트에 바로 넣을 수 없다.
#   · base64 : 바이너리를 A-Z a-z 0-9 + / 64개 문자로 표현 (용량 약 1.33배 증가)
#   · data URL 형식 : data:<MIME 타입>;base64,<base64 문자열>
#     → 파일을 인터넷에 올리지 않고 URL 자리에 직접 넣을 수 있다.
#
# ---------------------------------------------------------------------
# [필요한 import]
#   · base64
#   · langchain_openai 의 ChatOpenAI
#   · langchain_core.prompts 의 ChatPromptTemplate
#   · langchain_core.output_parsers 의 StrOutputParser
#   · config 의 TRANSLATION_MODEL, VISION_MODEL
#   · utils 의 guess_mime
#
# =====================================================================
# PART 1. 번역 체인                                         ★ [B-2 빈칸 ①~③, ⑥]
# =====================================================================
#   목적 : 한국어 질문 → 영어(검색용), 영어 답변 → 한국어(사용자용) 로 바꾸는 재사용 체인
#
#   단계
#     1) [빈칸 ①] 번역 모델 만들기
#        · 모델명은 TRANSLATION_MODEL
#        · 번역처럼 "정답에 가까운 일관된 출력" 이 필요하므로 무작위성을 0.0 으로 둡니다.
#          이 무작위성을 조절하는 인자 이름을 고릅니다.
#     2) [빈칸 ②] 번역 프롬프트 만들기
#        · (역할, 내용) 튜플 "리스트" 로 대화형 프롬프트를 만드는 생성 메서드를 고릅니다.
#          (단일 문자열 하나로 만드는 메서드와 구분)
#        · system : "You are a professional translator. Translate the following text to {target_lang}.
#                    Keep markdown formatting. Output only the translation."
#        · user   : "{text}"
#        · {target_lang} 덕분에 목표 언어도 변수로 받아 체인 하나를 재사용합니다.
#          (호출할 때마다 모델·프롬프트·체인을 새로 만드는 방식보다 효율적)
#     3) [빈칸 ③] 프롬프트 → 모델 → 문자열 파서 를 LCEL 연산자로 연결해 translation_chain 을 만듭니다.
#     4) [빈칸 ⑥] translate(text, target_lang) 함수
#        · translation_chain 을 "실행하는 메서드" 에 {"text": ..., "target_lang": ...} dict 를 넘기고
#          결과 문자열을 반환합니다.
#
#   확인 : translate("데이트할 때 입을 빨간 원피스", "English") → "Red dress to wear on a date" 와 비슷한 결과
#
# =====================================================================
# PART 2. 비전 체인 setup_vision_chain()                     ★ [B-2 빈칸 ④~⑤]
# =====================================================================
#   목적 : 텍스트 1개 + 이미지 2장을 함께 비전 모델에 보내 스타일링 조언을 받는 체인을 반환
#
#   단계
#     1) 비전 모델 만들기 : 모델명 VISION_MODEL, 무작위성 0.0
#        (gpt-4o / gpt-4o-mini 는 이미지를 입력으로 이해하는 멀티모달 모델)
#     2) 프롬프트 만들기
#        · system : 패션·스타일링 보조자 역할 / 제공된 이미지의 특정 부분을 직접 언급하며 답할 것 /
#                   대화하듯 답하고 목록은 너무 많이 쓰지 말 것 / 마크다운으로 강조·구조화할 것
#        · user   : 문자열이 아니라 "콘텐츠 블록 리스트" 로 구성합니다.
#            블록 1 : 텍스트 블록 — "What are some ideas for styling {user_query}"
#            블록 2 : 이미지 블록 — url 자리에 data URL (MIME 은 {image_mime_1}, 데이터는 {image_data_1})
#            블록 3 : 이미지 블록 — url 자리에 data URL (MIME 은 {image_mime_2}, 데이터는 {image_data_2})
#        · [빈칸 ④] 이미지 블록의 type 값 — OpenAI 콘텐츠 블록 규격의 이미지 타입 문자열
#        · [빈칸 ⑤] data URL 의 MIME 뒤, 쉼표 앞에 들어가는 인코딩 표시
#        · MIME 을 "image/jpeg" 로 고정하지 않고 변수로 받는 이유 : PNG 파일도 올바르게 전달하기 위해
#     3) 프롬프트 → 비전 모델 → 문자열 파서 를 연결한 체인을 반환합니다.
#
# =====================================================================
# 함수 3. encode_image(path)                                ★ [K-2 작성 영역]
# =====================================================================
#   목적 : 이미지 파일을 읽어 base64 "문자열(str)" 로 변환
#
#   단계
#     1) 파일을 "바이너리 읽기" 모드로 엽니다. (with 문 사용 → 자동으로 닫힘)
#     2) 읽은 bytes 를 base64 로 인코딩합니다. → 결과는 아직 bytes 입니다.
#     3) bytes 를 utf-8 로 "디코딩" 해 일반 문자열로 바꿔 반환합니다.
#
#     흐름 : 이미지 bytes ─(base64 인코딩)→ b'/9j/4AAQ…' ─(디코딩)→ '/9j/4AAQ…' (str)
#
#   자주 하는 실수
#     · 텍스트 모드로 열기 → UnicodeDecodeError
#     · 디코딩을 빠뜨려 bytes 반환 → 프롬프트에 b'...' 가 그대로 들어감 (부분점수 1점)
#
# =====================================================================
# 함수 4. format_prompt_inputs(data, user_query)             ★ [K-2 작성 영역]
# =====================================================================
#   목적 : 검색 결과(data)와 질문으로 비전 프롬프트에 넣을 입력 dict 를 만든다  (= Augmentation)
#
#   단계
#     1) data 는 query_db 의 결과 dict 입니다.
#        2차원 리스트 구조이므로 "첫 번째 검색어" 의 경로 목록을 꺼냅니다.
#     2) 경로가 2개 미만이면 아래 메시지로 ValueError 를 발생시킵니다.
#          "이미지가 최소 2장이 필요합니다. 검색결과 N장"
#        (그대로 두면 IndexError 로 중단되어 원인을 알기 어려움)
#     3) 결과 dict 를 {"user_query": user_query} 로 시작합니다.
#     4) 상위 2장만 골라 번호 n 을 1부터 붙여 반복합니다.
#        · "image_data_{n}" 키 → encode_image(경로)
#        · "image_mime_{n}" 키 → guess_mime(경로)
#     5) 완성된 dict 를 반환합니다.
#
#   반환 예시 (키 5개)
#     user_query / image_data_1 / image_mime_1 / image_data_2 / image_mime_2
#
# ---------------------------------------------------------------------
# [단독 실행 블록]
#   if __name__ == "__main__": 아래에서
#     translate 동작 확인 → setup_vision_chain() → "black jacket" 검색 결과로 format_prompt_inputs 실행 후
#     키 목록, image_mime_1, image_data_1 앞 10자 출력
#
# [확인 포인트]
#   · 키 5개가 모두 있는가
#   · image_mime_1 == "image/jpeg"
#   · image_data_1 이 "/9j/" 로 시작하는가 (JPEG 파일의 base64 시작 패턴)
# =====================================================================
