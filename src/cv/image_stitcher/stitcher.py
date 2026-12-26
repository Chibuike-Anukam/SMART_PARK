"""Stitch images by shifting them only (no rotation, scaling or warping)."""

from src.cv.utils import *

ROOT = Path("src/cv/image_stitcher")
POINTS_PATH = ROOT / "points.json"
OUTPUT_PATH = ROOT / "output/stitched.png"


def estimate_shift(pts_a, pts_b, tolerance: float = 3.0):
    """Return the (dx, dy) placing image b in image a, plus the agreeing points."""
    offsets = np.float32(pts_a) - np.float32(pts_b)
    close = np.linalg.norm(offsets[:, None] - offsets[None], axis=2) <= tolerance
    inliers = close[close.sum(axis=1).argmax()]
    return np.median(offsets[inliers], axis=0), inliers


def refine_shift(a, b, dx: int, dy: int, radius: int = 20) -> tuple[int, int]:
    """Snap a rough shift to the best pixel alignment within +/- radius."""
    # Region of b that overlaps a, inset so it can slide by `radius`
    x0, y0 = max(0, radius - dx), max(0, radius - dy)
    x1 = min(b.shape[1], a.shape[1] - dx - radius)
    y1 = min(b.shape[0], a.shape[0] - dy - radius)
    if x1 - x0 < 16 or y1 - y0 < 16:
        return dx, dy  # overlap too small to refine

    template = b[y0:y1, x0:x1]
    search = a[y0 + dy - radius : y1 + dy + radius, x0 + dx - radius : x1 + dx + radius]
    scores = cv.matchTemplate(search, template, cv.TM_SQDIFF)
    _, _, best, _ = cv.minMaxLoc(scores)
    return dx + best[0] - radius, dy + best[1] - radius


def find_positions(names, images, pairs) -> dict[str, tuple[int, int]]:
    """Chain pairwise shifts into one top-left position per image."""
    links = []
    for pair in pairs:
        a, b = pair["a"], pair["b"]
        if pair.get("manual"):
            # Clicks are imprecise, so take the median; refinement fixes the rest
            shift = np.median(
                np.float32(pair["a_points"]) - np.float32(pair["b_points"]), axis=0
            )
        else:
            shift, _ = estimate_shift(pair["a_points"], pair["b_points"])
        dx, dy = (int(v) for v in np.rint(shift))
        dx, dy = refine_shift(images[a], images[b], dx, dy)
        print(f"{b} sits at ({dx}, {dy}) relative to {a}")
        links.append((len(pair["a_points"]), a, b, dx, dy))

    links.sort(reverse=True)  # trust the pairs with the most matches first
    positions = {names[0]: (0, 0)}
    while len(positions) < len(names):
        for _, a, b, dx, dy in links:
            if a in positions and b not in positions:
                positions[b] = (positions[a][0] + dx, positions[a][1] + dy)
                break
            if b in positions and a not in positions:
                positions[a] = (positions[b][0] - dx, positions[b][1] - dy)
                break
        else:
            missing = [n for n in names if n not in positions]
            raise RuntimeError(f"No overlap connects these images: {missing}")
    return positions


def stitch(images, positions):
    min_x = min(x for x, _ in positions.values())
    min_y = min(y for _, y in positions.values())
    width = max(positions[n][0] + img.shape[1] for n, img in images.items()) - min_x
    height = max(positions[n][1] + img.shape[0] for n, img in images.items()) - min_y

    color_sum = np.zeros((height, width, 3), np.float32)
    weight_sum = np.zeros((height, width, 1), np.float32)

    for name, img in images.items():
        x, y = positions[name][0] - min_x, positions[name][1] - min_y
        h, w = img.shape[:2]
        # Feathered weights: strongest at the centre, fading toward the edges
        wy = np.minimum(np.arange(1, h + 1), np.arange(h, 0, -1))
        wx = np.minimum(np.arange(1, w + 1), np.arange(w, 0, -1))
        weight = np.minimum.outer(wy, wx).astype(np.float32)[..., None]
        color_sum[y : y + h, x : x + w] += img * weight
        weight_sum[y : y + h, x : x + w] += weight

    return np.rint(color_sum / np.maximum(weight_sum, 1)).astype(np.uint8)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-show", action="store_true", help="skip the preview window"
    )
    args = parser.parse_args()

    data = json.loads(POINTS_PATH.read_text(encoding="utf-8"))
    image_path = ROOT / data.get("folder", "photos")
    images = {}
    for name in data["images"]:
        images[name] = cv.imread(str(image_path / name))
        if images[name] is None:
            raise FileNotFoundError(f"Could not load image: {image_path / name}")

    result = stitch(images, find_positions(data["images"], images, data["pairs"]))
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    cv.imwrite(str(OUTPUT_PATH), result)
    print(f"Saved {OUTPUT_PATH}")

    if not args.no_show:
        scale = min(1.0, 1280 / result.shape[1])
        cv.imshow("Final stitched", cv.resize(result, None, fx=scale, fy=scale))
        cv.waitKey(0)
        cv.destroyAllWindows()


if __name__ == "__main__":
    main()
