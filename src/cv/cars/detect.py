from src.cv.utils import *
from src.cv.constants import CARS_DATASET_PATH, CV_PATH

CLASS_COLORS_BGR = {
    "empty": (0, 255, 0),  # Green
    "occupied": (0, 0, 255),  # Red
}
DEFAULT_COLOR_BGR = (255, 255, 0)  # Fallback for any other class


def draw_predictions(frame, result) -> object:
    annotated = frame.copy()
    boxes = result.boxes
    if boxes is None or len(boxes) == 0:
        return annotated

    names = result.names or {}
    xyxy_list = boxes.xyxy.cpu().numpy()
    cls_list = boxes.cls.cpu().numpy().astype(int)
    conf_list = boxes.conf.cpu().numpy()
    track_ids = (
        boxes.id.cpu().numpy().astype(int)
        if boxes.id is not None
        else [None] * len(xyxy_list)
    )

    for (x1, y1, x2, y2), cls_id, conf, track_id in zip(
        xyxy_list, cls_list, conf_list, track_ids
    ):
        label_name = str(names.get(cls_id, cls_id))
        color = CLASS_COLORS_BGR.get(label_name.lower(), DEFAULT_COLOR_BGR)

        p1 = (int(round(x1)), int(round(y1)))
        p2 = (int(round(x2)), int(round(y2)))
        cv.rectangle(annotated, p1, p2, color, thickness=2)

        text = (
            f"{label_name} {conf:.2f}"
            if track_id is None
            else f"#{track_id} {label_name} {conf:.2f}"
        )
        (tw, th), baseline = cv.getTextSize(text, cv.FONT_HERSHEY_SIMPLEX, 0.55, 1)
        box_top = max(0, p1[1] - th - baseline - 6)
        box_bottom = max(th + baseline + 4, p1[1])

        cv.rectangle(
            annotated, (p1[0], box_top), (p1[0] + tw + 8, box_bottom), color, -1
        )
        cv.putText(
            annotated,
            text,
            (p1[0] + 4, box_bottom - baseline - 2),
            cv.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            thickness=1,
            lineType=cv.LINE_AA,
        )

    return annotated


def detect(video_path: Path = None):
    # Default
    # model = YOLO(CV_PATH / "yolo26n.pt")

    # Trained
    model = YOLO(CARS_DATASET_PATH / "runs/detect/train/weights/best.pt")
    print(model.names)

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
            tracker=str(CARS_DATASET_PATH / "botsort.yaml"),
            verbose=False,
        )

        annotated_frame = draw_predictions(frame, results[0])

        cv.imshow(f"Cars Detect - FPS: {cap_fps}", annotated_frame)

        # Press 'q' to quit
        if cv.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv.destroyAllWindows()


def main():
    detect(CARS_DATASET_PATH / "media/footage2.mp4")
    # detect()


main()
