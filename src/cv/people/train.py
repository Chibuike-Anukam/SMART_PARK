from src.cv.utils import *
from src.cv.constants import PEOPLE_DATASET_PATH, CV_PATH

from ultralytics import settings

settings.update({"datasets_dir": str(PEOPLE_DATASET_PATH.resolve())})


def train():
    model = YOLO(CV_PATH / "yolo26n.pt")

    # Start training
    model.train(
        data=PEOPLE_DATASET_PATH / "data/dataset.yaml",
        epochs=50,  # Number of training epochs
        imgsz=640,  # Input image size
        batch=16,  # Batch size (adjust based on GPU memory)
        freeze=10,
        device="cpu",  # GPU device: use "cuda" for Win & "mps" for Mac
        project=str(PEOPLE_DATASET_PATH / "runs/detect"),
        name="train",
    )


def main():
    train()


main()
