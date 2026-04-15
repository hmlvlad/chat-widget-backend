import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Document, Widget, User
from app.schemas.schemas import DocumentUploadResponse
from app.modules.auth.router import get_current_user

router = APIRouter(prefix="/api/documents", tags=["Documents / RAG"])

ALLOWED_TYPES = {
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def extract_text(file_content: bytes, file_type: str) -> str:
    """Extract text from uploaded file."""
    if file_type in ("text/plain", "text/markdown"):
        return file_content.decode("utf-8")
    elif file_type == "application/pdf":
        try:
            from pypdf import PdfReader
            from io import BytesIO
            reader = PdfReader(BytesIO(file_content))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""
    elif "docx" in file_type:
        try:
            from docx import Document as DocxDocument
            from io import BytesIO
            doc = DocxDocument(BytesIO(file_content))
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception:
            return ""
    return ""


@router.post("/{widget_id}", response_model=DocumentUploadResponse, status_code=201,
             summary="Upload a document",
             description="Upload a knowledge base document (.txt, .md, .pdf, .docx). The document will be used by the AI agent to answer questions.")
async def upload_document(
    widget_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.owner_id == user.id).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")

    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed: {list(ALLOWED_TYPES.keys())}")

    content = await file.read()
    text = extract_text(content, ALLOWED_TYPES[ext])

    doc = Document(
        widget_id=widget_id,
        filename=file.filename or "unknown",
        file_type=ext.lstrip("."),
        content=text,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/{widget_id}", response_model=list[DocumentUploadResponse],
            summary="List documents",
            description="List all uploaded knowledge base documents for a widget.")
def list_documents(widget_id: str, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.owner_id == user.id).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    return db.query(Document).filter(Document.widget_id == widget_id).all()


@router.delete("/{widget_id}/{doc_id}", status_code=204,
               summary="Delete a document",
               description="Remove a document from the knowledge base.")
def delete_document(widget_id: str, doc_id: str, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == doc_id, Document.widget_id == widget_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
