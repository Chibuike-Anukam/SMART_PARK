# Computer Vision (CV)

## Setup

Every command below is ran assuming that you are in the **root folder** (SMART_PARK)

```bash
📁 SMART_PARK
├── 📁 backend
├── 📁 cv
│   ├── 📁 dataset
```

### 1. Get the Dataset

Download the Dataset from [Kaggle](https://www.kaggle.com/datasets/loveffc/parking-space-detection-based-on-top-view) (subject to change)

1. Click the `Download` button
2. In the popup click `Download dataset as zip (28 MB)`
3. Extract the zip and DELETE the `dataset` folder in this repository and REPLACE it with the EXTRACTED FOLDER you just downloaded.
4. MAKE SURE TO RENAME IT TO `dataset`!!!

### 2. View the Dataset

```bash
python ./cv/view_dataset.py
```

### 3. Split the Dataset

You NEED to run this file AT LEAST ONCE before moving on!

```bash
python ./cv/split_dataset.py
```

### 4. Get the Model

WIP ⏳
