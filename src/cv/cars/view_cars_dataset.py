from src.cv.utils import *
from src.cv.constants import DATASET_PATH

AMOUNT = 5

SORT_TYPES = ["numerically", "alphabetically"]
CHOSEN_SORT_TYPE = "numerically"

VERBOSE = False  # True = Print Output
DEBUGGING = False
SHOW_IMAGES = False


def GetImageIds() -> list:
    imageid = list()
    for dirname, _, filenames in os.walk(DATASET_PATH):
        for filename in filenames:
            if DEBUGGING:
                print(os.path.join(dirname, filename))

            if filename.startswith("."):
                continue

            dot_idx = filename.rfind(".")
            stem = filename[:dot_idx] if dot_idx != -1 else filename

            if stem and stem not in imageid:
                imageid.append(stem)

    if CHOSEN_SORT_TYPE == SORT_TYPES[0]:
        # Sort numerically if IDs are integers; fall back to string sort if non-numeric
        imageid.sort(key=lambda x: (0, int(x)) if x.isdigit() else (1, x))
    else:
        # Sort alphabetically otherwise
        imageid.sort(key=lambda x: (1, x))

    return imageid


def ShowImages(imageid: list):
    if DEBUGGING:
        print(imageid + "\n")

    if VERBOSE:
        print(f"There are {len(imageid)} images in the dataset.")

        if SHOW_IMAGES:
            print(f"Showing the first {AMOUNT}:")
        else:
            print(f"Printing the first {AMOUNT}:")

    for i, id in enumerate(imageid):
        if len(id) and i < AMOUNT:
            if DEBUGGING:
                print(id)

            if SHOW_IMAGES:
                image = Image.open(DATASET_PATH / (id + ".jpg"))
                fig, ax = plt.subplots()
                ax.imshow(image)

                with open(DATASET_PATH / (id + ".json"), "r") as jsonfile:
                    annotations = json.load(jsonfile)
                    for label in annotations["labels"]:
                        x1, y1, width, height, status = (
                            label["x1"],
                            label["y1"],
                            label["x2"] - label["x1"],
                            label["y2"] - label["y1"],
                            label["name"],
                        )
                        if status == "Occupied":
                            rect = patches.Rectangle(
                                (x1, y1),
                                width,
                                height,
                                linewidth=2,
                                edgecolor="r",
                                facecolor="none",
                            )
                        else:
                            rect = patches.Rectangle(
                                (x1, y1),
                                width,
                                height,
                                linewidth=2,
                                edgecolor="b",
                                facecolor="none",
                            )
                        ax.add_patch(rect)
                    jsonfile.close()
                plt.show()
            else:
                if VERBOSE:
                    print(f"ID: {id} @ {DATASET_PATH / (id + ".jpg")}")


def main():
    ShowImages(GetImageIds())


main()
