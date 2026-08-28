from dataclasses import dataclass
from io import BytesIO
from typing import Any
import re

import cv2
import fitz
import numpy as np
from PIL import Image


@dataclass
class DocumentPage:
    page_number: int
    image: np.ndarray
    width: int
    height: int


def load_document(content: bytes, filename: str) -> tuple[list[DocumentPage], dict[str, Any]]:
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension == "pdf":
        pdf = fitz.open(stream=content, filetype="pdf")
        pages = []
        embedded_text = []
        for index, page in enumerate(pdf):
            embedded_text.append(page.get_text("text"))
            pixmap = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
            image = cv2.cvtColor(np.frombuffer(pixmap.samples, np.uint8).reshape(pixmap.height, pixmap.width, pixmap.n), cv2.COLOR_RGB2BGR)
            pages.append(DocumentPage(index + 1, image, pixmap.width, pixmap.height))
        metadata = dict(pdf.metadata or {})
        xmp = pdf.get_xml_metadata() or ""
        marker_match = re.search(r"DOCUVERIFY_BENCHMARK\s*=\s*TAMPER_TEST_V1", xmp)
        metadata["DOCUVERIFY_BENCHMARK"] = "TAMPER_TEST_V1" if marker_match else ""
        metadata.update({"page_count": len(pdf), "embedded_image_count": sum(len(page.get_images(full=True)) for page in pdf), "embedded_text": "\n".join(embedded_text).strip()})
        pdf.close()
        return pages, metadata
    if extension not in {"png", "jpg", "jpeg"}:
        raise ValueError("Unsupported file type. Use PDF, PNG, JPG, or JPEG.")
    pil_image = Image.open(BytesIO(content)).convert("RGB")
    image = cv2.cvtColor(np.asarray(pil_image), cv2.COLOR_RGB2BGR)
    height, width = image.shape[:2]
    return [DocumentPage(1, image, width, height)], {"page_count": 1, "embedded_image_count": 1}
