from utils import *

random.seed(17)

input_image_dir = "/kaggle/input/cars-brazil/data/images"
input_label_dir = "/kaggle/input/cars-brazil/data/labels"

working_dir = Path("/kaggle/working/brazil")

working_image_dir = working_dir / "images"
working_label_dir = working_dir / "labels"

for folder in ["train", "val"]:
    (working_image_dir / folder).mkdir(parents=True, exist_ok=True)
    (working_label_dir / folder).mkdir(parents=True, exist_ok=True)

all_images = sorted([f for f in os.listdir(input_image_dir) if f.endswith(".jpg")])
random.shuffle(all_images)

split_idx = int(len(all_images) * 0.8)
train_images = all_images[:split_idx]
val_images = all_images[split_idx:]


def remap_and_copy(image_list, src_img_dir, src_label_dir, dst_img_dir, dst_label_dir):
    for img_name in image_list:

        shutil.copy(os.path.join(src_img_dir, img_name), dst_img_dir / img_name)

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


remap_and_copy(
    train_images,
    input_image_dir,
    input_label_dir,
    working_image_dir / "train",
    working_label_dir / "train",
)
remap_and_copy(
    val_images,
    input_image_dir,
    input_label_dir,
    working_image_dir / "val",
    working_label_dir / "val",
)

yaml_content = f"""
train: {working_image_dir / 'train'}
val: {working_image_dir / 'val'}
nc: 1
names:
  0: spot
"""

with open(working_dir / "spot.yaml", "w") as f:
    f.write(yaml_content.strip())

print("✓ images and remapped labels copied to /kaggle/working")
print("✓ spot.yaml created")
