# =====================================================================
# app.py  —  Gradio 웹 UI 서비스화                                ★ 정답 버전
# =====================================================================
# 관련 문항 : [코드블럭 K-3] gradio_answer (K3-3 3점), build_demo + launch (K3-4 3점)
# 실행 : python app.py  → 로컬 URL + *.gradio.live 공유 URL 출력

import gradio as gr

from pipeline import ask_fashion_rag


# =====================================================================
# 함수. gradio_answer()                                      ★ [K-3]
# =====================================================================
def gradio_answer(query_ko):
    """(이미지 경로 리스트, 한국어 답변) 을 반환 — outputs=[gallery, answer] 순서와 일치"""
    if not query_ko or not query_ko.strip():
        return [], "질문을 입력하세요."               # 빈 질문이면 API 호출하지 않음

    out = ask_fashion_rag(query_ko.strip(), show=False)   # 웹에서는 노트북 출력 불필요
    return out["results"]["uris"][0], out["response_ko"]


# =====================================================================
# UI 구성 build_demo()                                       ★ [K-3]
# =====================================================================
def build_demo():
    with gr.Blocks(title="FashionRAG") as demo:
        gr.Markdown("## FashionRAG 스타일링 어시스턴트")
        query = gr.Textbox(
            label="스타일 질문 (한국어)",
            placeholder="예) 결혼식 하객룩으로 어울리는 원피스 스타일링 알려줘",
        )
        btn = gr.Button("검색 + 스타일링 조언", variant="primary")
        gallery = gr.Gallery(label="검색된 이미지", columns=2, height=320)
        answer = gr.Markdown()

        # 버튼 클릭 / 입력칸 엔터 모두 같은 함수·입출력으로 연결
        btn.click(gradio_answer, inputs=query, outputs=[gallery, answer])
        query.submit(gradio_answer, inputs=query, outputs=[gallery, answer])
    return demo


if __name__ == "__main__":
    build_demo().launch(share=True)        # share=True : 외부 공유 URL 생성
