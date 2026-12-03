# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11"]
# ///
"""旅行の写真の小さなサムネイルを images/travel/thumb/ に作る。

Travel カードの「Photos」ボタンに重ねる写真は 32x24px ほどしかないので、
1200px の元の写真ではなく、この小さな画像(1枚 1〜3KB)を読む。

使い方 (サムネイルの無い写真の分だけ作る。--force で全部作り直す):
  uv run scripts/build_travel_thumbs.py
(手元の add_travel_photo.py で写真を足したときは自動で作られる。)
"""
import argparse
from pathlib import Path

from PIL import Image, ImageOps

TRAVEL_DIR = Path(__file__).resolve().parent.parent / "images" / "travel"
THUMB_DIR = TRAVEL_DIR / "thumb"
SIZE = (96, 72)  # 表示の 32x24px の3倍。高解像度の画面でもぼやけない
QUALITY = 75


def thumb_path(photo):
    return THUMB_DIR / Path(photo).name


def build_thumb(photo, force=False):
    """photo のサムネイルを作り、作ったときはその場所を返す"""
    out = thumb_path(photo)
    if out.exists() and not force:
        return None
    with Image.open(photo) as image:
        # 表示と同じく枠いっぱいに切り抜く(CSS の object-fit: cover)
        thumb = ImageOps.fit(image.convert("RGB"), SIZE, Image.LANCZOS)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    thumb.save(out, "WEBP", quality=QUALITY, method=6)
    return out


def main():
    parser = argparse.ArgumentParser(description="旅行の写真のサムネイルを images/travel/thumb/ に作る")
    parser.add_argument("--force", action="store_true", help="あるサムネイルも作り直す")
    args = parser.parse_args()
    for photo in sorted(TRAVEL_DIR.glob("*.webp")):
        out = build_thumb(photo, args.force)
        if out:
            print(f"wrote {out.relative_to(TRAVEL_DIR.parent.parent)} ({out.stat().st_size}B)")


if __name__ == "__main__":
    main()
