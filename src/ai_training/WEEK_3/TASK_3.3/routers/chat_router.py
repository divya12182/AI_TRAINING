from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from schemas.chat_schema import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
)
from repositories.repository import (
    create_conversation,
    get_conversation,
    create_message,
    get_messages,
)
from llm_client import get_llm_response


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


# Create a conversation
@router.post("/", response_model=ConversationResponse)
def create_new_conversation(
    conversation: ConversationCreate,
    db: Session = Depends(get_db),
):
    return create_conversation(
        db,
        conversation.title,
    )


# Get a conversation
@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_existing_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    return get_conversation(
        db,
        conversation_id,
    )


# Create a message
@router.post(
    "/{conversation_id}/messages",
    response_model=MessageResponse,
)
def create_new_message(
    conversation_id: int,
    message: MessageCreate,
    db: Session = Depends(get_db),
):
    # 1. Save user message
    create_message(
        db,
        conversation_id,
        "user",
        message.content,
    )

    # 2. Send user message to LLM
    assistant_response = get_llm_response(
        message.content
    )

    # 3. Save assistant response
    saved_message = create_message(
        db,
        conversation_id,
        "assistant",
        assistant_response,
    )

    # 4. Return assistant message
    return saved_message


# Get messages
@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    return get_messages(
        db,
        conversation_id,
    )