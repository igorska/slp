"""Conversation management routes."""
from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database.connection import SessionLocal
from database.models import Conversation
from api.models import ConversationListItem, ConversationDetail, ConversationListResponse
from datetime import datetime


router = APIRouter(prefix="/api", tags=["conversations"])


def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_title_from_messages(messages: list[dict]) -> str:
    """Generate a title from the first user message."""
    if not messages:
        return "New Conversation"
    
    # Find first human message
    for msg in messages:
        if isinstance(msg, dict):
            role = msg.get("role", "").lower()
            if role in ["human", "user"]:
                content = msg.get("content", "")
                # Take first 50 characters as title
                title = content[:50].strip()
                if len(content) > 50:
                    title += "..."
                return title if title else "New Conversation"
    
    return "New Conversation"


@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations():
    """List all conversations."""
    db = SessionLocal()
    try:
        conversations = db.query(Conversation).order_by(Conversation.updated_at.desc()).all()
        
        conversation_items = []
        for conv in conversations:
            messages = conv.messages or []
            last_message = None
            if messages and isinstance(messages, list) and len(messages) > 0:
                last_msg = messages[-1]
                if isinstance(last_msg, dict):
                    last_message = last_msg.get("content", "")[:100]
            
            # Generate title if not set
            title = None
            if messages:
                title = generate_title_from_messages(messages)
            
            conversation_items.append(ConversationListItem(
                conversation_id=conv.conversation_id,
                title=title,
                created_at=conv.created_at.isoformat() if conv.created_at else datetime.now().isoformat(),
                updated_at=conv.updated_at.isoformat() if conv.updated_at else datetime.now().isoformat(),
                preview=last_message
            ))
        
        return ConversationListResponse(conversations=conversation_items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        db.close()


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: str):
    """Get a specific conversation by ID."""
    db = SessionLocal()
    try:
        conversation = db.query(Conversation).filter(
            Conversation.conversation_id == conversation_id
        ).first()
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = conversation.messages or []
        
        # Convert messages to Message models
        message_list = []
        for msg in messages:
            if isinstance(msg, dict):
                message_list.append({
                    "role": msg.get("role", "unknown"),
                    "content": msg.get("content", "")
                })
        
        # Generate title
        title = generate_title_from_messages(messages)
        
        return ConversationDetail(
            conversation_id=conversation.conversation_id,
            title=title,
            messages=message_list,
            created_at=conversation.created_at.isoformat() if conversation.created_at else datetime.now().isoformat(),
            updated_at=conversation.updated_at.isoformat() if conversation.updated_at else datetime.now().isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        db.close()


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    db = SessionLocal()
    try:
        conversation = db.query(Conversation).filter(
            Conversation.conversation_id == conversation_id
        ).first()
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        db.delete(conversation)
        db.commit()
        
        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        db.close()
