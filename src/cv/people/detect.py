from src.cv.utils import *
from src.cv.constants import PEOPLE_DATASET_PATH, CV_PATH

# model = YOLO(CV_PATH / "yolo26n.pt") # Default

model = YOLO(PEOPLE_DATASET_PATH / "runs/detect/train/weights/best.pt")  # Trained

cap = cv.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open camera")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    results = model(frame, conf=0.5, verbose=False)

    annotated_frame = results[0].plot()

    cv.imshow(f"Camera Feed - FPS: {cap.get(cv.CAP_PROP_FPS)}", annotated_frame)

    # Press 'q' to quit
    if cv.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv.destroyAllWindows()
