"""Image measurements used by the vision projects.

Road labels come from a classical rule on dark patches and thin edges.
They are not a trained road-damage detector and they are not an engineering survey.
Dust figures are a visual haze index. They are not PM2.5 or PM10.
Waste and plant pages must not invent a class from these features.
"""

from __future__ import annotations

import numpy as np

DISCLAIMER = (
    "This label comes from a classical image rule (dark compact patches and thin edges). "
    "It was not trained on a labelled road-photo set, so it is not a certified pothole or crack detector."
)
DUST_NOTE = "Visual haze and contrast index computed from the photograph. It is not a PM2.5 or PM10 measurement."


def decode_bgr(file_bytes: bytes):
    import cv2

    raw = np.frombuffer(file_bytes, dtype=np.uint8)
    return cv2.imdecode(raw, cv2.IMREAD_COLOR)


def validate_image(image) -> tuple[bool, str]:
    if image is None:
        return False, "That file could not be read as an image."
    height, width = image.shape[:2]
    if height < 64 or width < 64:
        return False, "Use an image at least 64 pixels on each side."
    if height > 8000 or width > 8000:
        return False, "This image is too large to inspect here. Resize it and try again."
    return True, "Image accepted."


def _gray(image):
    import cv2

    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def road_inspect(image) -> dict:
    import cv2

    gray = cv2.GaussianBlur(_gray(image), (5, 5), 0)
    height, width = gray.shape
    area_img = float(height * width)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    cutoff = float(np.percentile(gray, 18))
    dark = (gray < cutoff).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    pothole_score = 0.0
    for contour in contours:
        area = float(cv2.contourArea(contour))
        if area < 0.001 * area_img or area > 0.3 * area_img:
            continue
        x, y, box_w, box_h = cv2.boundingRect(contour)
        aspect = box_w / max(box_h, 1)
        fill = area / max(box_w * box_h, 1)
        if 0.35 <= aspect <= 2.8 and fill > 0.3:
            pothole_score += area / area_img
    pothole_score = float(min(pothole_score * 10.0, 1.0))

    edges = cv2.Canny(gray, 40, 120)
    long_side = float(max(height, width))
    lines = cv2.HoughLinesP(
        edges,
        1,
        np.pi / 180,
        threshold=30,
        minLineLength=int(0.18 * long_side),
        maxLineGap=12,
    )
    crack_score = 0.0 if lines is None else float(min(len(lines) / 4.0, 1.0))

    if sharpness < 25 and pothole_score < 0.08 and crack_score < 0.08:
        label, severity = "uncertain — image too soft", "none"
        confidence = 0.25
    elif pothole_score < 0.08 and crack_score < 0.08:
        label, severity = "no clear defect", "none"
        confidence = float(max(0.5, 1.0 - max(pothole_score, crack_score)))
    elif pothole_score >= crack_score:
        label = "pothole-like dark patch"
        confidence = float(pothole_score / (pothole_score + crack_score + 1e-6))
        severity = "high" if pothole_score > 0.45 else "moderate" if pothole_score > 0.18 else "low"
    else:
        label = "crack-like linear mark"
        confidence = float(crack_score / (pothole_score + crack_score + 1e-6))
        severity = "high" if crack_score > 0.45 else "moderate" if crack_score > 0.18 else "low"
    priority = {"none": 0, "low": 1, "moderate": 2, "high": 3}[severity]
    return {
        "label": label,
        "confidence": round(confidence, 3),
        "severity": severity,
        "repair_priority": priority,
        "pothole_score": round(pothole_score, 3),
        "crack_score": round(crack_score, 3),
        "sharpness": round(sharpness, 1),
        "method": "classical-cv-rule",
        "disclaimer": DISCLAIMER,
    }


def annotate_road(image):
    """Return the rule result and a copy with the dark patches and long lines drawn on."""
    import cv2

    result = road_inspect(image)
    canvas = image.copy()
    gray = cv2.GaussianBlur(_gray(image), (5, 5), 0)
    cutoff = float(np.percentile(gray, 18))
    dark = (gray < cutoff).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    height, width = gray.shape
    area_img = float(height * width)
    for contour in contours:
        area = float(cv2.contourArea(contour))
        if 0.001 * area_img <= area <= 0.3 * area_img:
            cv2.drawContours(canvas, [contour], -1, (40, 120, 255), 2)
    edges = cv2.Canny(gray, 40, 120)
    long_side = float(max(height, width))
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=30, minLineLength=int(0.18 * long_side), maxLineGap=12)
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            cv2.line(canvas, (x1, y1), (x2, y2), (0, 220, 255), 2)
    return result, canvas


def visual_dust(image) -> dict:
    import cv2

    gray = _gray(image)
    contrast = float(gray.std())
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    saturation = float(hsv[:, :, 1].mean())
    brightness = float(gray.mean())
    haze = (1.0 - min(contrast / 55.0, 1.0)) * 0.55 + (1.0 - min(saturation / 90.0, 1.0)) * 0.25
    haze += 0.2 if brightness > 150 else 0.0
    index = float(np.clip(haze, 0.0, 1.0) * 100.0)
    if index >= 65:
        band = "visually hazy"
    elif index >= 40:
        band = "moderate visual haze"
    else:
        band = "clearer frame"
    return {
        "visual_dust_index": round(index, 1),
        "band": band,
        "contrast": round(contrast, 1),
        "saturation": round(saturation, 1),
        "note": DUST_NOTE,
    }


def annotate_dust(image):
    """Tint pixels that are bright and low-contrast. This is a visual mask, not a PM map."""
    import cv2

    result = visual_dust(image)
    gray = _gray(image).astype("float32")
    blur = cv2.GaussianBlur(gray, (31, 31), 0)
    local = np.abs(gray - blur)
    haze = (gray > 140) & (local < 12)
    canvas = image.copy()
    canvas[haze] = (0.55 * canvas[haze] + np.array([40, 180, 220])).astype("uint8")
    return result, canvas


def appearance_features(image) -> dict:
    import cv2

    gray = _gray(image)
    means = image.mean(axis=(0, 1))
    edges = cv2.Canny(gray, 80, 160)
    return {
        "mean_blue": round(float(means[0]), 1),
        "mean_green": round(float(means[1]), 1),
        "mean_red": round(float(means[2]), 1),
        "contrast": round(float(gray.std()), 1),
        "edge_share": round(float((edges > 0).mean()), 4),
        "sharpness": round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 1),
    }


def ndvi_stats(red: np.ndarray, nir: np.ndarray) -> dict:
    if red.shape != nir.shape:
        raise ValueError("Red and near-infrared arrays must have the same shape.")
    red_f = red.astype(float)
    nir_f = nir.astype(float)
    denom = nir_f + red_f
    ndvi = np.where(denom == 0, np.nan, (nir_f - red_f) / denom)
    valid = ndvi[np.isfinite(ndvi)]
    if valid.size == 0:
        raise ValueError("NDVI could not be calculated from these arrays.")
    return {
        "mean_ndvi": float(np.mean(valid)),
        "min_ndvi": float(np.min(valid)),
        "max_ndvi": float(np.max(valid)),
        "pixels": int(valid.size),
        "source": "uploaded red and near-infrared bands",
    }


def synthetic_road_images() -> dict:
    """Shapes used only to check that the rule fires. They are not road photographs."""
    rng = np.random.default_rng(7)
    base = rng.normal(140, 8, (240, 320)).clip(0, 255).astype(np.uint8)
    pothole = cv2_stack(base)
    cv2_ellipse(pothole)
    crack = cv2_stack(base)
    cv2_lines(crack)
    plain = cv2_stack(base)
    return {"pothole_shape": pothole, "crack_shape": crack, "plain": plain}


def cv2_stack(gray: np.ndarray):
    return np.dstack([gray, gray, gray]).astype(np.uint8)


def cv2_ellipse(image) -> None:
    import cv2

    cv2.ellipse(image, (160, 120), (36, 28), 0, 0, 360, (20, 20, 20), -1)


def cv2_lines(image) -> None:
    import cv2

    cv2.line(image, (10, 30), (310, 210), (15, 15, 15), 4)
    cv2.line(image, (20, 210), (300, 20), (15, 15, 15), 4)
    cv2.line(image, (8, 120), (312, 128), (15, 15, 15), 4)
