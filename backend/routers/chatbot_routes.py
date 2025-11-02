from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import schemas, chatbot
from ..database import get_db

from ..models import User
from .auth_dependency import get_current_user

router = APIRouter( prefix="/chatbot", tags=["Chatbot"])

@router.post("/")
def chat_with_bot(
    request: schemas.ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Main endpoint to handle chatbot queries.
    """
    session_id = request.session_id  # None if not provided
    response = chatbot.process_chat_message(
        db,
        user_id=current_user.id,
        message=request.message,
        session_id=session_id
    )
    return response  # return dict directly
