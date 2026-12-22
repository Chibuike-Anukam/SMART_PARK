from src.cv.utils import *
from src.cv.constants import CARS_DATASET_PATH, CV_PATH

DATASET_ROOT = CARS_DATASET_PATH / "data/processed"
RAW_JSON_DIR = CARS_DATASET_PATH / "data/raw/labels"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
SPLITS = ("train", "val", "test")


def find_json_for_image(split: str, stem: str) -> Path | None:
    candidates = [
        RAW_JSON_DIR / split / f"{stem}.json",
        DATASET_ROOT / "labels" / split / f"{stem}.json",
        RAW_JSON_DIR / f"{stem}.json",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def convert_split(split: str) -> tuple[int, int]:
    img_dir = DATASET_ROOT / "images" / split
    lbl_dir = DATASET_ROOT / "labels" / split

    if not img_dir.exists():
        print(f"[{split}] Skipped (missing {img_dir})")
        return 0, 0

    lbl_dir.mkdir(parents=True, exist_ok=True)
    converted = 0
    missing_json = 0

    for img_path in sorted(img_dir.iterdir()):
        if not img_path.is_file() or img_path.suffix.lower() not in IMAGE_EXTS:
            continue

        json_path = find_json_for_image(split, img_path.stem)
        if json_path is None:
            missing_json += 1
            continue

        with Image.open(img_path) as im:
            img_w, img_h = im.size

        data = json.loads(json_path.read_text(encoding="utf-8"))
        lines = []
        for box in data.get("labels", []):
            x1, y1, x2, y2 = box["x1"], box["y1"], box["x2"], box["y2"]
            if img_w <= 0 or img_h <= 0 or x2 <= x1 or y2 <= y1:
                continue

            x_center = min(max(((x1 + x2) / 2.0) / img_w, 0.0), 1.0)
            y_center = min(max(((y1 + y2) / 2.0) / img_h, 0.0), 1.0)
            width = min(max((x2 - x1) / img_w, 0.0), 1.0)
            height = min(max((y2 - y1) / img_h, 0.0), 1.0)

            lines.append(f"0 {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}")

        (lbl_dir / f"{img_path.stem}.txt").write_text(
            "\n".join(lines) + ("\n" if lines else ""),
            encoding="utf-8",
        )
        converted += 1

    print(f"[{split}] Converted: {converted}, Missing JSON: {missing_json}")
    return converted, missing_json


def clear_stale_caches() -> None:
    for split in SPLITS:
        cache_file = DATASET_ROOT / "labels" / f"{split}.cache"
        if cache_file.exists():
            cache_file.unlink()
            print(f"Removed stale cache: {cache_file}")


def main():
    for split in SPLITS:
        convert_split(split)
    clear_stale_caches()


main()
