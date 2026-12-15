# =====================================================================
# vector_db.py  —  임베딩 & 벡터 DB (CLIP + Chroma)               ★ 정답 버전
# =====================================================================
# 관련 문항
#   · [빈칸 B-1]     setup_chroma_db (①~④), query_db (⑤~⑥)
#   · [코드블럭 K-1] add_images_to_db (K1-3·K1-4)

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
    # ① PersistentClient : 디스크(vdb_path)에 저장 → 껐다 켜도 유지 (EphemeralClient 는 메모리 전용)
    chroma_client = chromadb.PersistentClient(path=vdb_path)

    # ② ImageLoader : uris(파일 경로) → 이미지 배열
    image_loader = ImageLoader()

    # ③ OpenCLIPEmbeddingFunction : ViT-B-32 + laion2b_s34b_b79k, 텍스트·이미지 → 같은 512차원 공간
    #    (첫 실행 시 약 600MB 가중치 다운로드)
    clip = OpenCLIPEmbeddingFunction()

    # ④ get_or_create_collection : 있으면 가져오고 없으면 생성 (create_collection 은 재실행 시 에러)
    image_vdb = chroma_client.get_or_create_collection(
        name=collection_name,
        embedding_function=clip,
        data_loader=image_loader,
    )
    return image_vdb


# =====================================================================
# 함수 2. add_images_to_db()                                ★ [K-1]
# =====================================================================
def add_images_to_db(image_vdb, dataset_folder=DATASET_FOLDER, batch_size=50):
    """폴더의 이미지를 벡터 DB 에 등록합니다. 이미 등록된 이미지는 건너뜁니다."""
    files = list_image_files(dataset_folder)
    ids = [os.path.splitext(f)[0] for f in files]               # image_0001.jpg -> image_0001
    uris = [os.path.join(dataset_folder, f) for f in files]     # 전체 경로

    # [K1-3] include=[] : 벡터·문서는 빼고 id 만 가볍게 조회
    existing_ids = set(image_vdb.get(include=[])["ids"])
    new_items = [(i, u) for i, u in zip(ids, uris) if i not in existing_ids]

    if not new_items:
        print(f"추가할 새 이미지가 없습니다. (현재 DB 이미지 수 : {image_vdb.count()})")
        return

    print(f"새 이미지 {len(new_items)}장을 임베딩하여 등록합니다. (CPU 기준 수 분 소요)")

    # [K1-4] batch_size 장씩 나눠 등록 → 진행 상황 확인 + 메모리 사용량 제한
    #        경로 → ImageLoader → CLIP 이미지 인코더 → 512차원 벡터 → img_vdb 저장
    for start in range(0, len(new_items), batch_size):
        batch = new_items[start:start + batch_size]
        image_vdb.add(
            ids=[i for i, _ in batch],
            uris=[u for _, u in batch],
        )
        print(f" ...{min(start + batch_size, len(new_items))} / {len(new_items)} 등록")

    print(f"이미지가 벡터 데이터베이스에 추가되었습니다. (총 {image_vdb.count()}장)")


# =====================================================================
# 함수 3. query_db()                                        ★ [B-1 ⑤~⑥]
# =====================================================================
def query_db(image_vdb, query, results=N_RESULTS):
    """텍스트 query 와 가장 가까운 이미지를 results 개 검색합니다.
    결과 구조 : {'ids': [[...]], 'uris': [[...]], 'distances': [[...]]}
                바깥 리스트 = 검색어 순서, 안쪽 리스트 = 순위 순서"""
    return image_vdb.query(
        query_texts=[query],              # ⑤ 텍스트 검색어 '리스트'
        n_results=results,
        include=["uris", "distances"],    # ⑥ 경로 + 거리 ('ids' 는 항상 포함)
    )


# =====================================================================
# 함수 4. print_results()                                   (제공 영역)
# =====================================================================
def print_results(results):
    """query_db 결과를 사람이 읽기 좋게 출력하고 썸네일도 보여줍니다."""
    uris = results["uris"][0]                            # 첫 번째 검색어의 결과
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
