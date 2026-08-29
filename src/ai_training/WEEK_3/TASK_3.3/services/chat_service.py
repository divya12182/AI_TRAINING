from sqlalchemy.orm import Session

from models.database_models import Conversation, Message
from repositories import repository


# -------------------------
# Conversation operations
# -------------------------

def create_conversation(db: Session, title: str):
    conversation = Conversation(title=title)

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversations(db: Session):
    return db.query(Conversation).all()


def get_conversation(db: Session, conversation_id: int):
    return (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )


def delete_conversation(db: Session, conversation_id: int):
    conversation = get_conversation(db, conversation_id)

    if conversation:
        db.delete(conversation)
        db.commit()

    return conversation


# -------------------------
# Message operations
# -------------------------

def create_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str
):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_messages(db: Session, conversation_id: int):
    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .all()
    )


def get_message(db: Session, message_id: int):
    return (
        db.query(Message)
        .filter(Message.id == message_id)
        .first()
    )


def delete_message(db: Session, message_id: int):
    message = get_message(db, message_id)

    if message:
        db.delete(message)
        db.commit()

    return message