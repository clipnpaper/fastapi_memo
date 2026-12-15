# =====================================================================
# app.py  —  Gradio 웹 UI 서비스화                                (뼈대 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-3] gradio_answer (K3-3 3점), build_demo + launch (K3-4 3점)
# 실행 : python app.py
# ★ 표시 함수의 pass 를 지우고 주석 단계대로 코드를 작성하세요.

import gradio as gr

from pipeline import ask_fashion_rag


# =====================================================================
# 함수. gradio_answer()                                      ★ [K-3 작성]
# =====================================================================
def gradio_answer(query_ko):
    """(이미지 경로 리스트, 한국어 답변) 을 반환 — outputs 순서와 일치해야 함"""
    # 1) 질문이 None 이거나 공백뿐이면 API 호출 없이 ([], "질문을 입력하세요.") 반환
    # 2) 공백을 제거한 질문으로 ask_fashion_rag 호출 (show=False)
    # 3) (첫 번째 검색어의 이미지 경로 리스트, 한국어 답변) 반환
    pass


# =====================================================================
# UI 구성 build_demo()                                       ★ [K-3 작성]
# =====================================================================
def build_demo():
    """Blocks 레이아웃으로 화면을 만들고 이벤트를 연결한 demo 를 반환합니다."""
    # 1) 제목 "FashionRAG" 로 Blocks 컨텍스트(with 문) 열기
    # 2) Markdown 제목 → Textbox(label "스타일 질문 (한국어)", placeholder) → Button("검색 + 스타일링 조언", primary)
    #    → Gallery(label "검색된 이미지", 2열) → Markdown(답변 출력)
    # 3) 버튼 클릭 / Textbox 엔터 이벤트 : 함수 gradio_answer, 입력 Textbox, 출력 [Gallery, 답변 Markdown]
    # 4) demo 반환
    pass


if __name__ == "__main__":
    # 외부 공유 URL 생성 옵션을 켜고 실행하세요.  (빈칸 대신 직접 작성)
    pass
    # [확인] *.gradio.live URL / 갤러리 2장 + 한국어 답변 / 빈 질문 안내 / captures/ 에 캡처 저장
