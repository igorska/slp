"""Pydantic models for API requests/responses."""
from pydantic import BaseModel, Field
from typing import Any


class QueryRequest(BaseModel):
    """Request model for agent query."""
    query: str = Field(..., description="User query/question")
    conversation_id: str | None = Field(None, description="Conversation ID for maintaining context")


class QueryResponse(BaseModel):
    """Response model for agent query."""
    response: str = Field(..., description="Agent response")
    conversation_id: str = Field(..., description="Conversation ID")
    messages: list[dict[str, Any]] | None = Field(None, description="Full conversation messages")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")


class StatsResponse(BaseModel):
    """Database statistics response."""
    vehicles: int
    complaints: int
    recalls: int
    components: int


class Message(BaseModel):
    """Message model."""
    role: str = Field(..., description="Message role (human, ai, etc.)")
    content: str = Field(..., description="Message content")


class ConversationListItem(BaseModel):
    """Conversation list item model."""
    conversation_id: str = Field(..., description="Conversation ID")
    title: str | None = Field(None, description="Conversation title")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")
    preview: str | None = Field(None, description="Preview of last message")


class ConversationDetail(BaseModel):
    """Full conversation detail model."""
    conversation_id: str = Field(..., description="Conversation ID")
    title: str | None = Field(None, description="Conversation title")
    messages: list[Message] = Field(..., description="Conversation messages")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")


class ConversationListResponse(BaseModel):
    """Response model for conversation list."""
    conversations: list[ConversationListItem] = Field(..., description="List of conversations")
