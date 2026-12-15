# =====================================================================
# pipeline.py  —  전체 파이프라인 (한국어 질문 → 번역 → 검색 → 비전 LLM → 번역)   (뼈대 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-3] ask_fashion_rag  (K3-1 4점, K3-2 2점)
# ★ 표시 함수의 pass 를 지우고 주석 단계대로 코드를 작성하세요.

from chains import format_prompt_inputs, setup_vision_chain, translate
from config import N_RESULTS
from utils import show_markdown
from vector_db import print_results, query_db, setup_chroma_db

# (제공) 컬렉션과 비전 체인은 모듈을 불러올 때 '한 번만' 생성
image_vdb = setup_chroma_db()
vision_chain = setup_vision_chain()


# =====================================================================
# 함수. ask_fashion_rag()                                    ★ [K-3 작성]
# =====================================================================
def ask_fashion_rag(query_ko, n_results=N_RESULTS, show=True):
    """한국어 질문 하나로 FashionRAG 전체 과정을 실행하고 결과 dict 를 반환합니다."""
    # ① 전처리     : 한국어 질문 → 영어 (query_en)
    # ② Retrieval  : query_en 으로 n_results 개 검색 (results)
    # ③ Augmentation : results + query_en → 프롬프트 입력 dict
    # ④ Generation : vision_chain 실행 → response_en
    # ⑤ 후처리     : response_en → 한국어 (response_ko)
    # 6) show 가 True 이면
    #      "번역된 검색어: …" → "[검색된 이미지]" + print_results → "[FashionRAG 의 응답]" + show_markdown
    # 7) {"query_en", "results", "response_en", "response_ko"} dict 반환
    pass


# =====================================================================
# (선택) interactive_mode()                                  (제공)
# =====================================================================
def interactive_mode():
    print("FashionRAG 가 여러분의 서비스를 위해 준비되었습니다!")
    while True:
        query_ko = input("\n스타일 질문을 입력하세요 (종료: quit): ").strip()
        if query_ko.lower() in ("quit", "exit", "q", "종료"):
            print("FashionRAG 를 종료합니다.")
            break
        if not query_ko:
            continue
        try:
            ask_fashion_rag(query_ko)
        except Exception as e:
            print("오류가 발생했습니다:", e)


if __name__ == "__main__":
    ask_fashion_rag("결혼식 하객룩으로 어울리는 원피스 스타일링 알려줘")
    # [확인] 영어 검색어 / 이미지 2장 / 각 이미지를 언급하는 한국어 답변
