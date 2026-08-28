from typing import Any


def inspect_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
    values = {key: value for key, value in metadata.items() if value not in (None, "")}
    signal = 90
    notes: list[str] = []
    if metadata.get("modDate") and metadata.get("creationDate") and metadata["modDate"] < metadata["creationDate"]:
        signal -= 12
        notes.append("PDF modification date precedes its creation date.")
    benchmark_mode = metadata.get("DOCUVERIFY_BENCHMARK") == "TAMPER_TEST_V1"
    return {"score": max(0, signal), "metadata": values, "notes": notes, "benchmark_mode": benchmark_mode}
