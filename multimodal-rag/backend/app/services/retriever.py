"""
RAG Retriever Service
Orchestrates the complete RAG pipeline
"""

import logging
from typing import List, Dict, Any, Optional
import time
import uuid

from app.models.schemas import (
    QueryRequest, QueryResponse, RetrievedContext
)
from app.services.clip_service import get_clip_service
from app.services.milvus_service import get_milvus_service
from app.services.llm_service import get_llm_service
from app.config import settings

logger = logging.getLogger(__name__)


class RAGRetriever:
    """Main RAG retrieval and answer generation service"""
    
    def __init__(self):
        """Initialize RAG retriever"""
        self.clip_service = get_clip_service()
        self.milvus_service = get_milvus_service()
        self.llm_service = get_llm_service()
    
    def _format_contexts(
        self, 
        search_results: List[Dict[str, Any]]
    ) -> List[RetrievedContext]:
        """Format search results into RetrievedContext objects"""
        contexts = []
        
        for result in search_results:
            # Filter by similarity threshold
            if result["score"] < settings.SIMILARITY_THRESHOLD:
                continue
            
            context = RetrievedContext(
                text=result.get("text", ""),
                score=result["score"],
                source=result.get("source", "Unknown"),
                page_number=result.get("page_number"),
                image_path=result.get("image_path") if result.get("image_path") else None,
                metadata=result.get("metadata", {})
            )
            contexts.append(context)
        
        return contexts
    
    async def retrieve_and_generate(
        self,
        request: QueryRequest
    ) -> QueryResponse:
        """
        Complete RAG pipeline: retrieve context and generate answer
        
        Args:
            request: Query request
            
        Returns:
            Query response with answer and context
        """
        start_time = time.time()
        
        try:
            logger.info(f"Processing query: {request.query[:100]}...")
            
            # Step 1: Generate query embedding
            query_embedding = self.clip_service.encode_text(request.query)
            
            # Step 2: Search vector database
            if settings.RERANK_ENABLED:
                search_results = self.milvus_service.hybrid_search(
                    query_embedding=query_embedding,
                    text_query=request.query,
                    top_k=request.top_k,
                    rerank=True
                )
            else:
                search_results = self.milvus_service.search(
                    query_embedding=query_embedding,
                    top_k=request.top_k
                )
            
            # Step 3: Format contexts
            contexts = self._format_contexts(search_results)
            
            if not contexts:
                logger.warning("No relevant context found")
                return QueryResponse(
                    answer="I couldn't find relevant information to answer your question. "
                           "Please try rephrasing or ask something else.",
                    context=[],
                    session_id=request.session_id or str(uuid.uuid4()),
                    processing_time=time.time() - start_time,
                    model_used=settings.OPENAI_VISION_MODEL
                )
            
            # Step 4: Generate answer using LLM
            answer = await self.llm_service.generate_answer(
                query=request.query,
                contexts=contexts,
                include_images=request.include_images
            )
            
            # Step 5: Collect image paths if needed
            image_paths = []
            if request.include_images:
                image_paths = [
                    ctx.image_path for ctx in contexts 
                    if ctx.image_path
                ]
            
            # Step 6: Create response
            processing_time = time.time() - start_time
            
            response = QueryResponse(
                answer=answer,
                context=contexts,
                session_id=request.session_id or str(uuid.uuid4()),
                processing_time=processing_time,
                model_used=settings.OPENAI_VISION_MODEL,
                images=image_paths if image_paths else None
            )
            
            logger.info(
                f"Query processed in {processing_time:.2f}s, "
                f"retrieved {len(contexts)} contexts"
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error in RAG pipeline: {e}")
            raise
    
    async def retrieve_context_only(
        self,
        query: str,
        top_k: int = 5
    ) -> List[RetrievedContext]:
        """
        Retrieve context without generating answer
        
        Args:
            query: Query text
            top_k: Number of results
            
        Returns:
            List of retrieved contexts
        """
        try:
            # Generate embedding
            query_embedding = self.clip_service.encode_text(query)
            
            # Search
            search_results = self.milvus_service.search(
                query_embedding=query_embedding,
                top_k=top_k
            )
            
            # Format and return
            contexts = self._format_contexts(search_results)
            return contexts
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            raise
    
    async def generate_stream(
        self,
        request: QueryRequest
    ):
        """
        Generate streaming response
        
        Args:
            request: Query request
            
        Yields:
            Response chunks
        """
        try:
            # Retrieve context first
            query_embedding = self.clip_service.encode_text(request.query)
            
            search_results = self.milvus_service.hybrid_search(
                query_embedding=query_embedding,
                text_query=request.query,
                top_k=request.top_k,
                rerank=settings.RERANK_ENABLED
            )
            
            contexts = self._format_contexts(search_results)
            
            # Yield context first
            yield {
                "type": "context",
                "data": [ctx.dict() for ctx in contexts]
            }
            
            # Stream answer
            async for chunk in self.llm_service.generate_answer_stream(
                query=request.query,
                contexts=contexts,
                include_images=request.include_images
            ):
                yield {
                    "type": "answer",
                    "data": chunk
                }
            
            # Signal completion
            yield {
                "type": "done",
                "data": None
            }
            
        except Exception as e:
            logger.error(f"Error in streaming: {e}")
            yield {
                "type": "error",
                "data": str(e)
            }
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get status of all services"""
        try:
            status = {
                "clip_service": "healthy",
                "milvus_service": "healthy",
                "llm_service": "healthy"
            }
            
            # Check Milvus
            try:
                stats = self.milvus_service.get_collection_stats()
                status["milvus_entities"] = stats["num_entities"]
            except:
                status["milvus_service"] = "unhealthy"
            
            return status
            
        except Exception as e:
            logger.error(f"Error getting service status: {e}")
            return {"error": str(e)}


# Singleton instance
_rag_retriever = None

def get_rag_retriever() -> RAGRetriever:
    """Get or create RAG retriever singleton"""
    global _rag_retriever
    if _rag_retriever is None:
        _rag_retriever = RAGRetriever()
    return _rag_retriever