from src.cv.utils import *
from src.cv.constants import PEOPLE_DATASET_PATH, CV_PATH


def detect(video_path: Path = None):
    # Default
    # model = YOLO(CV_PATH / "yolo26n.pt")

    # Trained
    model = YOLO(PEOPLE_DATASET_PATH / "runs/detect/train/weights/best.pt")

    if video_path and video_path.exists():
        cap = cv.VideoCapture(video_path)
    else:
        cap = cv.VideoCapture(0)  # 0 = Built-in Camera, 1 = External Camera

    if not cap.isOpened():
        raise RuntimeError("Could not open camera")

    cap_fps = cap.get(cv.CAP_PROP_FPS)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # Default tracker="bytetrack.yaml"
        # Better tracker="botsort.yaml"
        results = model.track(
            frame,
            conf=0.25,
            persist=True,
            tracker=PEOPLE_DATASET_PATH / "botsort.yaml",
            verbose=False,
        )

        annotated_frame = results[0].plot()

        cv.imshow(f"People Detect - FPS: {cap_fps}", annotated_frame)

        # Press 'q' to quit
        if cv.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv.destroyAllWindows()


def main():
    # detect(PEOPLE_DATASET_PATH / "video_test.mp4")
    detect()


main()
