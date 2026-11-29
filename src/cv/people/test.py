from src.cv.utils import *
from src.cv.constants import PEOPLE_DATASET_PATH

VERBOSE = False


def predict():
    model = YOLO(PEOPLE_DATASET_PATH / "runs/detect/train/weights/best.pt")

    output_base_dir = PEOPLE_DATASET_PATH / "runs/detect"
    save_dir = output_base_dir / "predict"
    save_dir.mkdir(parents=True, exist_ok=True)

    results = model.predict(
        source=PEOPLE_DATASET_PATH / "data/processed/images/test",
        conf=0.25,  # Filter out low-confidence detections
        save=False,  # Don't automatically save annotated result images
        verbose=VERBOSE,  # Print or Don't Print per-image output
    )

    for idx, result in enumerate(results):
        source_path = Path(result.path) if result.path else Path(f"image_{idx}.jpg")
        out_file = save_dir / source_path.name
        result.save(filename=str(out_file))

        if VERBOSE:
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    # Get coordinates in xmin, ymin, xmax, ymax format
                    xyxy = box.xyxy[0].tolist()
                    conf = box.conf[0].item()  # Confidence score
                    cls = box.cls[0].item()  # Class ID

                    print(f"Detected class {cls} with {conf:.2f} confidence at {xyxy}")
            print("\n")

    if VERBOSE:
        print(f"Model predictions saved to: {save_dir}")


def main():
    predict()


main()
