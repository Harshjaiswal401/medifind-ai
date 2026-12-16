
import os
import uuid
from fastapi import Query
from pathlib import Path
from backend.app.rag import ingest_text, search_knowledge
from pydantic import BaseModel
import pandas as pd
from pypdf import PdfReader
from docx import Document
from backend.app.llm import generate_answer, generate_symptom_guidance

from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter()

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "backend/uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {
    ".pdf", ".csv", ".xlsx", ".xls", ".docx"
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def extract_pdf(file_path):
    reader = PdfReader(str(file_path))
    return "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )


def extract_excel(file_path):
    sheets = pd.read_excel(
        file_path,
        sheet_name=None,
        dtype=str
    )

    text = []

    for sheet_name, df in sheets.items():
        text.append(f"Sheet: {sheet_name}")
        text.append(df.fillna("").to_string(index=False))

    return "\n".join(text)


def extract_csv(file_path):
    df = pd.read_csv(file_path, dtype=str)
    return df.fillna("").to_string(index=False)


def extract_word(file_path):
    doc = Document(str(file_path))

    paragraphs = [
        p.text for p in doc.paragraphs if p.text.strip()
    ]

    for table in doc.tables:
        for row in table.rows:
            paragraphs.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(paragraphs)


def extract_document(file_path, extension):
    if extension == ".pdf":
        return extract_pdf(file_path)

    if extension in [".xlsx", ".xls"]:
        return extract_excel(file_path)

    if extension == ".csv":
        return extract_csv(file_path)

    if extension == ".docx":
        return extract_word(file_path)

    raise ValueError("Unsupported file format")


@router.post("/upload")
async def upload_medicine_document(
    file: UploadFile = File(...)
):
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{extension}"

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Empty file"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must be under 10 MB"
        )

    try:
        with open(file_path, "wb") as f:
            f.write(content)

        extracted_text = extract_document(
            file_path,
            extension
        )

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found. Scanned PDFs need OCR."
            )

        # Save complete extracted text
        text_path = UPLOAD_DIR / f"{file_id}.txt"
        chunks_added = ingest_text(
              extracted_text,
              file_id,
               file.filename )

        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "file_type": extension,
            "message": "Document uploaded and text extracted",
            "text_length": len(extracted_text),
            "extracted_text": extracted_text[:3000],
            "medicine_extraction_status": "Pending AI processing and admin verification"
        }

    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception as e:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )

@router.get("/search")
def search_medicine(
    q: str = Query(..., min_length=2)
):
    try:
        results = search_knowledge(q, results=3)

        return {
            "success": True,
            "question": q,
            "results_found": len(results),
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )

class ChatRequest(BaseModel):
    question: str


@router.post("/chat")
def medicine_chat(request: ChatRequest):

    try:
        question = request.question.strip()

        if len(question) < 2:
            raise HTTPException(
                status_code=400,
                detail="Please enter a valid question."
            )

        # Step 1: Retrieve relevant information
        results = search_knowledge(
            question,
            results=5
        )

        if not results:
            return {
                "success": True,
                "answer": (
                    "Sorry, I could not find relevant "
                    "information in the uploaded documents."
                ),
                "sources": []
            }

        # Step 2: Prepare document context
        context_parts = []
        sources = []

        for item in results:
            context_parts.append(
                f"""
Source: {item['source']}
Chunk: {item['chunk_index']}
Content:
{item['content']}
"""
            )

            sources.append({
                "filename": item["source"],
                "chunk_index": item["chunk_index"]
            })

        context = "\n\n".join(context_parts)

        # Step 3: Ask Gemini
        answer = generate_answer(
            question,
            context
        )

        return {
            "success": True,
            "question": question,
            "answer": answer,
            "sources": sources
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI Chat Error: {str(e)}"
        )

class SymptomRequest(BaseModel):
    symptoms: str


@router.post("/symptoms")
def symptom_assistant(request: SymptomRequest):

    try:
        symptoms = request.symptoms.strip()

        if len(symptoms) < 3:
            raise HTTPException(
                status_code=400,
                detail="Please describe your symptoms."
            )

        guidance = generate_symptom_guidance(symptoms)

        return {
            "success": True,
            "symptoms": symptoms,
            "guidance": guidance
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Symptom Assistant Error: {str(e)}"
        )
