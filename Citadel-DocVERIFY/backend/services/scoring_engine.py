from typing import Any


def build_result(evidence: dict[str, Any]) -> dict[str, Any]:
    values = {key: max(0, min(100, int(value))) for key, value in evidence["scores"].items()}
    weights = {"visual": .55, "typography": .08, "structure": .15, "text": .08, "metadata": .10, "logical": .04}
    available = evidence.get("available", set(weights))
    total_weight = sum(weights[key] for key in available)
    score = round(sum(values[key] * weights[key] for key in available) / total_weight) if total_weight else 50
    confidence = evidence.get("confidence", "low")
    if score < 80 and not evidence.get("regions") and not evidence.get("notes"):
        status = "NEEDS REVIEW"
    elif score >= 80:
        status = "LIKELY AUTHENTIC"
    elif score >= 50:
        status = "NEEDS REVIEW"
    else:
        status = "HIGH RISK"
    tone = "good" if status == "LIKELY AUTHENTIC" else "bad"
    findings = []
    for note in evidence.get("notes", []):
        findings.append(["🟠", note])
    if evidence.get("regions"):
        findings.append(["🔴", "Visual inconsistency detected in one or more document regions."])
    if not findings:
        findings.append(["✓", "No significant manipulation signal was detected by the available local checks."])
    metrics = [["Visual Integrity", values["visual"]], ["Typography", values["typography"]], ["Structure", values["structure"]], ["Text Consistency", values["text"]], ["Metadata", values["metadata"]], ["Logical Consistency", values["logical"]]]
    return {"score": score, "status": status, "tone": tone, "analysis_confidence": confidence, "metrics": metrics, "findings": findings, "regions": [{"page": region["page"], "level": region["severity"], "label": f"R{index}", "box": [region["x"], region["y"], region["width"], region["height"]], "title": region.get("title", "Suspicious visual region"), "text": region["reason"]} for index, region in enumerate(evidence.get("regions", []), 1)], "debug_evidence": {"visual": values["visual"] - 100, "typography": values["typography"] - 100, "metadata": values["metadata"] - 100, "structure": values["structure"] - 100, "logical": values["logical"] - 100}}
