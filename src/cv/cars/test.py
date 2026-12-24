from src.cv.utils import *
from src.cv.constants import CARS_DATASET_PATH

VERBOSE = False
CONF_THRESHOLD = 0.25


def predict(verbose: bool = VERBOSE) -> Path:
    weights_path = CARS_DATASET_PATH / "runs/detect/train/weights/best.pt"
    source_dir = CARS_DATASET_PATH / "data/processed/images/test"
    save_dir = CARS_DATASET_PATH / "runs/detect/predict"
    save_dir.mkdir(parents=True, exist_ok=True)

    model = YOLO(weights_path)
    results = model.predict(
        source=source_dir,
        conf=CONF_THRESHOLD,
        save=False,
        verbose=False,
    )

    for idx, result in enumerate(results):
        source_path = Path(result.path) if result.path else Path(f"image_{idx}.jpg")
        out_file = save_dir / source_path.name
        result.save(filename=str(out_file))

        if verbose and result.boxes is not None:
            for box in result.boxes:
                xyxy = [round(v, 1) for v in box.xyxy[0].tolist()]
                conf = box.conf[0].item()
                cls_id = int(box.cls[0].item())
                cls_name = result.names.get(cls_id, cls_id)
                print(f"[{source_path.name}] {cls_name} ({conf:.2f}) at {xyxy}")

    if verbose:
        print(f"Saved {len(results)} annotated images to: {save_dir}")

    return save_dir


if __name__ == "__main__":
    predict()
