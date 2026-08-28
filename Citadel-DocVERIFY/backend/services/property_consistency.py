import re
from collections import Counter
from typing import Any


def check_property_consistency(text: str, ocr_confidence: float) -> dict[str, Any]:
    if ocr_confidence < 35 or not text.strip():
        return {"score": 75, "notes": [], "confidence": "low", "fields": {}}
    tokens = re.findall(r"\b(?:survey|sy|document|doc|plot|patta|extent|area|registration|deed)[\s#:.-]*[A-Z0-9/-]{2,}\b", text, flags=re.I)
    duplicates = [token for token, count in Counter(token.lower() for token in tokens).items() if count > 1]
    score = 100
    notes = []
    if len(tokens) > 2 and len(duplicates) < max(1, len(tokens) // 5):
        score -= 10
        notes.append("Some repeated property identifiers could not be matched confidently.")
    def find(pattern: str) -> str | None:
        match = re.search(pattern, text, flags=re.I)
        return match.group(1).strip(" .,:;") if match else None

    fields = {
        "surveyNo": find(r"(?:survey|sy)\s*(?:no\.?|number)\s*[:.-]?\s*([A-Z0-9/-]+)"),
        "subdivisionNo": find(r"(?:new\s+survey|sub[- ]?division)\s*(?:no\.?|number)?\s*[:.-]?\s*([A-Z0-9/-]+)"),
        "plotNo": find(r"plot\s*(?:no\.?|number)\s*[:.-]?\s*([A-Z0-9/-]+)"),
        "village": find(r"([A-Z][A-Za-z -]{2,})\s+Village"),
        "taluk": find(r"([A-Z][A-Za-z -]{2,})\s+Taluk"),
        "district": find(r"([A-Z][A-Za-z -]{2,})\s+District"),
        "documentNumber": find(r"document\s*(?:no\.?|number)\s*[:.-]?\s*([A-Z0-9/-]+)"),
        "extent": find(r"(?:extent|measuring an extent of)\s*[:.-]?\s*([0-9,.]+\s*(?:sq\.?\s*ft\.?|square feet|acre[s]?|cents?))"),
        "registrationDate": find(r"(?:registered|registration|deed dated)\s*(?:on|date[d]?)?\s*[:.-]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})")
    }
    return {"score": score, "notes": notes, "confidence": "medium", "fields": {key: value for key, value in fields.items() if value}}
