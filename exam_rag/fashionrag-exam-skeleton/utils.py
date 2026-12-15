# =====================================================================
# utils.py  —  [준비 단계] 보조 함수 모음  (제공 영역)          (뼈대 버전 · 제공 코드)
# =====================================================================
# 노트북에서는 이미지·마크다운을 셀 아래에 바로 출력하고,
# 터미널에서 .py 로 실행할 때는 썸네일을 captures/ 에 저장하고 마크다운은 텍스트로 출력합니다.

import os

from PIL import Image

from config import CAPTURE_FOLDER, IMAGE_EXTS


def _in_notebook():
    """Jupyter(IPython 커널)에서 실행 중이면 True"""
    try:
        from IPython import get_ipython
        shell = get_ipython()
        return shell is not None and shell.__class__.__name__ == "ZMQInteractiveShell"
    except ImportError:
        return False


# =====================================================================
# 함수 1. list_image_files(folder)
# =====================================================================
def list_image_files(folder):
    """folder 안의 이미지 파일 이름을 '정렬된 리스트'로 반환합니다.
    image_0001.jpg 처럼 0 채우기로 저장하므로 문자열 정렬 == 번호 순서."""
    if not os.path.isdir(folder):
        return []
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(IMAGE_EXTS))


# =====================================================================
# 함수 2. show_image_grid(paths, captions=None, thumb=220)
# =====================================================================
def show_image_grid(paths, captions=None, thumb=220):
    """여러 이미지를 가로로 이어 붙인 '썸네일 한 장'으로 출력합니다. (PIL 만 사용)"""
    thumbs = []
    for p in paths:
        img = Image.open(p).convert("RGB")
        img.thumbnail((thumb, thumb))            # 비율 유지하며 thumb × thumb 안으로 축소
        thumbs.append(img)

    if not thumbs:
        print("(표시할 이미지가 없습니다.)")
        return

    gap = 10                                     # 이미지 사이 여백
    width = sum(t.width for t in thumbs) + gap * (len(thumbs) - 1)
    height = max(t.height for t in thumbs)
    canvas = Image.new("RGB", (width, height), "white")

    x = 0
    for t in thumbs:
        canvas.paste(t, (x, 0))
        x += t.width + gap

    if _in_notebook():
        from IPython.display import display
        display(canvas)
    else:
        os.makedirs(CAPTURE_FOLDER, exist_ok=True)
        out = os.path.join(CAPTURE_FOLDER, "last_grid.jpg")
        canvas.save(out, format="JPEG", quality=90)
        print(f"(썸네일 저장: {out})")

    if captions:
        print(" | ".join(captions))


# =====================================================================
# 함수 3. guess_mime(path)
# =====================================================================
def guess_mime(path):
    """파일 확장자로 이미지 MIME 타입을 추정합니다. (data URL 만들 때 사용)"""
    ext = os.path.splitext(path)[1].lower()
    return "image/png" if ext == ".png" else "image/jpeg"


# =====================================================================
# 함수 4. show_markdown(text)   — 노트북이면 렌더링, 아니면 텍스트 출력
# =====================================================================
def show_markdown(text):
    if _in_notebook():
        from IPython.display import Markdown, display
        display(Markdown(text))
    else:
        print(text)


if __name__ == "__main__":
    from config import DATASET_FOLDER
    files = list_image_files(DATASET_FOLDER)
    print("이미지 수:", len(files), "/ 예시:", files[:3])
    if files:
        show_image_grid([os.path.join(DATASET_FOLDER, f) for f in files[:3]], files[:3])
    print(guess_mime("a.png"), guess_mime("b.JPG"))
