from io import BytesIO
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from config import MAX_UPLOAD_MB
from database import get_db
from models import Document, User
from security import get_current_user
from services.document_loader import extract_pdf_text
from services.text_splitter import split_text
from services.vector_store import (
    save_chunks, forget_user_index, get_document_count, get_document_names,
)

router = APIRouter()


def find_own_document(db, user, document_id):
    """Fetch a document only if it belongs to the logged-in user."""
    document = db.get(Document, document_id)
    if document is None or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found.")
    return document


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File is too large. Limit is {MAX_UPLOAD_MB} MB.")

    try:
        text = extract_pdf_text(content)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this PDF.")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in this PDF.")

    chunks = split_text(text)

    try:
        # Uploading the same filename again replaces the old copy.
        old = db.scalars(
            select(Document).where(Document.user_id == user.id, Document.filename == file.filename)
        ).all()
        for item in old:
            db.delete(item)

        document = Document(
            user_id=user.id, filename=file.filename, size_bytes=len(content), content=content
        )
        db.add(document)
        db.flush()  # gives the document an id
        save_chunks(db, user.id, document, chunks)
        db.commit()
    except Exception:
        db.rollback()
        forget_user_index(user.id)
        raise HTTPException(status_code=500, detail="Could not save the document. Please try again.")

    forget_user_index(user.id)
    return {
        "message": "Document uploaded and indexed successfully.",
        "filename": file.filename,
        "chunks_added": len(chunks),
        "total_chunks": get_document_count(db, user.id),
    }


@router.get("/documents")
def list_documents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(
        select(Document).where(Document.user_id == user.id).order_by(Document.uploaded_at.desc())
    ).all()
    return {
        "documents": get_document_names(db, user.id),
        "total_chunks": get_document_count(db, user.id),
        # Extra detail for future features (download / delete buttons).
        "items": [
            {
                "id": d.id,
                "filename": d.filename,
                "size_bytes": d.size_bytes,
                "uploaded_at": d.uploaded_at.isoformat(),
            }
            for d in items
        ],
    }


@router.get("/documents/{document_id}/download")
def download_document(
    document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    document = find_own_document(db, user, document_id)
    return StreamingResponse(
        BytesIO(document.content),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{document.filename}"'},
    )


@router.delete("/documents/{document_id}")
def delete_document(
    document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    document = find_own_document(db, user, document_id)
    db.delete(document)
    db.commit()
    forget_user_index(user.id)
    return {"message": "Document deleted."}
