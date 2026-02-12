"""
Configuration module for Multimodal RAG Application
Handles all environment variables and application settings
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Settings
    APP_NAME: str = "Multimodal RAG API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # OpenAI Settings
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_VISION_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "text-embedding-3-large"
    MAX_TOKENS: int = 4096
    TEMPERATURE: float = 0.7
    
    # Milvus Settings
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_USER: str = ""
    MILVUS_PASSWORD: str = ""
    COLLECTION_NAME: str = "multimodal_documents"
    VECTOR_DIM: int = 512  # CLIP ViT-B/32 dimension
    INDEX_TYPE: str = "IVF_FLAT"
    METRIC_TYPE: str = "COSINE"
    NLIST: int = 1024
    
    # CLIP Settings
    CLIP_MODEL_NAME: str = "openai/clip-vit-base-patch32"
    CLIP_DEVICE: str = "cpu"  # or "cuda" if GPU available
    IMAGE_SIZE: int = 224
    
    # Document Processing
    DOCUMENT_PATH: str = "./data/documents"
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    MAX_IMAGE_SIZE: int = 1024
    SUPPORTED_FORMATS: list = [".pdf", ".png", ".jpg", ".jpeg"]
    
    # RAG Settings
    TOP_K: int = 5
    SIMILARITY_THRESHOLD: float = 0.7
    RERANK_ENABLED: bool = True
    
    # WebSocket Settings
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MESSAGE_QUEUE_SIZE: int = 100
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    LOG_ROTATION: str = "500 MB"
    LOG_RETENTION: str = "10 days"
    
    # CORS Settings
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]
    
    # Cache Settings
    ENABLE_CACHE: bool = True
    CACHE_TTL: int = 3600
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Initialize settings
settings = Settings()

# Create necessary directories
Path(settings.DOCUMENT_PATH).mkdir(parents=True, exist_ok=True)
Path("logs").mkdir(parents=True, exist_ok=True)