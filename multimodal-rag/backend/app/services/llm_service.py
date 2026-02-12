"""
LLM Service for multimodal answer generation using GPT-4 Vision
"""

from openai import AsyncOpenAI
from typing import List, Dict, Any, Optional, AsyncGenerator
import logging
import base64
from pathlib import Path

from app.config import settings
from app.models.schemas import RetrievedContext

logger = logging.getLogger(__name__)


class LLMService:
    """Service for LLM-based answer generation"""
    
    def __init__(self):
        """Initialize OpenAI client"""
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_VISION_MODEL
        self.max_tokens = settings.MAX_TOKENS
        self.temperature = settings.TEMPERATURE
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"Failed to encode image {image_path}: {e}")
            return ""
    
    def _format_context(
        self, 
        contexts: List[RetrievedContext],
        include_images: bool = True
    ) -> str:
        """Format retrieved context for prompt"""
        formatted = "Retrieved Context:\n\n"
        
        for i, ctx in enumerate(contexts, 1):
            formatted += f"[{i}] Source: {ctx.source}"
            if ctx.page_number:
                formatted += f", Page {ctx.page_number}"
            formatted += f"\nRelevance Score: {ctx.score:.3f}\n"
            formatted += f"Content: {ctx.text}\n"
            
            if include_images and ctx.image_path:
                formatted += f"Associated Image: {ctx.image_path}\n"
            
            formatted += "\n"
        
        return formatted
    
    def _build_messages(
        self,
        query: str,
        contexts: List[RetrievedContext],
        include_images: bool = True
    ) -> List[Dict[str, Any]]:
        """Build messages for GPT-4 Vision"""
        
        # System message
        system_message = {
            "role": "system",
            "content": (
                "You are a helpful AI assistant with access to a multimodal knowledge base. "
                "You can analyze both text and images to provide comprehensive answers. "
                "Always cite the source and page number when referencing information. "
                "If you cannot find relevant information in the provided context, say so clearly."
            )
        }
        
        # User message with context
        context_text = self._format_context(contexts, include_images=False)
        
        user_content = [
            {
                "type": "text",
                "text": f"{context_text}\n\nUser Question: {query}\n\n"
                        f"Please provide a comprehensive answer based on the context above."
            }
        ]
        
        # Add images if available
        if include_images:
            for ctx in contexts:
                if ctx.image_path and Path(ctx.image_path).exists():
                    try:
                        image_base64 = self._encode_image(ctx.image_path)
                        if image_base64:
                            user_content.append({
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}",
                                    "detail": "high"
                                }
                            })
                    except Exception as e:
                        logger.warning(f"Failed to add image {ctx.image_path}: {e}")
        
        user_message = {
            "role": "user",
            "content": user_content
        }
        
        return [system_message, user_message]
    
    async def generate_answer(
        self,
        query: str,
        contexts: List[RetrievedContext],
        include_images: bool = True
    ) -> str:
        """
        Generate answer using GPT-4 Vision
        
        Args:
            query: User query
            contexts: Retrieved contexts
            include_images: Whether to include images
            
        Returns:
            Generated answer
        """
        try:
            messages = self._build_messages(query, contexts, include_images)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            answer = response.choices[0].message.content
            logger.info(f"Generated answer for query: {query[:50]}...")
            
            return answer
            
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            raise
    
    async def generate_answer_stream(
        self,
        query: str,
        contexts: List[RetrievedContext],
        include_images: bool = True
    ) -> AsyncGenerator[str, None]:
        """
        Generate streaming answer using GPT-4 Vision
        
        Args:
            query: User query
            contexts: Retrieved contexts
            include_images: Whether to include images
            
        Yields:
            Answer chunks
        """
        try:
            messages = self._build_messages(query, contexts, include_images)
            
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
            
            logger.info(f"Completed streaming for query: {query[:50]}...")
            
        except Exception as e:
            logger.error(f"Failed to generate streaming answer: {e}")
            raise
    
    async def analyze_image(
        self,
        image_path: str,
        query: str
    ) -> str:
        """
        Analyze a specific image with a query
        
        Args:
            image_path: Path to image
            query: Analysis query
            
        Returns:
            Analysis result
        """
        try:
            image_base64 = self._encode_image(image_path)
            
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": query},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ]
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Failed to analyze image: {e}")
            raise


# Singleton instance
_llm_service = None

def get_llm_service() -> LLMService:
    """Get or create LLM service singleton"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service