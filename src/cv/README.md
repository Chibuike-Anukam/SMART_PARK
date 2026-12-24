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
python -m src.cv.people.visual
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

## Cars Folder

### 1. Get the Dataset

We took frames from a couple YouTube videos of top-down time-elapsed videos of cars entering and leaving a parking lot and used them to train the model

Here are the links to those videos (**download each** and **save** them to a folder called `media` in `src/cv/cars/media`):

- [footage1.mp4](https://www.youtube.com/watch?v=xufmZlIV2I8)
- [footage2.mp4](https://www.youtube.com/watch?v=wULyYq8jwjo)
- [footage3.mp4](https://www.youtube.com/watch?v=Pv8N1PamwPQ)
- [footage4.mp4](https://www.youtube.com/watch?v=FO8IF1Swcv4)

### 2. Prepare the Dataset for Model Training

Run the commands below

```bash
python -m src.cv.cars.prep
python -m src.cv.cars.curate_dataset
python -m src.cv.cars.convert_json_to_txt.py
```

### 3. View the Dataset

Run the command below

```bash
python -m src.cv.cars.visual
```

### 4. Train the Model

Run the command below

```bash
python -m src.cv.cars.train
```

### 5. Test the Trained Model

Run the command below

```bash
python -m src.cv.cars.test
```

### 6. Detect empty and occupied spots using the videos

Run the command below

```bash
python -m src.cv.cars.detect
```
