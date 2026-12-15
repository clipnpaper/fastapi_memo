# =====================================================================
# pipeline.py  —  전체 파이프라인 (한국어 질문 → 번역 → 검색 → 비전 LLM → 번역)   ★ 정답 버전
# =====================================================================
# 관련 문항 : [코드블럭 K-3] ask_fashion_rag  (K3-1 4점, K3-2 2점)

from chains import format_prompt_inputs, setup_vision_chain, translate
from config import N_RESULTS
from utils import show_markdown
from vector_db import print_results, query_db, setup_chroma_db

# 컬렉션과 비전 체인은 모듈을 불러올 때 '한 번만' 생성 (질문마다 만들면 느려짐)
image_vdb = setup_chroma_db()
vision_chain = setup_vision_chain()


# =====================================================================
# 함수. ask_fashion_rag()                                    ★ [K-3]
# =====================================================================
def ask_fashion_rag(query_ko, n_results=N_RESULTS, show=True):
    """한국어 질문 하나로 FashionRAG 전체 과정을 실행하고 결과 dict 를 반환합니다."""
    # ① 전처리 : 한국어 → 영어 (CLIP 검색 품질·LLM 이해도 향상)
    query_en = translate(query_ko, "English")

    # ② Retrieval : CLIP 임베딩 기반 이미지 검색
    results = query_db(image_vdb, query_en, results=n_results)

    # ③ Augmentation : 검색 이미지 + 질문 → 프롬프트 입력
    prompt_input = format_prompt_inputs(results, query_en)

    # ④ Generation : 비전 모델이 이미지를 보고 스타일링 조언 생성
    response_en = vision_chain.invoke(prompt_input)

    # ⑤ 후처리 : 영어 → 한국어
    response_ko = translate(response_en, "Korean")

    if show:
        print("번역된 검색어:", query_en)
        print("\n[검색된 이미지]")
        print_results(results)
        print("\n[FashionRAG 의 응답]")
        show_markdown(response_ko)

    return {"query_en": query_en, "results": results,
            "response_en": response_en, "response_ko": response_ko}


# =====================================================================
# (선택) interactive_mode()                                  (제공 영역)
# =====================================================================
def interactive_mode():
    print("FashionRAG 가 여러분의 서비스를 위해 준비되었습니다!")
    while True:
        query_ko = input("\n스타일 질문을 입력하세요 (종료: quit): ").strip()
        if query_ko.lower() in ("quit", "exit", "q", "종료"):
            print("FashionRAG 를 종료합니다.")
            break
        if not query_ko:                 # 빈 입력은 무시
            continue
        try:
            ask_fashion_rag(query_ko)
        except Exception as e:           # API 오류가 나도 루프가 죽지 않도록
            print("오류가 발생했습니다:", e)


if __name__ == "__main__":
    ask_fashion_rag("결혼식 하객룩으로 어울리는 원피스 스타일링 알려줘")
