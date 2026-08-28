from typing import Any

import numpy as np


def inspect_typography(ocr: dict[str, Any]) -> dict[str, Any]:
    blocks = ocr.get("blocks", [])
    if len(blocks) < 3:
        return {"score": 75, "confidence": "low", "notes": []}
    heights = np.array([block["height"] for block in blocks if block["height"] > 0], dtype=float)
    gaps = np.diff(sorted(block["y"] for block in blocks))
    variation = float(np.std(heights) / max(np.mean(heights), 1.0)) if heights.size else 1.0
    gap_variation = float(np.std(gaps) / max(np.mean(gaps), 1.0)) if gaps.size else 1.0
    score = max(40, min(100, 100 - int((variation + gap_variation) * 18)))
    notes = [] if score >= 75 else ["Text rendering or spacing differs across detected text regions."]
    return {"score": score, "confidence": "medium" if len(blocks) >= 8 else "low", "notes": notes}
