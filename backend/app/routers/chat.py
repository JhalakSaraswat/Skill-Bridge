from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.chat_message import ChatMessage
from app.schemas.chat import ChatRequest, ChatMessageResponse, ChatReply
from app.services.ai_chat import get_ai_reply

router = APIRouter(prefix="/api/v1/students/me/chat", tags=["AI Career Assistant"])


def _profile(db: Session, user: User) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Student profile not found.")
    return profile


@router.get("/history", response_model=List[ChatMessageResponse])
def history(db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = _profile(db, current_user)
    rows = db.query(ChatMessage).filter(ChatMessage.student_id == profile.id).order_by(ChatMessage.id.desc()).limit(50).all()
    return list(reversed(rows))


@router.post("", response_model=ChatReply)
def send_message(payload: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = _profile(db, current_user)
    past = db.query(ChatMessage).filter(ChatMessage.student_id == profile.id).order_by(ChatMessage.id.desc()).limit(10).all()
    reply_text = get_ai_reply(db, profile, list(reversed(past)), payload.message)

    user_msg = ChatMessage(student_id=profile.id, role="user", content=payload.message)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    bot_msg = ChatMessage(student_id=profile.id, role="assistant", content=reply_text)
    db.add(bot_msg)
    db.commit()
    db.refresh(bot_msg)
    return ChatReply(user_message=user_msg, assistant_message=bot_msg)


@router.delete("/history", status_code=204)
def clear_history(db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = _profile(db, current_user)
    db.query(ChatMessage).filter(ChatMessage.student_id == profile.id).delete()
    db.commit()
    return None
