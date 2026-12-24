from src.cv.utils import *

RANDOM_SEED = 314159265

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SRC_PATH = PROJECT_ROOT / "src"

BACKEND_PATH = SRC_PATH / "backend"
CV_PATH = SRC_PATH / "cv"
NOTEBOOKS_PATH = SRC_PATH / "notebooks"

CARS_DATASET_PATH = CV_PATH / "cars"
PEOPLE_DATASET_PATH = CV_PATH / "people"

# view_cars_dataset & split_cars_dataset.py
ALLOWED_IMAGE_EXTS = [".jpg", ".png"]
ALLOWED_LABEL_EXTS = [".json", ".txt"]

TRAINING_SIZE = 0.6
VALIDATION_SIZE = 0.2
TESTING_SIZE = 0.2
