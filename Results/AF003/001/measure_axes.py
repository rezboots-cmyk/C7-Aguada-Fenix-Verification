"""Independent robust line fits to the white axes drawn on AF003/map.jpg."""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
IMAGE = HERE.parents[2] / "AF003" / "map.jpg"
OUT = HERE / "independent_axis_measurements.csv"

# Pixel regions isolate each drawn axis while excluding the map's north arrow,
# scale bar, and unrelated white cartographic labels.
REGIONS = {
    "north_south_axis": (1900, 0, 2700, 2250),
    "east_west_axis": (250, 1150, 2900, 2050),
}
THRESHOLDS = (215, 230, 245)
SEEDS = (301, 811, 1729)
CROP_FRACTIONS = (0.0, 0.05, 0.10)


def mask_points(rgb: np.ndarray, region: tuple[int, int, int, int], threshold: int) -> np.ndarray:
    x0, y0, x1, y1 = region
    crop = rgb[y0:y1, x0:x1]
    mask = np.all(crop >= threshold, axis=2) & (
        crop.max(axis=2).astype(np.int16) - crop.min(axis=2).astype(np.int16) <= 24
    )
    ys, xs = np.nonzero(mask)
    return np.column_stack((xs + x0, ys + y0)).astype(np.float64)


def robust_fit(
    points: np.ndarray,
    axis: str,
    seed: int,
    tolerance: float = 1.75,
) -> tuple[np.ndarray, np.ndarray, float]:
    rng = np.random.default_rng(seed)
    candidates = points
    if len(candidates) > 12000:
        candidates = candidates[rng.choice(len(candidates), 12000, replace=False)]

    best = np.zeros(len(candidates), dtype=bool)
    for _ in range(1800):
        i, j = rng.integers(0, len(candidates), size=2)
        delta = candidates[j] - candidates[i]
        length = np.linalg.norm(delta)
        if length < 100:
            continue
        direction = delta / length
        if axis == "north_south_axis" and abs(direction[1]) < abs(direction[0]) * 1.4:
            continue
        if axis == "east_west_axis" and abs(direction[0]) < abs(direction[1]) * 1.4:
            continue
        normal = np.array([-direction[1], direction[0]])
        distances = np.abs((candidates - candidates[i]) @ normal)
        inliers = distances <= tolerance
        projection = (candidates - candidates[i]) @ direction
        if inliers.sum() > best.sum() and np.ptp(projection[inliers]) > 500:
            best = inliers

    if best.sum() < 100:
        raise RuntimeError(f"Insufficient line pixels for {axis}")

    subset = candidates[best]
    center = subset.mean(axis=0)
    _, _, vectors = np.linalg.svd(subset - center, full_matrices=False)
    direction = vectors[0]
    if axis == "north_south_axis" and direction[1] < 0:
        direction = -direction
    if axis == "east_west_axis" and direction[0] < 0:
        direction = -direction

    residual = np.abs((points - center) @ np.array([-direction[1], direction[0]]))
    final = points[residual <= tolerance]
    center = final.mean(axis=0)
    _, _, vectors = np.linalg.svd(final - center, full_matrices=False)
    direction = vectors[0]
    if axis == "north_south_axis" and direction[1] < 0:
        direction = -direction
    if axis == "east_west_axis" and direction[0] < 0:
        direction = -direction

    projections = (final - center) @ direction
    low, high = np.quantile(projections, [0.02, 0.98])
    endpoints = np.array([center + low * direction, center + high * direction])
    angle_from_x = float(np.degrees(np.arctan2(direction[1], direction[0])))
    return endpoints, direction, angle_from_x


def hough_fit(
    points: np.ndarray,
    axis: str,
    region: tuple[int, int, int, int],
) -> tuple[np.ndarray, np.ndarray, float, int]:
    x0, y0, _, _ = region
    sample = points
    if len(sample) > 60000:
        sample = sample[:: max(1, len(sample) // 60000)]
    local = sample - np.array([x0, y0])

    angle_range = (80.0, 120.0) if axis == "north_south_axis" else (0.0, 25.0)
    best_score = -1
    best_angle = 0.0
    best_rho = 0.0
    for angle in np.arange(angle_range[0], angle_range[1] + 0.001, 0.05):
        radians = np.deg2rad(angle)
        rho = -np.sin(radians) * local[:, 0] + np.cos(radians) * local[:, 1]
        bins = np.floor(rho / 2.5).astype(np.int32)
        counts = np.bincount(bins - bins.min())
        index = int(np.argmax(counts))
        if counts[index] > best_score:
            best_score = int(counts[index])
            best_angle = float(angle)
            best_rho = float((index + bins.min() + 0.5) * 2.5)

    radians = np.deg2rad(best_angle)
    normal = np.array([-np.sin(radians), np.cos(radians)])
    residual = np.abs(local @ normal - best_rho)
    inliers = sample[residual <= 3.0]
    center = inliers.mean(axis=0)
    _, _, vectors = np.linalg.svd(inliers - center, full_matrices=False)
    direction = vectors[0]
    if axis == "north_south_axis" and direction[1] < 0:
        direction = -direction
    if axis == "east_west_axis" and direction[0] < 0:
        direction = -direction
    projections = (inliers - center) @ direction
    low, high = np.quantile(projections, [0.02, 0.98])
    endpoints = np.array([center + low * direction, center + high * direction])
    image_angle = float(np.degrees(np.arctan2(direction[1], direction[0])))
    return endpoints, direction, image_angle, len(inliers)


def main() -> None:
    data = IMAGE.read_bytes()
    rgb = np.asarray(Image.open(IMAGE).convert("RGB"))
    rows = []

    for axis, region in REGIONS.items():
        for threshold in THRESHOLDS:
            for crop_fraction in CROP_FRACTIONS:
                x0, y0, x1, y1 = region
                if axis == "north_south_axis":
                    margin = int((y1 - y0) * crop_fraction)
                    crop_region = (x0, y0 + margin, x1, y1 - margin)
                else:
                    margin = int((x1 - x0) * crop_fraction)
                    crop_region = (x0 + margin, y0, x1 - margin, y1)
                points = mask_points(rgb, crop_region, threshold)
                endpoints, vector, image_angle, n_inliers = hough_fit(points, axis, crop_region)
                rows.append(
                    {
                        "axis": axis,
                        "method": "Hough+TLS",
                        "region_xyxy": ",".join(map(str, crop_region)),
                        "crop_fraction": crop_fraction,
                        "rgb_threshold": threshold,
                        "seed": "",
                        "n_mask_pixels": len(points),
                        "n_line_inliers": n_inliers,
                        "x0_px": endpoints[0, 0],
                        "y0_px": endpoints[0, 1],
                        "x1_px": endpoints[1, 0],
                        "y1_px": endpoints[1, 1],
                        "image_angle_from_x_deg": image_angle,
                        "image_vector_dx": vector[0],
                        "image_vector_dy": vector[1],
                    }
                )
                if crop_fraction != 0.0:
                    continue
                points = mask_points(rgb, region, threshold)
                for seed in SEEDS:
                    endpoints, vector, image_angle = robust_fit(points, axis, seed)
                    rows.append(
                        {
                            "axis": axis,
                            "method": "RANSAC+TLS",
                            "region_xyxy": ",".join(map(str, region)),
                            "crop_fraction": crop_fraction,
                            "rgb_threshold": threshold,
                            "seed": seed,
                            "n_mask_pixels": len(points),
                            "n_line_inliers": "",
                            "x0_px": endpoints[0, 0],
                            "y0_px": endpoints[0, 1],
                            "x1_px": endpoints[1, 0],
                            "y1_px": endpoints[1, 1],
                            "image_angle_from_x_deg": image_angle,
                            "image_vector_dx": vector[0],
                            "image_vector_dy": vector[1],
                        }
                    )

    keys = rows[0].keys()
    with OUT.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)

    print("image_size_px", Image.open(IMAGE).size)
    print("image_sha256", hashlib.sha256(data).hexdigest())
    print("measurement_rows", len(rows))
    for row in rows:
        print(
            row["axis"],
            row["rgb_threshold"],
            row["seed"],
            f'({row["x0_px"]:.2f},{row["y0_px"]:.2f})',
            f'({row["x1_px"]:.2f},{row["y1_px"]:.2f})',
            f'{row["image_angle_from_x_deg"]:.4f}',
        )


if __name__ == "__main__":
    main()
