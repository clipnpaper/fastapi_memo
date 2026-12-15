# =====================================================================
# scenarios.py  —  결과 검증 시연 시나리오 S1~S4  (S5 는 app.py)   (뼈대 버전)
# =====================================================================
# 채점 : 기대 결과와 일치 2점 / 다르지만 원인 분석·수정 시도 기록 1점 / 미실행 0점
# 결과는 엑셀 '시연 시나리오' 시트의 "실제 결과 기록" 칸에 적습니다.

from chains import format_prompt_inputs
from pipeline import ask_fashion_rag, image_vdb
from vector_db import add_images_to_db, print_results, query_db


def s1_text_search():
    """S1. 텍스트 → 이미지 검색"""
    # "black jacket" 3건 검색 → print_results → distance 가 오름차순인지 출력
    # 참고값 : image_0298(0.7250), image_0103(0.7271), image_0428(0.7329)
    pass


def s2_no_duplicate():
    """S2. 중복 등록 방지"""
    # 등록 전 개수 기록 → add_images_to_db 재실행 → 개수가 같은지 출력
    # 기대 : "추가할 새 이미지가 없습니다. (현재 DB 이미지 수 : 500)"
    pass


def s3_full_pipeline():
    """S3. 전체 파이프라인"""
    # ask_fashion_rag("결혼식 하객룩으로 어울리는 원피스 스타일링 알려줘") → 반환 키 출력
    # 참고값 : image_0231(0.7300), image_0380(0.7438)
    pass


def s4_error_handling():
    """S4. 예외 처리"""
    # "red dress" 1건 검색 → format_prompt_inputs 호출을 try/except 로 감싸 ValueError 메시지 출력
    # 기대 : "이미지가 최소 2장이 필요합니다. 검색결과 1장"
    pass


if __name__ == "__main__":
    for title, fn in [("S1. 텍스트 → 이미지 검색", s1_text_search),
                      ("S2. 중복 등록 방지", s2_no_duplicate),
                      ("S3. 전체 파이프라인", s3_full_pipeline),
                      ("S4. 예외 처리", s4_error_handling)]:
        print(f"\n===== {title} =====")
        fn()
    print("\nS5. Gradio 공유는 'python app.py' 로 실행하세요.")
