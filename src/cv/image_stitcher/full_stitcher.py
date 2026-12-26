"""Panorama stitcher for photos taken by rotating a camera.

OpenCV's Stitcher finds features, estimates the camera rotations (homographies),
warps, evens out exposure and blends. It does not need points.json.

    python -m src.cv.image_stitcher.full_stitcher # uses photos/
    python -m src.cv.image_stitcher.full_stitcher --defished # uses defished/
    python -m src.cv.image_stitcher.full_stitcher --dir photos
"""

from src.cv.utils import *

ROOT = Path("src/cv/image_stitcher")
OUTPUT_PATH = ROOT / "output/full_stitched.png"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
ERRORS = {
    cv.Stitcher_ERR_NEED_MORE_IMGS: "not enough matching images (need more overlap or texture)",
    cv.Stitcher_ERR_HOMOGRAPHY_EST_FAIL: "could not estimate a homography",
    cv.Stitcher_ERR_CAMERA_PARAMS_ADJUST_FAIL: "could not solve the camera rotations",
}


def crop_black(img):
    """Trim the worst edge repeatedly until no black border remains."""
    empty = img.max(axis=2) == 0
    top, bottom, left, right = 0, img.shape[0], 0, img.shape[1]
    while bottom - top > 1 and right - left > 1:
        view = empty[top:bottom, left:right]
        edges = [view[0].mean(), view[-1].mean(), view[:, 0].mean(), view[:, -1].mean()]
        worst = int(np.argmax(edges))
        if edges[worst] == 0:
            break
        top += worst == 0
        bottom -= worst == 1
        left += worst == 2
        right -= worst == 3
    return img[top:bottom, left:right]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--dir", dest="directory", default="photos", help="folder inside image_stitcher"
    )
    source.add_argument(
        "--defished",
        action="store_const",
        const="defished",
        dest="directory",
        help="use the defished folder inside image_stitcher",
    )
    parser.add_argument("--no-crop", action="store_true")
    parser.add_argument("--no-show", action="store_true")
    args = parser.parse_args()

    folder = ROOT / args.directory
    paths = sorted(
        p
        for p in folder.glob("*")
        if p.suffix.lower() in EXTENSIONS
        and p.stem.lower() not in {"og", "stitched", "full_stitched"}
    )
    if len(paths) < 2:
        raise SystemExit(f"Need at least 2 images in {folder}")

    images = [cv.imread(str(p)) for p in paths]
    stitcher = cv.Stitcher_create(cv.Stitcher_PANORAMA)
    status, result = stitcher.stitch(images)
    if status != cv.Stitcher_OK:
        raise SystemExit(f"Stitching failed: {ERRORS.get(status, status)}")

    used = {int(i) for i in np.ravel(stitcher.component())}
    skipped = [p.name for i, p in enumerate(paths) if i not in used]
    if skipped:
        print(
            f"Warning: only {len(used)} of {len(images)} images could be joined. "
            f"Left out: {', '.join(skipped)}"
        )
    if not args.no_crop:
        result = crop_black(result)

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    cv.imwrite(str(OUTPUT_PATH), result)
    print(f"Saved {OUTPUT_PATH} ({result.shape[1]}x{result.shape[0]})")

    if not args.no_show:
        scale = min(1.0, 1280 / result.shape[1])
        cv.imshow("Panorama", cv.resize(result, None, fx=scale, fy=scale))
        cv.waitKey(0)
        cv.destroyAllWindows()


if __name__ == "__main__":
    main()
