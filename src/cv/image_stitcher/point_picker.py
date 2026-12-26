"""Find matching points between overlapping images and save them to points.json.

Automatic:  python -m src.cv.image_stitcher.point_picker
Manual:     python -m src.cv.image_stitcher.point_picker --manual
Pick files: add names, e.g. ... point_picker 1.png 2.png 3.png
De-fished:  python -m src.cv.image_stitcher.point_picker --defished
"""

from itertools import combinations

from src.cv.utils import *
from src.cv.image_stitcher.stitcher import estimate_shift

ROOT = Path("src/cv/image_stitcher")
OUTPUT_PATH = ROOT / "points.json"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
IGNORE = {
    "og",
    "stitched",
    "full_stitched",
}  # reference and output images, never inputs

DISPLAY_SCALE = 0.4
MIN_MATCHES = 10  # agreeing matches needed to treat two images as overlapping
MAX_SAVED = 50


def natural_key(path: Path) -> list:
    """Sort 2.png before 10.png."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", path.name.lower())]


def auto_points(features_a, features_b) -> tuple[list, list]:
    (kp_a, des_a), (kp_b, des_b) = features_a, features_b
    if des_a is None or des_b is None or len(des_a) < 2 or len(des_b) < 2:
        return [], []

    # Lowe's ratio test: keep matches clearly better than the runner-up
    matches = cv.BFMatcher(cv.NORM_L2).knnMatch(des_a, des_b, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    good = sorted(good, key=lambda m: m.distance)[:1000]
    if len(good) < MIN_MATCHES:
        return [], []

    pts_a = np.float32([kp_a[m.queryIdx].pt for m in good])
    pts_b = np.float32([kp_b[m.trainIdx].pt for m in good])

    # Keep only the matches that agree on the same shift
    _, inliers = estimate_shift(pts_a, pts_b)
    if inliers.sum() < MIN_MATCHES:
        return [], []

    keep = np.flatnonzero(inliers)[:MAX_SAVED]
    return pts_a[keep].round(2).tolist(), pts_b[keep].round(2).tolist()


def click_points(path: Path, hint: str) -> list[list[int]]:
    img = cv.imread(str(path))
    display = cv.resize(img, None, fx=DISPLAY_SCALE, fy=DISPLAY_SCALE)
    points: list[list[int]] = []
    window = "Pick Markers"

    def click(event, x, y, flags, param) -> None:
        if event != cv.EVENT_LBUTTONDOWN:
            return
        points.append([int(x / DISPLAY_SCALE), int(y / DISPLAY_SCALE)])
        cv.circle(display, (x, y), 8, (0, 255, 0), -1)
        cv.putText(
            display,
            str(len(points)),
            (x, y),
            cv.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        print(f"Point {len(points)}: {tuple(points[-1])}")

    cv.namedWindow(window)
    cv.setMouseCallback(window, click)
    print(f"[{path.name}] {hint} Press Q when done.")
    while True:
        cv.imshow(window, display)
        if cv.waitKey(20) & 0xFF in (ord("q"), ord("Q")):
            break
    cv.destroyAllWindows()
    return points


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="*", help="file names inside the image folder")
    parser.add_argument("--manual", action="store_true", help="click points yourself")
    parser.add_argument(
        "--defished", action="store_true", help="read defished/ instead of photos/"
    )
    args = parser.parse_args()

    folder = "defished" if args.defished else "photos"
    image_path = ROOT / folder
    if not image_path.is_dir():
        raise SystemExit(f"Folder not found: {image_path}")

    if args.images:
        paths = [image_path / name for name in args.images]
    else:
        paths = sorted(
            (
                p
                for p in image_path.iterdir()
                if p.suffix.lower() in EXTENSIONS and p.stem.lower() not in IGNORE
            ),
            key=natural_key,
        )
    if len(paths) < 2:
        raise SystemExit(f"Need at least 2 images, found {len(paths)}")

    images = {}
    for path in paths:
        images[path.name] = cv.imread(str(path), cv.IMREAD_GRAYSCALE)
        if images[path.name] is None:
            raise FileNotFoundError(f"Could not read image: {path}")

    pairs = []
    if args.manual:
        # Neighbouring images in the order given (or sorted by name)
        for a, b in zip(paths, paths[1:]):
            pts_a = click_points(a, f"Click features also visible in {b.name}.")
            pts_b = click_points(b, f"Click the SAME {len(pts_a)} features, in order.")
            if not pts_a or len(pts_a) != len(pts_b):
                raise SystemExit("Point counts must match and be at least 1")
            pairs.append(
                {
                    "a": a.name,
                    "b": b.name,
                    "manual": True,
                    "a_points": pts_a,
                    "b_points": pts_b,
                }
            )
    else:
        sift = cv.SIFT_create()
        features = {n: sift.detectAndCompute(img, None) for n, img in images.items()}
        # Try every pair, so file order does not matter
        for a, b in combinations(images, 2):
            pts_a, pts_b = auto_points(features[a], features[b])
            if pts_a:
                print(f"{a} <-> {b}: {len(pts_a)} matching points")
                pairs.append(
                    {
                        "a": a,
                        "b": b,
                        "manual": False,
                        "a_points": pts_a,
                        "b_points": pts_b,
                    }
                )

    if not pairs:
        raise SystemExit("No overlap found. Try --manual.")

    data = {"folder": folder, "images": list(images), "pairs": pairs}
    OUTPUT_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Saved points to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
