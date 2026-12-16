# =====================================================================
# vector_db.py  —  임베딩 & 벡터 DB (CLIP + Chroma)               (뼈대 버전)
# =====================================================================
# 관련 문항
#   · [빈칸 B-1]     setup_chroma_db (①~④), query_db (⑤~⑥)   — 문제지 [보기]에서 골라 작성
#   · [코드블럭 K-1] add_images_to_db (K1-3·K1-4)
# ★ 표시 함수의 pass 를 지우고 주석 단계대로 코드를 작성하세요.
#
# 개념 : CLIP 은 텍스트·이미지를 같은 512차원 공간에 놓아 텍스트로 이미지를 검색할 수 있게 한다.
#        Chroma 기본 거리 L2² 는 작을수록 비슷하다.

import os

import chromadb
from chromadb.utils.data_loaders import ImageLoader
from chromadb.utils.embedding_functions import OpenCLIPEmbeddingFunction

from config import COLLECTION_NAME, DATASET_FOLDER, N_RESULTS, VDB_PATH
from utils import list_image_files, show_image_grid


# =====================================================================
# 함수 1. setup_chroma_db()                                 ★ [B-1 ①~④]
# =====================================================================
def setup_chroma_db(vdb_path=VDB_PATH, collection_name=COLLECTION_NAME):
    """CLIP 임베딩 함수를 연결한 Chroma 컬렉션을 생성(또는 기존 것 로드)해 반환합니다."""
    # ① 디스크(path=vdb_path)에 저장되는 클라이언트 생성 (메모리 전용 클라이언트는 오답)
    chroma_client = chromadb.PersistentClient(path=vdb_path)
    # ② uris(파일 경로) → 이미지 배열로 읽어 주는 데이터 로더 생성
    image_loader = ImageLoader()
    # ③ 텍스트·이미지를 같은 공간에 임베딩하는 CLIP 임베딩 함수 생성
    clip = OpenCLIPEmbeddingFunction()
    # ④ "있으면 가져오고 없으면 생성" 하는 메서드로 컬렉션 생성
    #    인자 : name, embedding_function, data_loader
    # 5) 컬렉션 반환
    image_vdb = chroma_client.get_or_create_collection(
        name=collection_name,
        embedding_function=clip,
        data_loader=image_loader,
    )
    return image_vdb


# =====================================================================
# 함수 2. add_images_to_db()                                ★ [K-1 작성]
# =====================================================================
def add_images_to_db(image_vdb, dataset_folder=DATASET_FOLDER, batch_size=50):
    """폴더의 이미지를 벡터 DB 에 등록합니다. 이미 등록된 이미지는 건너뜁니다."""
    # 1) list_image_files 로 정렬된 파일명 리스트
    # 2) ids = 확장자를 뗀 파일명 / uris = 전체 경로
    # 3) 기존 id 조회 : 조회 메서드에 include 를 빈 리스트로 → id 만 가볍게, set 으로 변환
    # 4) 기존 id 에 없는 (id, uri) 쌍만 new_items 로
    # 5) 비어 있으면 "추가할 새 이미지가 없습니다. (현재 DB 이미지 수 : N)" 출력 후 return
    # 6) "새 이미지 N장을 임베딩하여 등록합니다. (CPU 기준 수 분 소요)" 출력
    # 7) batch_size 장씩 잘라 add(ids=..., uris=...), 배치마다 " ...50 / 500 등록" 출력
    # 8) "이미지가 벡터 데이터베이스에 추가되었습니다. (총 N장)" 출력
    pass


# =====================================================================
# 함수 3. query_db()                                        ★ [B-1 ⑤~⑥]
# =====================================================================
def query_db(image_vdb, query, results=N_RESULTS):
    """텍스트 query 와 가장 가까운 이미지를 results 개 검색합니다.
    결과 구조 : {'ids': [[...]], 'uris': [[...]], 'distances': [[...]]}"""
    # ⑤ 텍스트 검색어 리스트를 받는 인자에 [query] 전달
    # 2) n_results 에 results 전달
    # ⑥ include 에 이미지 파일 경로 항목 + "distances"
    return image_vdb.query(
        query_texts=[query],
        n_results = results,
        include=["uris","distances"],
    )


# =====================================================================
# 함수 4. print_results()                                   (제공)
# =====================================================================
def print_results(results):
    """query_db 결과를 사람이 읽기 좋게 출력하고 썸네일도 보여줍니다."""
    uris = results["uris"][0]
    for rank, uri in enumerate(uris):
        print(f"[{rank + 1} 위] ID:{results['ids'][0][rank]}")
        print(f"  Distance: {results['distances'][0][rank]:.4f}")
        print(f"  Path: {uri}")

    captions = [f"{rank + 1} 위 {results['ids'][0][rank]}" for rank in range(len(uris))]
    show_image_grid(uris, captions)


if __name__ == "__main__":
    image_vdb = setup_chroma_db()
    add_images_to_db(image_vdb)
    add_images_to_db(image_vdb)          # 두 번째 실행 : 개수가 늘지 않아야 함
    print("컬렉션 이름:", image_vdb.name, "/ 저장된 항목 수:", image_vdb.count())
    print_results(query_db(image_vdb, "black jacket", results=3))
    # [확인] fashion_images / 500 / 3건 distance 오름차순
