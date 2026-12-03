# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11"]
# ///
"""旅行の写真から、サイトで使う大きさの WebP を作る。

1枚の元写真から次の3つを作る(ファイル名は同じ。例: peru-1.webp)。
  images/travel/peru-1.webp        長辺 1200px・品質 90。スマホと普通の画面で見る
  images/travel/large/peru-1.webp  長辺 2400px・品質 90。高解像度の大きな画面だけが読む(srcset)
                                   元写真が 1200px 以下なら作らない
  images/travel/thumb/peru-1.webp  360x270px。Travel カードの「Photos」ボタンに扇状に重ねる写真

元写真から作り直す(JPEG / PNG。EXIF の向きに回し、GPS などの EXIF は書き込まない):
  uv run scripts/build_travel_images.py images/travel/peru-1.jpg
  -> js/travel-photos.js に書く srcset を表示する
元写真が無い写真のサムネイルだけ作る(サムネイルの無い分だけ):
  uv run scripts/build_travel_images.py
手元の add_travel_photo.py で写真を足したときも、この大きさで作られる。
"""
import argparse
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
TRAVEL_DIR = ROOT / "images" / "travel"
LARGE_DIR = TRAVEL_DIR / "large"
THUMB_DIR = TRAVEL_DIR / "thumb"
# 写真の束は最大 860px 幅。スマホ(幅 400px 前後 x 3倍)は 1200px で足りる。
# Retina の PC (最大 1720px) は、圧縮の劣化も減らすため余裕をもって 2400px・品質 90 にする
SIZES = [(TRAVEL_DIR, 1200, 90), (LARGE_DIR, 2400, 90)]
THUMB_SIZE = (360, 270)  # 表示の 150x112px を高解像度の画面でもくっきり出す大きさ
THUMB_QUALITY = 80


def build_thumb(image, name):
    # 表示と同じく枠いっぱいに切り抜く(CSS の object-fit: cover)
    thumb = ImageOps.fit(image.convert("RGB"), THUMB_SIZE, Image.LANCZOS)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    thumb.save(THUMB_DIR / name, "WEBP", quality=THUMB_QUALITY, method=6)


def build_images(image, name):
    """image(向きを直したもの)から3つの大きさを作り、TRAVEL_PHOTOS に書く srcset を返す。

    元写真が小さく large を作らないときは None を返す(srcset は要らない)。
    """
    image = image.convert("RGB")
    srcset = []
    for out_dir, long_side, quality in SIZES:
        if out_dir is not TRAVEL_DIR and max(image.size) <= SIZES[0][1]:
            break  # 引き伸ばしても画質は上がらないので、大きい版は作らない
        resized = image.copy()
        resized.thumbnail((long_side, long_side), Image.LANCZOS)
        out_dir.mkdir(parents=True, exist_ok=True)
        # exif を渡さないので、GPS などの撮影情報は書き込まれない
        resized.save(out_dir / name, "WEBP", quality=quality, method=6)
        srcset.append(f"{(out_dir / name).relative_to(ROOT).as_posix()} {resized.width}w")
    build_thumb(image, name)
    return ", ".join(srcset) if len(srcset) > 1 else None


def main():
    parser = argparse.ArgumentParser(description="旅行の写真からサイトで使う大きさの WebP を作る")
    parser.add_argument("originals", nargs="*", type=Path, help="元写真。省略するとサムネイルの無い写真の分だけ作る")
    args = parser.parse_args()

    if not args.originals:
        for photo in sorted(TRAVEL_DIR.glob("*.webp")):
            if not (THUMB_DIR / photo.name).exists():
                with Image.open(photo) as image:
                    build_thumb(image, photo.name)
                print(f"wrote images/travel/thumb/{photo.name}")
        return

    for original in args.originals:
        name = original.stem + ".webp"
        with Image.open(original) as image:
            srcset = build_images(ImageOps.exif_transpose(image), name)
        print(f"wrote {name}")
        if srcset:
            print(f"  srcset: '{srcset}'")


if __name__ == "__main__":
    main()
