from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models import User
from security import get_current_user
from services.rag_pipeline import answer_question

router = APIRouter()

class QuestionRequest(BaseModel):
    question: str

@router.post("/chat/ask")
def ask_question(
    request: QuestionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question.")

    result = answer_question(db, user.id, question)
    if not result["sources"]:
        return {
            "answer": "I could not find relevant information. Upload a PDF first, or try asking about something covered in your document.",
            "sources": [],
        }
    return result
