from typing import Any

import cv2
import numpy as np


def extract_ocr(pages: list[Any]) -> dict[str, Any]:
    try:
        import pytesseract
        from pytesseract import Output
    except ImportError:
        return {"text": "", "confidence": None, "blocks": [], "available": False}

    all_text: list[str] = []
    blocks: list[dict[str, Any]] = []
    confidences: list[float] = []
    for page in pages:
        gray = cv2.cvtColor(page.image, cv2.COLOR_BGR2GRAY)
        try:
            data = pytesseract.image_to_data(gray, output_type=Output.DICT, config="--psm 6")
        except (pytesseract.TesseractNotFoundError, RuntimeError):
            return {"text": "", "confidence": None, "blocks": [], "available": False}
        for index, raw_text in enumerate(data["text"]):
            text = raw_text.strip()
            confidence = float(data["conf"][index]) if str(data["conf"][index]).strip() not in {"", "-1"} else 0.0
            if not text:
                continue
            all_text.append(text)
            confidences.append(max(0.0, confidence))
            blocks.append({"page": page.page_number, "text": text, "confidence": confidence, "x": int(data["left"][index]), "y": int(data["top"][index]), "width": int(data["width"][index]), "height": int(data["height"][index])})
    return {"text": " ".join(all_text), "confidence": round(float(np.mean(confidences)) if confidences else 0.0, 2), "blocks": blocks, "available": True}
