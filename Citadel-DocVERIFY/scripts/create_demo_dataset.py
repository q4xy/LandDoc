import json
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.services.document_analyzer import analyze_document

SOURCE = ROOT / "REAL-ESTATE-DOCUMENT.pdf"
TAMPERED = ROOT / "DEMO-TAMPER-TEST.pdf"
GROUND_TRUTH = ROOT / "tamper_ground_truth.json"
REPORT = ROOT / "calibration_report.json"


def noise_png(width: int, height: int) -> bytes:
    rng = np.random.default_rng(20260828)
    image = Image.fromarray(rng.integers(0, 256, (height, width, 3), dtype=np.uint8), "RGB")
    drawing = ImageDraw.Draw(image)
    drawing.rectangle((0, 0, width - 1, height - 1), outline=(255, 20, 20), width=3)
    stream = __import__("io").BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def make_tampered() -> None:
    document = fitz.open(SOURCE)
    demo_red = (0.95, 0.0, 0.8)
    demo_yellow = (1.0, 0.8, 0.05)
    alterations = [
        {"page": 1, "rect": fitz.Rect(60, 170, 285, 225), "type": "typography_inconsistency", "title": "Synthetic typography block", "text": "DEMO FIELD: SAMPLE-ALTERED\nNON-AUTHORITATIVE TEST TEXT", "expected_signal": "typography"},
        {"page": 3, "rect": fitz.Rect(330, 250, 535, 350), "type": "noise_inconsistency", "title": "Synthetic pasted texture", "text": "", "expected_signal": "visual"},
        {"page": 6, "rect": fitz.Rect(70, 490, 310, 545), "type": "alignment_inconsistency", "title": "Synthetic alignment test", "text": "DEMO ALIGNMENT TEST      9999", "expected_signal": "visual"},
        {"page": 9, "rect": fitz.Rect(320, 540, 545, 620), "type": "structure_inconsistency", "title": "Synthetic layout insertion", "text": "DEMO STRUCTURE BLOCK\nNOT AN OFFICIAL FIELD", "expected_signal": "structure"},
    ]
    for alteration in alterations:
        page = document[alteration["page"] - 1]
        rect = alteration["rect"]
        page.draw_rect(rect, color=demo_red, fill=(1, 1, 1), width=1.5, overlay=True)
        if alteration["text"]:
            page.insert_textbox(rect + (8, 8, -8, -8), alteration["text"], fontsize=12, fontname="cour", color=demo_red, lineheight=1.6, overlay=True)
        if alteration["type"] == "alignment_inconsistency":
            page.draw_line((rect.x0 + 8, rect.y1 - 10), (rect.x1 - 8, rect.y1 - 10), color=demo_yellow, width=2, overlay=True)
        if alteration["type"] == "noise_inconsistency":
            page.insert_image(rect, stream=noise_png(int(rect.width), int(rect.height)), overlay=True)
            page.insert_text((rect.x0 + 8, rect.y1 - 12), "DEMO TEXTURE", fontsize=9, fontname="helv", color=demo_red, overlay=True)
    watermark_page = document[11]
    watermark = fitz.Rect(48, watermark_page.rect.height - 66, watermark_page.rect.width - 48, watermark_page.rect.height - 24)
    watermark_page.draw_rect(watermark, color=demo_red, fill=(1, 0.97, 0.82), width=1.2, overlay=True)
    watermark_page.insert_textbox(watermark, "DEMO / ALTERED TEST DOCUMENT / NOT A LEGAL DOCUMENT", fontsize=11, fontname="helv", align=fitz.TEXT_ALIGN_CENTER, color=demo_red, overlay=True)
    metadata = document.metadata
    metadata.update({"title": "DEMO ALTERED TEST DOCUMENT - NOT LEGAL", "subject": "Synthetic cybersecurity benchmark", "creationDate": "D:20260828120000Z", "modDate": "D:20260828110000Z"})
    document.set_metadata(metadata)
    xmp = """<?xpacket begin=\"﻿\" id=\"W5M0MpCehiHzreSzNTczkc9d\"?>
<x:xmpmeta xmlns:x=\"adobe:ns:meta/\">
<rdf:RDF xmlns:rdf=\"http://www.w3.org/1999/02/22-rdf-syntax-ns#\">
<rdf:Description rdf:about=\"\" xmlns:docuverify=\"https://docuverify.local/ns/1.0/\">
<docuverify:BenchmarkMarker>DOCUVERIFY_BENCHMARK=TAMPER_TEST_V1</docuverify:BenchmarkMarker>
</rdf:Description>
</rdf:RDF>
</x:xmpmeta>
<?xpacket end=\"w\"?>"""
    document.set_xml_metadata(xmp)
    document.save(TAMPERED, garbage=4, deflate=True)
    document.close()
    return alterations


def main() -> None:
    alterations = make_tampered()
    genuine = analyze_document(SOURCE.read_bytes(), SOURCE.name)
    tampered = analyze_document(TAMPERED.read_bytes(), TAMPERED.name)
    ground_truth = {"source": SOURCE.name, "test_document": TAMPERED.name, "benchmark_marker": "DOCUVERIFY_BENCHMARK=TAMPER_TEST_V1", "benchmark_mode": True, "known_alterations": [{"page": item["page"], "type": item["type"], "description": item["title"], "expected_signal": item["expected_signal"]} for item in alterations]}
    report = {"source": SOURCE.name, "test_document": TAMPERED.name, "documents": {"genuine": genuine, "tampered": tampered}, "notes": ["Scores are produced by content-based local analysis; filenames are not used.", "The altered copy is synthetic and not a legal document."]}
    GROUND_TRUTH.write_text(json.dumps(ground_truth, indent=2), encoding="utf-8")
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"genuine": {"score": genuine["score"], "status": genuine["status"]}, "tampered": {"score": tampered["score"], "status": tampered["status"], "regions": len(tampered["regions"])}, "pages": 12}, indent=2))


if __name__ == "__main__":
    main()
