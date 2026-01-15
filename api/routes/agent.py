"""Agent query routes."""
from fastapi import APIRouter, HTTPException
from api.models import QueryRequest, QueryResponse
from agent.agent import invoke_agent
from database.connection import SessionLocal
from database.models import Conversation
from datetime import datetime
import json


router = APIRouter(prefix="/api", tags=["agent"])


@router.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """
    Query the vehicle defect analysis agent.
    
    Supports conversation history via conversation_id.
    """
    db = SessionLocal()
    try:
        result = invoke_agent(
            query=request.query,
            conversation_id=request.conversation_id,
        )
        
        # Persist conversation to database
        conversation_id = result["conversation_id"]
        messages = result.get("messages", [])
        
        # Check if conversation exists
        conversation = db.query(Conversation).filter(
            Conversation.conversation_id == conversation_id
        ).first()
        
        if conversation:
            # Update existing conversation
            conversation.messages = messages
            conversation.updated_at = datetime.now()
        else:
            # Create new conversation
            conversation = Conversation(
                conversation_id=conversation_id,
                messages=messages
            )
            db.add(conversation)
        
        db.commit()
        
        return QueryResponse(**result)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")
    finally:
        db.close()


@router.post("/query/stream")
async def query_agent_stream(request: QueryRequest):
    """
    Stream agent responses (Server-Sent Events).
    
    Note: Since LangGraph streaming is complex, we use invoke_agent
    and manually chunk the response for a better UX.
    """
    from fastapi.responses import StreamingResponse
    
    db = SessionLocal()
    
    def generate():
        try:
            # Test yield to verify streaming works
            yield f"data: {json.dumps({'content': 'Processing...', 'done': False})}\n\n"
            
            # Get the full response (synchronous call)
            result = invoke_agent(
                query=request.query,
                conversation_id=request.conversation_id,
            )
            
            conversation_id = result["conversation_id"]
            response_text = result["response"]
            messages = result.get("messages", [])
            
            # Stream the response in chunks while preserving formatting
            if response_text:
                # Stream character by character to preserve all whitespace and newlines
                chunk_size = 5  # Stream 5 characters at a time for smooth streaming
                
                for i in range(0, len(response_text), chunk_size):
                    chunk_text = response_text[i:i + chunk_size]
                    
                    yield f"data: {json.dumps({'content': chunk_text, 'done': False})}\n\n"
                    # Small delay to simulate streaming
                    import time
                    time.sleep(0.02)
            
            # Send done signal
            yield f"data: {json.dumps({'done': True, 'conversation_id': conversation_id})}\n\n"
            
            # Persist conversation
            if conversation_id and messages:
                conversation = db.query(Conversation).filter(
                    Conversation.conversation_id == conversation_id
                ).first()
                
                if conversation:
                    conversation.messages = messages
                    conversation.updated_at = datetime.now()
                else:
                    conversation = Conversation(
                        conversation_id=conversation_id,
                        messages=messages
                    )
                    db.add(conversation)
                
                db.commit()
                
        except Exception as e:
            db.rollback()
            import traceback
            error_msg = str(e)
            error_trace = traceback.format_exc()
            print(f"Streaming error: {error_msg}\n{error_trace}")  # Debug print
            yield f"data: {json.dumps({'error': error_msg, 'done': True})}\n\n"
        finally:
            db.close()
    
    response = StreamingResponse(
        generate(), 
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        }
    )
    return response
