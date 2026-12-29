"""Remove fisheye distortion (OpenCV's version of MATLAB's undistortFisheyeImage).

1. Calibrate once per camera and lens, from 10+ checkerboard photos in calib/:
     python -m src.cv.image_stitcher.de-fisher --calibrate --board 9x6
2. Undistort photos from photos/ into defished/:
     python -m src.cv.image_stitcher.de-fisher
No checkerboard? Guess the lens's diagonal field of view instead (approximate):
     python -m src.cv.image_stitcher.de-fisher --fov 150
"""

from src.cv.utils import *

ROOT = Path("src/cv/image_stitcher")
CALIB_DIR = ROOT / "calib"
CALIB_FILE = ROOT / "calibration.json"
INPUT_DIR = ROOT / "photos"
OUTPUT_DIR = ROOT / "defished"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def list_images(folder: Path) -> list[Path]:
    if not folder.is_dir():
        raise SystemExit(f"Folder not found: {folder}")
    paths = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTENSIONS)
    if not paths:
        raise SystemExit(f"No images in {folder}")
    return paths


def calibrate(cols: int, rows: int) -> None:
    """Fit K (focal length, centre) and D (4 distortion terms) to checkerboards."""
    grid = np.zeros((1, cols * rows, 3), np.float64)
    grid[0, :, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2)

    object_points, image_points, size = [], [], None
    for path in list_images(CALIB_DIR):
        gray = cv.imread(str(path), cv.IMREAD_GRAYSCALE)
        if size is None:
            size = gray.shape[::-1]
        if gray.shape[::-1] != size:
            raise SystemExit(f"{path.name}: all calibration photos must be {size}")
        found, corners = cv.findChessboardCornersSB(gray, (cols, rows))
        print(f"{path.name}: {'ok' if found else 'board not found'}")
        if found:
            object_points.append(grid)
            image_points.append(corners.reshape(1, -1, 2).astype(np.float64))

    if len(image_points) < 6:
        raise SystemExit(
            "Need the board detected in at least 6 photos (10-20 is better)"
        )

    K, D = np.zeros((3, 3)), np.zeros((4, 1))
    # OpenCV 4 keeps these flags under cv.fisheye, OpenCV 5 under cv
    flags = 0
    for name in ("CALIB_RECOMPUTE_EXTRINSIC", "CALIB_FIX_SKEW"):
        flags |= getattr(cv.fisheye, name, None) or getattr(cv, name)
    criteria = (cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_MAX_ITER, 100, 1e-6)
    error = cv.fisheye.calibrate(
        object_points, image_points, size, K, D, flags=flags, criteria=criteria
    )[0]

    CALIB_FILE.write_text(
        json.dumps(
            {"size": list(size), "K": K.tolist(), "D": D.ravel().tolist()}, indent=2
        )
    )
    print(f"Reprojection error: {error:.3f} px (under 1 is good)")
    print(f"Saved {CALIB_FILE}")


def camera_for(width: int, height: int, fov: float | None):
    if fov:
        # Equidistant model (r = f * theta) with no extra distortion terms
        focal = (np.hypot(width, height) / 2) / np.radians(fov / 2)
        K = np.array([[focal, 0, width / 2], [0, focal, height / 2], [0, 0, 1.0]])
        return K, np.zeros((4, 1))

    if not CALIB_FILE.exists():
        raise SystemExit("No calibration.json: run --calibrate first, or pass --fov")
    data = json.loads(CALIB_FILE.read_text())
    calib_w, calib_h = data["size"]
    if abs(width / height - calib_w / calib_h) > 0.01:
        raise SystemExit("Photo aspect ratio or orientation differs from calibration")
    K = np.array(data["K"])
    K[:2] *= width / calib_w  # same camera at a different resolution
    return K, np.array(data["D"]).reshape(4, 1)


def undistort(img, K, D, balance: float):
    """balance 0 crops to valid pixels; 1 keeps more view, with black edges."""
    size = (img.shape[1], img.shape[0])
    new_K = cv.fisheye.estimateNewCameraMatrixForUndistortRectify(
        K, D, size, np.eye(3), balance=balance
    )
    map_x, map_y = cv.fisheye.initUndistortRectifyMap(
        K, D, np.eye(3), new_K, size, cv.CV_16SC2
    )
    return cv.remap(img, map_x, map_y, cv.INTER_LINEAR)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--board", default="9x6", help="INNER corners, e.g. 9x6")
    parser.add_argument("--fov", type=float, help="diagonal degrees, skips calibration")
    parser.add_argument("--balance", type=float, default=0.0)
    args = parser.parse_args()

    if args.calibrate:
        calibrate(*map(int, args.board.lower().split("x")))
        return

    paths = list_images(INPUT_DIR)
    OUTPUT_DIR.mkdir(exist_ok=True)
    if len({p.stem.lower() for p in paths}) < len(paths):
        raise SystemExit("Two photos share a name (e.g. a.jpg and a.png): rename one")
    for path in paths:
        img = cv.imread(str(path))
        K, D = camera_for(img.shape[1], img.shape[0], args.fov)
        out = OUTPUT_DIR / f"{path.stem}.png"
        cv.imwrite(str(out), undistort(img, K, D, args.balance))
        print(f"{path.name} -> {out}")


if __name__ == "__main__":
    main()
