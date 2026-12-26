## Cars Folder

Every command below is ran assuming that you are in the **root folder** (SMART_PARK)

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
