# Computer Vision (CV)

## Setup

Every command below is ran assuming that you are in the **root folder** (SMART_PARK)

```bash
📁 SMART_PARK
├── 📁 src
│   ├── 📁 backend
│   ├── 📁 cv
│   │   ├── 📁 cars
│   │   ├── 📁 people
│   ├── 📁 notebooks
```

## People Folder

### 1. Get the Dataset

Download the Dataset from [Roboflow](https://universe.roboflow.com/artan-sadiku/top-down-people-mmue8/dataset/2)

1. Dataset Version = v2, 2021-12-10 7:55am, Generated on Dec 10, 2021
2. Find `Popular Download Formats` and click `YOLO26`
3. Click `Download dataset` and then click `continue`
4. Make sure `Image and Annotation Format` is `YOLO26`
5. In `Download Options` switch it to `Download zip to computer` and then click `continue`


### 2. Prepare the Dataset for Model Training

1. Extract the folder `Top down people.v2i.yolo26.zip`
2. Go into the extracted folder
3. Rename the `train` folder inside the extracted folder to `raw`
4. Move the `raw` folder to `SMART_PARK/src/cv/people/data`
5. You can now delete `Top down people.v2i.yolo26.zip` and the extracted folder `Top down people.v2i.yolo26`
6. Run the command below

```bash
python -m src.cv.people.prep
```

### 3. View the Dataset

Run the command below

```bash
python -m src.cv.people.view
```

### 4. Train the Model

Run the command below

```bash
python -m src.cv.people.train
```

### 5. Test the Trained Model

Run the command below

```bash
python -m src.cv.people.test
```

### 6. Detect people top-down using your Camera

Run the command below

```bash
python -m src.cv.people.detect
```

---

## Cars Folder (WIP)

### 1. Get the Dataset

Download the Dataset from [Kaggle](https://www.kaggle.com/datasets/loveffc/parking-space-detection-based-on-top-view) (subject to change)

1. Click the `Download` button
2. In the popup click `Download dataset as zip (28 MB)`
3. Extract the zip and DELETE the `dataset` folder in this repository and REPLACE it with the EXTRACTED FOLDER you just downloaded.
4. MAKE SURE TO RENAME IT TO `dataset`!!!

### 2. View the Dataset

Run the command below

```bash
python -m src.cv.cars.view_dataset
```

### 3. Split the Dataset

You NEED to run this file AT LEAST ONCE before moving on!

Run the command below

```bash
python src.cv.cars.split_dataset
```

### 4. Get the Model

WIP ⏳
