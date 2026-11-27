from utils import *
from constants import RANDOM_SEED, DATASET_PATH

random.seed(RANDOM_SEED)

DEBUGGING = False
VERBOSE = True

ALLOWED_IMAGE_EXTS = [".jpg", ".png"]
ALLOWED_LABEL_EXTS = [".json", ".yaml"]

input_image_dir = DATASET_PATH / "images"
input_label_dir = DATASET_PATH / "labels"

TRAINING_SIZE = 0.7


def CreateTrainAndValFolders():
    for folder in ["train", "val"]:
        (input_image_dir / folder).mkdir(parents=True, exist_ok=True)
        (input_label_dir / folder).mkdir(parents=True, exist_ok=True)
    if VERBOSE:
        print("Created dataset/image/train")
        print("Created dataset/image/val")
        print("Created dataset/label/train")
        print("Created dataset/label/val\n")


def PlaceRawDataset():
    for filename in os.listdir(DATASET_PATH):
        if os.path.isfile(filename):
            if filename.startswith("."):
                continue

            dot_idx = filename.rfind(".")
            ext = filename[dot_idx:] if dot_idx != -1 else "?"

            file_path = DATASET_PATH / filename

            if ext in ALLOWED_IMAGE_EXTS:
                new_image_file_path = input_image_dir / filename

                if not new_image_file_path.exists():
                    shutil.move(file_path, input_image_dir)

            elif ext in ALLOWED_LABEL_EXTS:
                new_label_file_path = input_label_dir / filename

                if not new_label_file_path.exists():
                    shutil.move(file_path, input_label_dir)
            else:
                if VERBOSE:
                    print(f"File: {filename} does NOT have a valid extension!")


def SplitDataset():
    all_images = sorted(
        [
            f
            for f in os.listdir(input_image_dir)
            if f.endswith(tuple(ALLOWED_IMAGE_EXTS))
        ]
    )

    random.shuffle(all_images)

    split_idx = int(len(all_images) * TRAINING_SIZE)

    train_images = all_images[:split_idx]
    val_images = all_images[split_idx:]

    if DEBUGGING:
        print(f"Train Images: {train_images}")
        print(f"Val Images: {val_images}\n")

    MoveFiles(
        train_images,
        input_image_dir,
        input_label_dir,
        input_image_dir / "train",
        input_label_dir / "train",
    )

    MoveFiles(
        val_images,
        input_image_dir,
        input_label_dir,
        input_image_dir / "val",
        input_label_dir / "val",
    )

    CleanUp(input_image_dir)
    CleanUp(input_label_dir)

    if VERBOSE:
        print("Cleaned up dataset/images")
        print("Cleaned up dataset/labels\n")


def MoveFiles(image_list, src_img_dir, src_label_dir, dst_img_dir, dst_label_dir):
    for img_name in image_list:

        shutil.move(os.path.join(src_img_dir, img_name), dst_img_dir / img_name)

        label_name = img_name.replace(".jpg", ".txt")
        src_label_path = os.path.join(src_label_dir, label_name)

        dst_label_path = dst_label_dir / label_name

        if not os.path.exists(src_label_path):
            with open(dst_label_path, "w") as f:
                pass
            continue

        with open(src_label_path, "r") as f:
            lines = f.readlines()

        new_lines = []
        for line in lines:
            parts = line.strip().split()
            cls = int(parts[0])
            if cls == 0:
                continue
            elif cls in [1, 2]:
                parts[0] = "0"
                new_lines.append(" ".join(parts))

        with open(dst_label_path, "w") as f:
            f.write("\n".join(new_lines) + ("\n" if new_lines else ""))


def CleanUp(dir: str):
    for filename in os.listdir(dir):
        if os.path.isfile(filename):
            if filename.startswith("."):
                continue

            dot_idx = filename.rfind(".")
            ext = filename[dot_idx:] if dot_idx != -1 else "?"

            file_path = dir / filename

            if ext in ALLOWED_IMAGE_EXTS:
                os.remove(file_path)

            elif ext in ALLOWED_LABEL_EXTS:
                os.remove(file_path)

            else:
                if VERBOSE:
                    print(f"File: {filename} does NOT have a valid extension!")


def WriteYAML():
    yaml_content = f"""
train: {input_image_dir / "train"}
val: {input_image_dir / "val"}
nc: 1
names:
0: spot
    """

    create = False
    yaml_path = DATASET_PATH / "spot.yaml"

    if yaml_path.exists():
        with open(yaml_path, "r") as f:
            pre_content = f.read()
            if pre_content.strip() != yaml_content.strip():
                create = True
    if create:
        with open(yaml_path, "w") as f:
            f.write(yaml_content.strip())

        if VERBOSE:
            print("Created spot.yaml")
    else:
        if VERBOSE:
            print("Updated spot.yaml")


def main():
    CreateTrainAndValFolders()
    PlaceRawDataset()
    SplitDataset()
    WriteYAML()


main()
