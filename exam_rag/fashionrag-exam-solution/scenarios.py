# =====================================================================
# scenarios.py  —  결과 검증 시연 시나리오 S1~S4  (S5 는 app.py)   ★ 정답 버전
# =====================================================================
# 채점 : 기대 결과와 일치 2점 / 다르지만 원인 분석·수정 시도 기록 1점 / 미실행 0점

from chains import format_prompt_inputs
from pipeline import ask_fashion_rag, image_vdb
from vector_db import add_images_to_db, print_results, query_db


def s1_text_search():
    """S1. 텍스트 → 이미지 검색 : 3건, distance 오름차순"""
    results = query_db(image_vdb, "black jacket", results=3)
    print_results(results)
    dists = results["distances"][0]
    print("오름차순 확인:", dists == sorted(dists))


def s2_no_duplicate():
    """S2. 중복 등록 방지 : '추가할 새 이미지가 없습니다' + 개수 유지"""
    before = image_vdb.count()
    add_images_to_db(image_vdb)
    print("개수 유지 확인:", before == image_vdb.count())


def s3_full_pipeline():
    """S3. 전체 파이프라인 : 영어 검색어 + 이미지 2장 + 한국어 답변 + 키 4개"""
    out = ask_fashion_rag("결혼식 하객룩으로 어울리는 원피스 스타일링 알려줘")
    print("반환 키:", sorted(out.keys()))


def s4_error_handling():
    """S4. 예외 처리 : 결과 1건이면 지정 메시지의 ValueError"""
    r1 = query_db(image_vdb, "red dress", results=1)
    try:
        format_prompt_inputs(r1, "red dress")
        print("ValueError 가 발생하지 않았습니다. (확인 필요)")
    except ValueError as e:
        print("ValueError:", e)


if __name__ == "__main__":
    for title, fn in [("S1. 텍스트 → 이미지 검색", s1_text_search),
                      ("S2. 중복 등록 방지", s2_no_duplicate),
                      ("S3. 전체 파이프라인", s3_full_pipeline),
                      ("S4. 예외 처리", s4_error_handling)]:
        print(f"\n===== {title} =====")
        fn()
    print("\nS5. Gradio 공유는 'python app.py' 로 실행하세요.")
