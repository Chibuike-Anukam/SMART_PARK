## Image Stitcher Folder

Stitches overlapping images into one with Python and OpenCV.

## Which pipeline to use

| Your images | Run |
| --- | --- |
| Differ only by a shift (screenshots, crops) | `point_picker`, then `stitcher` |
| Taken by rotating a camera | `full_stitcher` |
| Have fisheye distortion | `de-fisher`, then (`full_stitcher`) OR (`point_picker` and `stitcher`) |

## Requirements

- Python 3.10+
- `pip install numpy opencv-python` (OpenCV 4.4 or newer; tested on 5.0)
- `src/cv/utils`, which provides `cv`, `np`, `json`, `Path` and `argparse`

Run all commands from the repository root. Folders and files named below are inside `src/cv/image_stitcher/`.

## Shift-only stitching

Put two or more overlapping images in `photos/` (any names), then run:

```bash
python -m src.cv.image_stitcher.point_picker
python -m src.cv.image_stitcher.stitcher
```

`point_picker` matches SIFT features and writes `points.json`. `stitcher` slides the images into place without rotating, scaling or warping them, and writes `output/stitched.png`. Every image must overlap at least one other, so that they all connect.

By default, every image in `photos/` is used, except ones named `og`, `stitched` or `full_stitched`. To choose specific files, give their names:

```bash
python -m src.cv.image_stitcher.point_picker 1.png 2.png 3.png
```

If automatic matching fails, pick points yourself:

```bash
python -m src.cv.image_stitcher.point_picker --manual
```

Images are handled in neighbouring pairs, in the order given (sorted by name by default), so number them in overlap order. For each pair, click features in the first image and press `Q`, then click the same features in the same order in the second and press `Q`.

Add `--no-show` to `stitcher` to skip the preview window.

## Panorama stitching

Put the photos in `photos/`, then run:

```bash
python -m src.cv.image_stitcher.full_stitcher
```

This uses OpenCV's `Stitcher`, so it does not need `points.json`. The result is saved as `output/full_stitched.png`.

| Option | Effect |
| --- | --- |
| `--dir NAME` | Input folder (default: `photos`) |
| `--defished` | Use `defished/` |
| `--no-crop` | Keep the black borders left by warping |
| `--no-show` | Skip the preview window |

## Removing fisheye distortion

Only do this for images that are visibly distorted, such as those from a GoPro or an uncorrected ultra-wide lens.

### 1. Calibrate (once per camera and lens)

Take 10 to 20 photos of a printed checkerboard at varied angles and positions, including near the frame edges. Put them in `calib/` and run:

```bash
python -m src.cv.image_stitcher.de-fisher --calibrate --board 9x6
```

`--board` counts **inner** corners, not squares. All calibration photos must be the same size, and the board must be detected in at least 6. This writes `calibration.json`. A reprojection error under 1 px is good.

### 2. Undistort

Put your photos in `photos/` and run:

```bash
python -m src.cv.image_stitcher.de-fisher
```

Corrected PNG files are saved to `defished/`. When using a calibration file, the photos must have the same aspect ratio and orientation as the calibration photos.

Then stitch the corrected images, using whichever pipeline fits:

```bash
python -m src.cv.image_stitcher.full_stitcher --defished
```

```bash
python -m src.cv.image_stitcher.point_picker --defished
python -m src.cv.image_stitcher.stitcher
```

| Option | Effect |
| --- | --- |
| `--balance 0..1` | `0` (default) crops to valid pixels; higher keeps more view, with black edges |
| `--fov DEGREES` | Skip calibration and guess from the diagonal field of view (approximate) |

## Folders

| Path | Contents |
| --- | --- |
| `photos/` | Your input images |
| `defished/` | Corrected images from `de-fisher` |
| `calib/` | Checkerboard photos |
| `output/` | Final stitched images |
| `points.json` | Matches written by `point_picker` |

## Files

| File | Purpose |
| --- | --- |
| `point_picker.py` | Finds matching points between images |
| `stitcher.py` | Shift-only stitching |
| `full_stitcher.py` | Panorama stitching |
| `de-fisher.py` | Camera calibration and fisheye correction |

## Troubleshooting

- **Old photos show up in a result:** `photos/` and `defished/` are not cleared between runs, so empty them before starting a new set.
- **No overlap found:** check that the images share textured detail and differ only by a shift. Otherwise use `full_stitcher`.
- **Panorama stitching fails:** take photos with more overlap (about 30 to 50%), rotating the camera from one spot.
