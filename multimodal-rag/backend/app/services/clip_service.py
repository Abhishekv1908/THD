"""
CLIP Service for generating multimodal embeddings
Handles both text and image embeddings using CLIP model
"""

import torch
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import numpy as np
from typing import Union, List, Optional
import logging
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class CLIPService:
    """Service for CLIP-based multimodal embeddings"""
    
    def __init__(self):
        """Initialize CLIP model and processor"""
        self.device = torch.device(settings.CLIP_DEVICE)
        self.model_name = settings.CLIP_MODEL_NAME
        self.dimension = settings.VECTOR_DIM
        
        logger.info(f"Loading CLIP model: {self.model_name}")
        self.model = None
        self.processor = None
        self._load_model()
        
    def _load_model(self):
        """Load CLIP model and processor"""
        try:
            self.processor = CLIPProcessor.from_pretrained(self.model_name)
            self.model = CLIPModel.from_pretrained(self.model_name).to(self.device)
            self.model.eval()
            logger.info(f"CLIP model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load CLIP model: {e}")
            raise
    
    def encode_text(self, text: Union[str, List[str]]) -> np.ndarray:
        """
        Encode text into embeddings
        
        Args:
            text: Single text string or list of texts
            
        Returns:
            numpy array of embeddings
        """
        try:
            if isinstance(text, str):
                text = [text]
            
            # Process text
            inputs = self.processor(
                text=text,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=77
            ).to(self.device)
            
            # Generate embeddings
            with torch.no_grad():
                text_features = self.model.get_text_features(**inputs)
                # Normalize embeddings
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            
            embeddings = text_features.cpu().numpy()
            logger.debug(f"Generated text embeddings: {embeddings.shape}")
            
            return embeddings[0] if len(text) == 1 else embeddings
            
        except Exception as e:
            logger.error(f"Error encoding text: {e}")
            raise
    
    def encode_image(self, image_path: Union[str, Path, List[Union[str, Path]]]) -> np.ndarray:
        """
        Encode image(s) into embeddings
        
        Args:
            image_path: Single image path or list of image paths
            
        Returns:
            numpy array of embeddings
        """
        try:
            # Handle single or multiple images
            if isinstance(image_path, (str, Path)):
                image_paths = [image_path]
            else:
                image_paths = image_path
            
            # Load images
            images = []
            for path in image_paths:
                img = Image.open(path).convert("RGB")
                # Resize if too large
                if max(img.size) > settings.MAX_IMAGE_SIZE:
                    img.thumbnail((settings.MAX_IMAGE_SIZE, settings.MAX_IMAGE_SIZE))
                images.append(img)
            
            # Process images
            inputs = self.processor(
                images=images,
                return_tensors="pt",
                padding=True
            ).to(self.device)
            
            # Generate embeddings
            with torch.no_grad():
                image_features = self.model.get_image_features(**inputs)
                # Normalize embeddings
                image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            
            embeddings = image_features.cpu().numpy()
            logger.debug(f"Generated image embeddings: {embeddings.shape}")
            
            return embeddings[0] if len(images) == 1 else embeddings
            
        except Exception as e:
            logger.error(f"Error encoding image: {e}")
            raise
    
    def compute_similarity(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        try:
            similarity = np.dot(embedding1, embedding2) / (
                np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
            )
            return float(similarity)
        except Exception as e:
            logger.error(f"Error computing similarity: {e}")
            raise
    
    def encode_multimodal(
        self, 
        text: Optional[str] = None,
        image_path: Optional[Union[str, Path]] = None,
        fusion_method: str = "average"
    ) -> np.ndarray:
        """
        Encode multimodal input (text + image)
        
        Args:
            text: Text content
            image_path: Image path
            fusion_method: How to fuse embeddings ("average", "concat", "weighted")
            
        Returns:
            Fused embedding vector
        """
        try:
            embeddings = []
            
            if text:
                text_emb = self.encode_text(text)
                embeddings.append(text_emb)
            
            if image_path:
                image_emb = self.encode_image(image_path)
                embeddings.append(image_emb)
            
            if not embeddings:
                raise ValueError("At least one of text or image must be provided")
            
            if len(embeddings) == 1:
                return embeddings[0]
            
            # Fuse embeddings
            if fusion_method == "average":
                fused = np.mean(embeddings, axis=0)
            elif fusion_method == "concat":
                fused = np.concatenate(embeddings)
            elif fusion_method == "weighted":
                # Give equal weight by default
                weights = [0.5, 0.5]
                fused = np.average(embeddings, axis=0, weights=weights)
            else:
                raise ValueError(f"Unknown fusion method: {fusion_method}")
            
            # Normalize
            fused = fused / np.linalg.norm(fused)
            
            logger.debug(f"Generated multimodal embedding: {fused.shape}")
            return fused
            
        except Exception as e:
            logger.error(f"Error encoding multimodal input: {e}")
            raise
    
    def batch_encode_texts(
        self, 
        texts: List[str],
        batch_size: int = 32
    ) -> np.ndarray:
        """
        Encode multiple texts in batches
        
        Args:
            texts: List of text strings
            batch_size: Batch size for processing
            
        Returns:
            numpy array of embeddings
        """
        try:
            all_embeddings = []
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                embeddings = self.encode_text(batch)
                all_embeddings.append(embeddings)
            
            return np.vstack(all_embeddings)
            
        except Exception as e:
            logger.error(f"Error batch encoding texts: {e}")
            raise


# Singleton instance
_clip_service = None

def get_clip_service() -> CLIPService:
    """Get or create CLIP service singleton"""
    global _clip_service
    if _clip_service is None:
        _clip_service = CLIPService()
    return _clip_service