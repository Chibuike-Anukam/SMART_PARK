from src.cv.utils import *
from src.cv.constants import (
    RANDOM_SEED,
    PEOPLE_DATASET_PATH,
    TRAINING_SIZE,
    VALIDATION_SIZE,
    TESTING_SIZE,
    ALLOWED_IMAGE_EXTS,
)

random.seed(RANDOM_SEED)

VERBOSE = False

src_img_dir: Path = PEOPLE_DATASET_PATH / "data/raw/images"
dest_img_dir: Path = PEOPLE_DATASET_PATH / "data/processed/images"

src_label_dir: Path = PEOPLE_DATASET_PATH / "data/raw/labels"
dest_label_dir: Path = PEOPLE_DATASET_PATH / "data/processed/labels"


def split_images():
    images: list[Path] = []

    for ext in ALLOWED_IMAGE_EXTS:
        pattern = os.path.join(src_img_dir, f"*{ext}")
        images.extend(glob.glob(pattern))

    if VERBOSE:
        print(f"Images: {len(images)}")

    random.shuffle(images)

    train_size = int(len(images) * TRAINING_SIZE)
    val_size = int(len(images) * VALIDATION_SIZE)
    test_size = int(len(images) * TESTING_SIZE)

    train_list: list[Path] = []
    val_list: list[Path] = []
    test_list: list[Path] = []

    for _ in range(train_size):
        chosen_img = random.choice(images)
        train_list.append(chosen_img)
        images.remove(chosen_img)

    for _ in range(val_size):
        chosen_img = random.choice(images)
        val_list.append(chosen_img)
        images.remove(chosen_img)

    for _ in range(test_size):
        chosen_img = random.choice(images)
        test_list.append(chosen_img)
        images.remove(chosen_img)

    if VERBOSE:
        print(f"Train Images: {len(train_list)}")
        print(f"Val Images: {len(val_list)}")
        print(f"Test Images: {len(test_list)}")

    for image in train_list:
        shutil.copy(image, dest_img_dir / "train")

    for image in val_list:
        shutil.copy(image, dest_img_dir / "val")

    for image in test_list:
        shutil.copy(image, dest_img_dir / "test")


def split_labels():
    for label in os.listdir(src_label_dir):
        label_dot_idx = label.rfind(".")
        label_name = label[:label_dot_idx]

        found = False

        if not found:
            for image in os.listdir(dest_img_dir / "train"):
                image_dot_idx = image.rfind(".")
                image_name = image[:image_dot_idx]

                if label_name == image_name:
                    shutil.copy(src_label_dir / label, dest_label_dir / "train")
                    found = True
                    break

        if not found:
            for image in os.listdir(dest_img_dir / "val"):
                image_dot_idx = image.rfind(".")
                image_name = image[:image_dot_idx]

                if label_name == image_name:
                    shutil.copy(src_label_dir / label, dest_label_dir / "val")
                    found = True
                    break

        if not found:
            for image in os.listdir(dest_img_dir / "test"):
                image_dot_idx = image.rfind(".")
                image_name = image[:image_dot_idx]

                if label_name == image_name:
                    shutil.copy(src_label_dir / label, dest_label_dir / "test")
                    found = True
                    break


def split_dataset():
    split_images()
    split_labels()


def main():
    split_dataset()


main()
