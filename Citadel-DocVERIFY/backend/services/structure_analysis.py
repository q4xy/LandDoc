from typing import Any

import numpy as np


def inspect_structure(pages: list[Any], ocr: dict[str, Any]) -> dict[str, Any]:
    dimensions = np.array([[page.width, page.height] for page in pages], dtype=float)
    consistency = 100.0
    if len(dimensions) > 1:
        ratios = dimensions[:, 0] / np.maximum(dimensions[:, 1], 1)
        consistency -= min(45.0, float(np.std(ratios) * 100))
    score = round(max(40.0, consistency))
    notes = [] if score >= 75 else ["Page dimensions or placement patterns are inconsistent."]
    return {"score": score, "notes": notes}
