"""
Embedding Models and Utilities
"""

from typing import List, Optional
import numpy as np
from pydantic import BaseModel, Field


class EmbeddingVector(BaseModel):
    """Embedding vector model"""
    vector: List[float] = Field(..., description="Embedding vector values")
    dimension: int = Field(..., description="Vector dimension")
    model: str = Field(..., description="Model used for embedding")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vector": [0.1, 0.2, 0.3],
                "dimension": 512,
                "model": "clip-vit-base-patch32"
            }
        }


class TextEmbedding(BaseModel):
    """Text embedding request/response"""
    text: str = Field(..., min_length=1, max_length=10000)
    embedding: Optional[EmbeddingVector] = None


class ImageEmbedding(BaseModel):
    """Image embedding request/response"""
    image_path: str
    embedding: Optional[EmbeddingVector] = None


class MultimodalEmbedding(BaseModel):
    """Multimodal embedding combining text and image"""
    text: Optional[str] = None
    image_path: Optional[str] = None
    fusion_method: str = Field(default="average", description="Method to fuse embeddings")
    embedding: Optional[EmbeddingVector] = None


class EmbeddingBatch(BaseModel):
    """Batch embedding request"""
    texts: Optional[List[str]] = None
    image_paths: Optional[List[str]] = None
    embeddings: Optional[List[EmbeddingVector]] = None


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Calculate cosine similarity between two vectors
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Similarity score between -1 and 1
    """
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    return float(dot_product / (norm1 * norm2))


def normalize_embedding(embedding: np.ndarray) -> np.ndarray:
    """
    Normalize embedding to unit length
    
    Args:
        embedding: Input embedding vector
        
    Returns:
        Normalized embedding
    """
    norm = np.linalg.norm(embedding)
    if norm == 0:
        return embedding
    return embedding / norm


def average_embeddings(embeddings: List[np.ndarray]) -> np.ndarray:
    """
    Average multiple embeddings
    
    Args:
        embeddings: List of embedding vectors
        
    Returns:
        Averaged embedding
    """
    if not embeddings:
        raise ValueError("Cannot average empty list of embeddings")
    
    stacked = np.stack(embeddings)
    averaged = np.mean(stacked, axis=0)
    return normalize_embedding(averaged)


def weighted_average_embeddings(
    embeddings: List[np.ndarray],
    weights: List[float]
) -> np.ndarray:
    """
    Weighted average of embeddings
    
    Args:
        embeddings: List of embedding vectors
        weights: List of weights
        
    Returns:
        Weighted averaged embedding
    """
    if len(embeddings) != len(weights):
        raise ValueError("Number of embeddings must match number of weights")
    
    if not embeddings:
        raise ValueError("Cannot average empty list of embeddings")
    
    stacked = np.stack(embeddings)
    weights_array = np.array(weights)
    weights_array = weights_array / weights_array.sum()  # Normalize weights
    
    weighted = np.average(stacked, axis=0, weights=weights_array)
    return normalize_embedding(weighted)