import random
from pathlib import Path
import cv2
from ultralytics import YOLO

from src.cv.constants import CARS_DATASET_PATH

MEDIA_DIR = CARS_DATASET_PATH / "media"
PROCESSED_DIR = CARS_DATASET_PATH / "data/processed"
WEIGHTS_PATH = CARS_DATASET_PATH / "runs/detect/train/weights/best.pt"
REVIEW_PREVIEW_DIR = CARS_DATASET_PATH / "runs/detect/auto_label_preview"

# Sampling & split settings
FRAMES_PER_VIDEO = 40  # Target number of frames to sample from each .mp4
MIN_FRAME_GAP = 15  # Minimum frame spacing to reduce near-duplicate frames
SPLIT_RATIOS = (0.70, 0.20, 0.10)  # (train, val, test)
IMAGE_EXT = ".jpg"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
JPEG_QUALITY = 95
SEED = 42
SPLITS = ("train", "val", "test")

# Auto-labeling settings
CLASS_NAMES = ["empty", "occupied"]
CONF_THRESHOLD = 0.25
IOU_THRESHOLD = 0.5
IMG_SIZE = 640
OVERWRITE_EXISTING = False  # Set True to overwrite existing .txt labels
SAVE_PREVIEWS = True  # Save annotated preview images for visual review


def math_is_valid_ratios(ratios: tuple[float, float, float]) -> bool:
    return (
        len(ratios) == 3
        and all(r >= 0 for r in ratios)
        and abs(sum(ratios) - 1.0) < 1e-6
    )


def sample_video_frames(
    video_path: Path, target_count: int, min_gap: int
) -> list[tuple[int, "cv2.Mat"]]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        cap.release()
        return []

    max_possible = max(1, total_frames // max(1, min_gap))
    count = (
        min(target_count, total_frames, max_possible)
        if total_frames >= min_gap
        else min(target_count, total_frames)
    )

    if count == 1:
        indices = [total_frames // 2]
    else:
        raw_indices = [
            round(i * (total_frames - 1) / (count - 1)) for i in range(count)
        ]
        indices = []
        for idx in raw_indices:
            if not indices or idx - indices[-1] >= min_gap:
                indices.append(idx)

    sampled = []
    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if ok and frame is not None:
            sampled.append((idx, frame))

    cap.release()
    return sampled


def assign_splits(
    n_items: int, ratios: tuple[float, float, float], rng: random.Random
) -> list[str]:
    train_r, val_r, _ = ratios
    n_train = int(n_items * train_r)
    n_val = int(n_items * val_r)
    n_test = n_items - n_train - n_val

    if n_items >= 3:
        if n_val == 0:
            n_val = 1
            n_train = max(1, n_train - 1)
        if n_test == 0:
            n_test = 1
            if n_train > 1:
                n_train -= 1
            elif n_val > 1:
                n_val -= 1

    labels = ["train"] * n_train + ["val"] * n_val + ["test"] * n_test
    rng.shuffle(labels)
    return labels


def clear_stale_caches(processed_dir: Path) -> None:
    for split in SPLITS:
        cache_file = processed_dir / "labels" / f"{split}.cache"
        if cache_file.exists():
            cache_file.unlink()


def write_classes_files(processed_dir: Path) -> None:
    classes_text = "\n".join(CLASS_NAMES) + "\n"
    for split in SPLITS:
        lbl_dir = processed_dir / "labels" / split
        lbl_dir.mkdir(parents=True, exist_ok=True)
        (lbl_dir / "classes.txt").write_text(classes_text, encoding="utf-8")


def extract_videos_to_processed(
    media_dir: Path = MEDIA_DIR,
    processed_dir: Path = PROCESSED_DIR,
    frames_per_video: int = FRAMES_PER_VIDEO,
    min_gap: int = MIN_FRAME_GAP,
    ratios: tuple[float, float, float] = SPLIT_RATIOS,
    seed: int = SEED,
) -> dict[str, list[Path]]:
    if not math_is_valid_ratios(ratios):
        raise ValueError(f"Split ratios must sum to ~1.0, got {ratios}")

    video_files = sorted(media_dir.glob("*.mp4"))
    if not video_files:
        raise FileNotFoundError(f"No .mp4 files found in {media_dir}")

    for split in SPLITS:
        (processed_dir / "images" / split).mkdir(parents=True, exist_ok=True)
        (processed_dir / "labels" / split).mkdir(parents=True, exist_ok=True)

    rng = random.Random(seed)
    totals = {"train": 0, "val": 0, "test": 0}
    extracted_paths: dict[str, list[Path]] = {"train": [], "val": [], "test": []}

    for video_path in video_files:
        frames = sample_video_frames(video_path, frames_per_video, min_gap)
        if not frames:
            print(f"[skip] No frames read from {video_path.name}")
            continue

        splits = assign_splits(len(frames), ratios, rng)
        per_video_counts = {"train": 0, "val": 0, "test": 0}

        for (frame_idx, frame), split in zip(frames, splits):
            out_name = f"{video_path.stem}_frame_{frame_idx:06d}{IMAGE_EXT}"
            out_path = processed_dir / "images" / split / out_name
            cv2.imwrite(str(out_path), frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
            extracted_paths[split].append(out_path)
            per_video_counts[split] += 1
            totals[split] += 1

        print(
            f"[{video_path.name}] saved {len(frames)} frames -> "
            f"train: {per_video_counts['train']}, val: {per_video_counts['val']}, test: {per_video_counts['test']}"
        )

    clear_stale_caches(processed_dir)
    print(
        f"Extraction done -> train: {totals['train']}, val: {totals['val']}, test: {totals['test']}"
    )
    return extracted_paths


def auto_label_splits(
    weights_path: Path = WEIGHTS_PATH,
    processed_dir: Path = PROCESSED_DIR,
    only_images: dict[str, list[Path]] | None = None,
    conf: float = CONF_THRESHOLD,
    iou: float = IOU_THRESHOLD,
    imgsz: int = IMG_SIZE,
    overwrite: bool = OVERWRITE_EXISTING,
    save_previews: bool = SAVE_PREVIEWS,
) -> None:
    if not weights_path.exists():
        raise FileNotFoundError(f"Weights not found: {weights_path}")

    model = YOLO(str(weights_path))
    if model.names:
        print("Loaded model classes:", model.names)

    write_classes_files(processed_dir)

    for split in SPLITS:
        img_dir = processed_dir / "images" / split
        lbl_dir = processed_dir / "labels" / split
        if not img_dir.exists():
            print(f"[{split}] Skipped (missing {img_dir})")
            continue

        if only_images is not None:
            images = sorted(p for p in only_images.get(split, []) if p.exists())
        else:
            images = sorted(
                p
                for p in img_dir.iterdir()
                if p.is_file() and p.suffix.lower() in IMAGE_EXTS
            )

        if not images:
            print(f"[{split}] No images to auto-label")
            continue

        targets: list[Path] = []
        skipped_existing = 0
        for img_path in images:
            lbl_path = lbl_dir / f"{img_path.stem}.txt"
            if lbl_path.exists() and not overwrite:
                skipped_existing += 1
                continue
            targets.append(img_path)

        if not targets:
            print(f"[{split}] 0 to label ({skipped_existing} already labeled)")
            continue

        preview_dir = REVIEW_PREVIEW_DIR / split
        if save_previews:
            preview_dir.mkdir(parents=True, exist_ok=True)

        results = model.predict(
            source=[str(p) for p in targets],
            conf=conf,
            iou=iou,
            imgsz=imgsz,
            stream=True,
            verbose=False,
        )

        labeled_count = 0
        total_boxes = 0

        for img_path, result in zip(targets, results):
            lbl_path = lbl_dir / f"{img_path.stem}.txt"
            lines: list[str] = []

            if result.boxes is not None and len(result.boxes) > 0:
                cls_ids = result.boxes.cls.cpu().numpy().astype(int)
                xywhn = result.boxes.xywhn.cpu().numpy()

                for cls_id, (xc, yc, w, h) in zip(cls_ids, xywhn):
                    xc = min(max(float(xc), 0.0), 1.0)
                    yc = min(max(float(yc), 0.0), 1.0)
                    w = min(max(float(w), 0.0), 1.0)
                    h = min(max(float(h), 0.0), 1.0)
                    lines.append(f"{cls_id} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}")

            lbl_path.write_text(
                "\n".join(lines) + ("\n" if lines else ""),
                encoding="utf-8",
            )
            labeled_count += 1
            total_boxes += len(lines)

            if save_previews:
                result.save(filename=str(preview_dir / img_path.name))

        print(
            f"[{split}] Auto-labeled {labeled_count} images ({total_boxes} boxes), "
            f"skipped {skipped_existing} existing"
        )

    clear_stale_caches(processed_dir)


def main(label_only_new_frames: bool = True) -> None:
    extracted = extract_videos_to_processed()
    auto_label_splits(
        only_images=extracted if label_only_new_frames else None,
    )


main(label_only_new_frames=True)
