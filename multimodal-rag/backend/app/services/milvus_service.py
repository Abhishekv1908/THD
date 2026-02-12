"""
Milvus Service for vector database operations
Handles connection, indexing, and similarity search
"""

from pymilvus import (
    connections,
    Collection,
    CollectionSchema,
    FieldSchema,
    DataType,
    utility
)
from typing import List, Dict, Any, Optional, Tuple
import logging
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)


class MilvusService:
    """Service for Milvus vector database operations"""
    
    def __init__(self):
        """Initialize Milvus connection"""
        self.collection_name = settings.COLLECTION_NAME
        self.collection = None
        self._connect()
        self._init_collection()
    
    def _connect(self):
        """Establish connection to Milvus"""
        try:
            connections.connect(
                alias="default",
                host=settings.MILVUS_HOST,
                port=settings.MILVUS_PORT,
                user=settings.MILVUS_USER,
                password=settings.MILVUS_PASSWORD
            )
            logger.info(f"Connected to Milvus at {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
        except Exception as e:
            logger.error(f"Failed to connect to Milvus: {e}")
            raise
    
    def _init_collection(self):
        """Initialize or load collection"""
        try:
            if utility.has_collection(self.collection_name):
                logger.info(f"Loading existing collection: {self.collection_name}")
                self.collection = Collection(self.collection_name)
            else:
                logger.info(f"Creating new collection: {self.collection_name}")
                self._create_collection()
            
            # Load collection into memory
            self.collection.load()
            logger.info(f"Collection {self.collection_name} loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize collection: {e}")
            raise
    
    def _create_collection(self):
        """Create new collection with schema"""
        try:
            # Define fields
            fields = [
                FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, max_length=100),
                FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=settings.VECTOR_DIM),
                FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
                FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=500),
                FieldSchema(name="page_number", dtype=DataType.INT64),
                FieldSchema(name="chunk_id", dtype=DataType.INT64),
                FieldSchema(name="content_type", dtype=DataType.VARCHAR, max_length=50),
                FieldSchema(name="image_path", dtype=DataType.VARCHAR, max_length=500),
                FieldSchema(name="metadata", dtype=DataType.JSON),
            ]
            
            # Create schema
            schema = CollectionSchema(
                fields=fields,
                description="Multimodal RAG document collection"
            )
            
            # Create collection
            self.collection = Collection(
                name=self.collection_name,
                schema=schema
            )
            
            # Create index
            self._create_index()
            
            logger.info(f"Collection {self.collection_name} created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise
    
    def _create_index(self):
        """Create vector index for efficient search"""
        try:
            index_params = {
                "metric_type": settings.METRIC_TYPE,
                "index_type": settings.INDEX_TYPE,
                "params": {"nlist": settings.NLIST}
            }
            
            self.collection.create_index(
                field_name="embedding",
                index_params=index_params
            )
            
            logger.info(f"Index created: {settings.INDEX_TYPE}")
            
        except Exception as e:
            logger.error(f"Failed to create index: {e}")
            raise
    
    def insert_documents(
        self,
        embeddings: List[np.ndarray],
        texts: List[str],
        sources: List[str],
        page_numbers: List[int],
        chunk_ids: List[int],
        content_types: List[str],
        image_paths: List[Optional[str]],
        metadata: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Insert documents into collection
        
        Args:
            embeddings: List of embedding vectors
            texts: List of text contents
            sources: List of source document names
            page_numbers: List of page numbers
            chunk_ids: List of chunk IDs
            content_types: List of content types
            image_paths: List of image paths (can be None)
            metadata: List of metadata dictionaries
            ids: Optional list of custom IDs
            
        Returns:
            List of inserted IDs
        """
        try:
            # Generate IDs if not provided
            if ids is None:
                ids = [f"{sources[i]}_{page_numbers[i]}_{chunk_ids[i]}" 
                       for i in range(len(embeddings))]
            
            # Prepare data
            data = [
                ids,
                embeddings,
                texts,
                sources,
                page_numbers,
                chunk_ids,
                content_types,
                [img if img else "" for img in image_paths],
                metadata
            ]
            
            # Insert data
            insert_result = self.collection.insert(data)
            self.collection.flush()
            
            logger.info(f"Inserted {len(ids)} documents into collection")
            return insert_result.primary_keys
            
        except Exception as e:
            logger.error(f"Failed to insert documents: {e}")
            raise
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        filter_expr: Optional[str] = None,
        output_fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar vectors
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter_expr: Optional filter expression
            output_fields: Fields to include in results
            
        Returns:
            List of search results with scores
        """
        try:
            # Default output fields
            if output_fields is None:
                output_fields = [
                    "text", "source", "page_number", "chunk_id",
                    "content_type", "image_path", "metadata"
                ]
            
            # Search parameters
            search_params = {
                "metric_type": settings.METRIC_TYPE,
                "params": {"nprobe": 16}
            }
            
            # Execute search
            results = self.collection.search(
                data=[query_embedding.tolist()],
                anns_field="embedding",
                param=search_params,
                limit=top_k,
                expr=filter_expr,
                output_fields=output_fields
            )
            
            # Format results
            formatted_results = []
            for hits in results:
                for hit in hits:
                    result = {
                        "id": hit.id,
                        "score": float(hit.score),
                        **hit.entity
                    }
                    formatted_results.append(result)
            
            logger.info(f"Found {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    def hybrid_search(
        self,
        query_embedding: np.ndarray,
        text_query: Optional[str] = None,
        top_k: int = 5,
        rerank: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining vector and keyword search
        
        Args:
            query_embedding: Query vector
            text_query: Optional text query for keyword matching
            top_k: Number of results
            rerank: Whether to rerank results
            
        Returns:
            List of hybrid search results
        """
        try:
            # Vector search
            vector_results = self.search(
                query_embedding=query_embedding,
                top_k=top_k * 2  # Get more candidates for reranking
            )
            
            # Apply text filtering if provided
            if text_query and rerank:
                # Simple keyword matching for reranking
                keywords = set(text_query.lower().split())
                for result in vector_results:
                    text = result.get("text", "").lower()
                    keyword_matches = sum(1 for kw in keywords if kw in text)
                    # Boost score based on keyword matches
                    result["score"] = result["score"] * (1 + 0.1 * keyword_matches)
                
                # Re-sort by adjusted scores
                vector_results.sort(key=lambda x: x["score"], reverse=True)
            
            # Return top k results
            return vector_results[:top_k]
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            raise
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        try:
            stats = {
                "name": self.collection_name,
                "num_entities": self.collection.num_entities,
                "schema": str(self.collection.schema),
                "indexes": [idx.to_dict() for idx in self.collection.indexes]
            }
            return stats
        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            raise
    
    def delete_by_ids(self, ids: List[str]):
        """Delete documents by IDs"""
        try:
            expr = f'id in {ids}'
            self.collection.delete(expr)
            self.collection.flush()
            logger.info(f"Deleted {len(ids)} documents")
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            raise
    
    def clear_collection(self):
        """Clear all data from collection"""
        try:
            self.collection.drop()
            self._init_collection()
            logger.info("Collection cleared and reinitialized")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")
            raise
    
    def close(self):
        """Close Milvus connection"""
        try:
            if self.collection:
                self.collection.release()
            connections.disconnect("default")
            logger.info("Milvus connection closed")
        except Exception as e:
            logger.error(f"Error closing connection: {e}")


# Singleton instance
_milvus_service = None

def get_milvus_service() -> MilvusService:
    """Get or create Milvus service singleton"""
    global _milvus_service
    if _milvus_service is None:
        _milvus_service = MilvusService()
    return _milvus_service