# =====================================================================
# data_loader.py  —  데이터 준비 (Fashionpedia 스트리밍 → JPEG 저장)   (뼈대 버전)
# =====================================================================
# 관련 문항 : [코드블럭 K-1] save_images  (K-1 12점 중 K1-1·K1-2 6점)
# ★ 표시 함수의 pass 를 지우고 주석 단계대로 코드를 작성하세요. (제공) 표시 함수는 수정하지 않습니다.

import os

from datasets import load_dataset

from config import DATASET_FOLDER, DATASET_ID, NUM_IMAGES
from utils import list_image_files


# =====================================================================
# 함수 1. setup_dataset()                                   (제공)
# =====================================================================
def setup_dataset():
    """Fashionpedia 를 '스트리밍' 모드로 연결하고 저장 폴더를 만듭니다.
    결과는 IterableDataset → dataset[0] 불가, for 반복 / .take(n) 으로 사용."""
    dataset = load_dataset(DATASET_ID, split="train", streaming=True)
    os.makedirs(DATASET_FOLDER, exist_ok=True)
    return dataset


# =====================================================================
# 함수 2. save_images(...)                                  ★ [K-1 작성]
# =====================================================================
def save_images(dataset, dataset_folder=DATASET_FOLDER, num_images=NUM_IMAGES):
    """스트림에서 앞쪽 num_images 장을 JPEG 로 저장하고 저장한 장수를 반환합니다."""
    # 1) 저장 개수를 셀 변수 saved 를 0 으로 시작
    saved = 0
    # 2) 스트림에서 "앞의 num_images 개만" 꺼내는 메서드로 반복 (번호 i 도 함께, i 는 0 부터)
    #    · dataset[i] 인덱스 접근 금지 (스트리밍 데이터셋)
    for i, example in enumerate(dataset.take(num_images)):
    # 3) 샘플의 "image" 컬럼 꺼내기 → 이미 PIL.Image
        image = example["image"]
    # 4) 저장 경로 : image_0001.jpg 형식 (번호는 1부터, 4자리 0 채우기)
        file_path = os.path.join(dataset_folder, f"image_{i+1:04d}.jpg")
    # 5) RGB 로 변환 후 JPEG, quality=90 으로 저장 (RGBA·P 모드는 JPEG 저장 시 에러)
        image.convert("RGB").save(file_path, format="JPEG", quality=90)
        saved += 1
    # 6) saved 1 증가, 50장마다 " .... 50 / 500장 저장" 출력
        if saved % 50 == 0:
            print(f"... {saved} / {num_images}장 저장")
    # 7) "{saved}장의 이미지를 '{폴더}'에 저장완료!" 출력 후 saved 반환
    print(f"{saved}장의 이미지를 '{dataset_folder}에 저장완료!'")
    return saved


# =====================================================================
# 함수 3. prepare_dataset()                                 (제공)
# =====================================================================
def prepare_dataset():
    """이미 저장된 이미지가 충분하면 다운로드를 건너뜁니다."""
    existing = list_image_files(DATASET_FOLDER)
    if len(existing) >= NUM_IMAGES:
        print(f"이미지 {len(existing)}장이 이미 있습니다. 다운로드를 건너뜁니다.")
    else:
        print("Fashionpedia 데이터셋에서 이미지를 다운로드합니다.")
        save_images(setup_dataset(), DATASET_FOLDER, NUM_IMAGES)

    image_files = list_image_files(DATASET_FOLDER)
    print("저장된 이미지 수:", len(image_files))
    print("파일명 예시   :", image_files[:3])
    return image_files


if __name__ == "__main__":
    prepare_dataset()
    # [확인] fashion_dataset/ 에 image_0001.jpg ~ image_0500.jpg / 재실행 시 다운로드 건너뜀
