"""
Pydantic schemas for request and response models
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    """Message role enumeration"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ContentType(str, Enum):
    """Content type enumeration"""
    TEXT = "text"
    IMAGE = "image"
    MULTIMODAL = "multimodal"


class Message(BaseModel):
    """Chat message model"""
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    images: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class QueryRequest(BaseModel):
    """Chat query request"""
    query: str = Field(..., min_length=1, max_length=5000, description="User query text")
    session_id: Optional[str] = Field(None, description="Session ID for conversation tracking")
    top_k: Optional[int] = Field(5, ge=1, le=20, description="Number of results to retrieve")
    include_images: bool = Field(True, description="Whether to include images in response")
    stream: bool = Field(False, description="Enable streaming response")
    
    @validator('query')
    def validate_query(cls, v):
        """Validate query is not empty after stripping"""
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()


class RetrievedContext(BaseModel):
    """Retrieved context from vector store"""
    text: str
    score: float
    source: str
    page_number: Optional[int] = None
    image_path: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class QueryResponse(BaseModel):
    """Chat query response"""
    answer: str
    context: List[RetrievedContext]
    session_id: str
    processing_time: float
    model_used: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    images: Optional[List[str]] = None


class StreamChunk(BaseModel):
    """Streaming response chunk"""
    chunk: str
    done: bool = False
    context: Optional[List[RetrievedContext]] = None


class DocumentMetadata(BaseModel):
    """Document metadata"""
    filename: str
    file_path: str
    total_pages: int
    total_images: int
    processed_date: datetime
    file_size: int
    checksum: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    milvus_connected: bool
    openai_configured: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    details: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None


class EmbeddingRequest(BaseModel):
    """Embedding generation request"""
    text: Optional[str] = None
    image_path: Optional[str] = None
    content_type: ContentType
    
    @validator('content_type')
    def validate_content(cls, v, values):
        """Validate that appropriate content is provided"""
        if v == ContentType.TEXT and not values.get('text'):
            raise ValueError("Text content required for TEXT type")
        if v == ContentType.IMAGE and not values.get('image_path'):
            raise ValueError("Image path required for IMAGE type")
        return v


class EmbeddingResponse(BaseModel):
    """Embedding generation response"""
    embedding: List[float]
    dimension: int
    model_used: str


class SearchRequest(BaseModel):
    """Vector search request"""
    query_embedding: List[float]
    top_k: int = Field(5, ge=1, le=100)
    filter_expr: Optional[str] = None
    output_fields: List[str] = Field(default=["text", "source", "page_number"])


class SearchResult(BaseModel):
    """Vector search result"""
    id: str
    score: float
    entity: Dict[str, Any]


class IndexStats(BaseModel):
    """Vector index statistics"""
    total_entities: int
    indexed_entities: int
    collection_name: str
    index_type: str
    metric_type: str