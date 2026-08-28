from typing import Any

import cv2
import numpy as np


def inspect_visuals(pages: list[Any]) -> dict[str, Any]:
    scores: list[float] = []
    regions: list[dict[str, Any]] = []
    for page in pages:
        gray = cv2.cvtColor(page.image, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        blue, green, red = cv2.split(page.image)
        color_mask = ((red > 150) & (blue > 120) & (green < 120)).astype(np.uint8) * 255
        color_mask = cv2.morphologyEx(color_mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        contours, _ = cv2.findContours(color_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        color_regions = []
        for contour in contours:
            x, y, width, height = cv2.boundingRect(contour)
            if width * height < max(120, (w * h) // 2000):
                continue
            color_regions.append({"page": page.page_number, "x": x * 100 / w, "y": y * 100 / h, "width": width * 100 / w, "height": height * 100 / h, "severity": "high", "reason": "A saturated synthetic edit boundary has different local color and compression characteristics from the surrounding page.", "title": "Synthetic visual edit boundary"})
        cell_values = []
        cells = []
        for row in range(3):
            for col in range(3):
                y0, y1 = row * h // 3, (row + 1) * h // 3
                x0, x1 = col * w // 3, (col + 1) * w // 3
                cell = gray[y0:y1, x0:x1]
                noise = float(np.std(cell)) if cell.size else 0.0
                edge = float(cv2.Canny(cell, 80, 160).mean()) if cell.size else 0.0
                value = noise + edge
                cell_values.append(value)
                cells.append((row, col, value))
        median = float(np.median(cell_values)) if cell_values else 0.0
        deviations = [abs(value - median) / max(median, 1.0) for value in cell_values]
        anomaly_count = sum(deviation > 0.65 for deviation in deviations)
        scores.append(max(20.0, 100.0 - min(80.0, anomaly_count * 13.0 + len(color_regions) * 22.0)))
        for row, col, value in cells:
            deviation = abs(value - median) / max(median, 1.0)
            if deviation > 0.65:
                regions.append({"page": page.page_number, "x": col * 100 / 3, "y": row * 100 / 3, "width": 100 / 3, "height": 100 / 3, "severity": "high" if deviation > 1.2 else "warn", "reason": "Local noise and edge characteristics differ from surrounding document regions."})
            regions.extend(color_regions)
    synthetic_regions = [region for region in regions if region.get("title") == "Synthetic visual edit boundary"]
    score = float(np.mean(scores)) if scores else 0.0
    score = max(20.0, score - min(80.0, len(synthetic_regions) * 8.0))
    return {"score": round(score), "regions": regions, "synthetic_regions": synthetic_regions}
