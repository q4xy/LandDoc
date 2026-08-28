from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

from .services.document_analyzer import analyze_document

app = FastAPI(title="DocuVerify Local Forensics API")
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/health")
@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/verify")
@app.post("/api/verify")
async def verify(
    file: UploadFile = File(...),
    user_email: str = Form(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    accuracy: Optional[float] = Form(None),
) -> dict:
    del user_email
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    try:
        result = analyze_document(content, file.filename or "document")
        result["verification_location"] = (
            {"latitude": latitude, "longitude": longitude, "accuracy": accuracy}
            if latitude is not None and longitude is not None and accuracy is not None
            else None
        )
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=422, detail=f"Document analysis failed: {error}") from error
