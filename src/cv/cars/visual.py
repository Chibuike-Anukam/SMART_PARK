from src.cv.utils import *

from src.cv.constants import CARS_DATASET_PATH

dest_img_dir: Path = CARS_DATASET_PATH / "data/processed/images"
dest_label_dir: Path = CARS_DATASET_PATH / "data/processed/labels"

VERBOSE = True

AMOUNT = 20


def read_yolo_labels(label_path: Path | str) -> list[list[float]]:
    """Reads a YOLO .txt file and returns a list of bounding boxes."""
    boxes = []
    if not Path(label_path).exists():
        return boxes

    with open(label_path, "r") as f:
        for line in f:
            if line.strip():
                parts = list(map(float, line.strip().split()))
                boxes.append(parts)
    return boxes


def plot_yolo_boxes(image_path: Path | str, label_path: Path | str):
    """Loads an image and overlays its YOLO bounding boxes."""
    img = Image.open(image_path)
    img_w, img_h = img.size

    boxes = read_yolo_labels(label_path)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.imshow(img)

    for box in boxes:
        class_id, x_c, y_c, w, h = box

        # Denormalize coordinates back to pixel values
        pixel_w = w * img_w
        pixel_h = h * img_h
        pixel_x_c = x_c * img_w
        pixel_y_c = y_c * img_h

        # Convert from center (x, y) to top-left (x_min, y_min) for Matplotlib
        x_min = pixel_x_c - (pixel_w / 2)
        y_min = pixel_y_c - (pixel_h / 2)

        # Create and add the rectangle patch
        if class_id == 0:
            edge_color = "g"
        else:
            edge_color = "r"

        rect = patches.Rectangle(
            (x_min, y_min),
            pixel_w,
            pixel_h,
            linewidth=2,
            edgecolor=edge_color,
            facecolor="none",
        )
        ax.add_patch(rect)

    plt.axis("off")
    plt.show()


def main():
    images = {}
    labels = {}

    splits = ["train", "val", "test"]
    chosen_split = random.choice(splits)

    for image in os.listdir(dest_img_dir / chosen_split):
        image_dot_idx = image.rfind(".")
        image_name = image[:image_dot_idx]

        images[image_name] = image

    for label in os.listdir(dest_label_dir / chosen_split):
        label_dot_idx = label.rfind(".")
        label_name = label[:label_dot_idx]

        if label_name in list(images.keys()):
            labels[label_name] = label

    for _ in range(AMOUNT):
        id = random.choice(list(images.keys()))

        chosen_image = dest_img_dir / chosen_split / images[id]
        chosen_label = dest_label_dir / chosen_split / labels[id]

        plot_yolo_boxes(chosen_image, chosen_label)


main()
