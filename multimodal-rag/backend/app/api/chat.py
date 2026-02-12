"""
Chat API endpoints for query processing and streaming
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
import logging
import json
from typing import AsyncGenerator

from app.models.schemas import QueryRequest, QueryResponse, ErrorResponse
from app.services.retriever import get_rag_retriever

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Process a query and return answer with context
    
    Args:
        request: Query request with parameters
        
    Returns:
        Query response with answer and retrieved context
    """
    try:
        logger.info(f"Received query: {request.query[:100]}...")
        
        retriever = get_rag_retriever()
        response = await retriever.retrieve_and_generate(request)
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.post("/query/stream")
async def query_stream(request: QueryRequest):
    """
    Stream query response
    
    Args:
        request: Query request
        
    Returns:
        Streaming response
    """
    try:
        logger.info(f"Received streaming query: {request.query[:100]}...")
        
        retriever = get_rag_retriever()
        
        async def generate() -> AsyncGenerator[str, None]:
            """Generate streaming response"""
            try:
                async for chunk in retriever.generate_stream(request):
                    yield f"data: {json.dumps(chunk)}\n\n"
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                error_data = {
                    "type": "error",
                    "data": str(e)
                }
                yield f"data: {json.dumps(error_data)}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
        
    except Exception as e:
        logger.error(f"Error in streaming endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Streaming failed: {str(e)}"
        )


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time chat
    
    Args:
        websocket: WebSocket connection
    """
    await websocket.accept()
    logger.info("WebSocket connection established")
    
    try:
        retriever = get_rag_retriever()
        
        while True:
            # Receive message
            data = await websocket.receive_text()
            message = json.loads(data)
            
            logger.info(f"WebSocket received: {message.get('query', '')[:100]}...")
            
            # Create request
            request = QueryRequest(
                query=message.get("query", ""),
                session_id=message.get("session_id"),
                top_k=message.get("top_k", 5),
                include_images=message.get("include_images", True),
                stream=True
            )
            
            # Send context first
            await websocket.send_text(json.dumps({
                "type": "start",
                "session_id": request.session_id
            }))
            
            # Stream response
            async for chunk in retriever.generate_stream(request):
                await websocket.send_text(json.dumps(chunk))
            
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "data": str(e)
            }))
        except:
            pass
        finally:
            await websocket.close()


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """
    Get chat history for a session
    (Placeholder - would need session storage implementation)
    
    Args:
        session_id: Session identifier
        
    Returns:
        Chat history
    """
    # This would require implementing session storage
    # For now, return empty history
    return {
        "session_id": session_id,
        "messages": [],
        "message": "History storage not yet implemented"
    }


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """
    Clear chat history for a session
    
    Args:
        session_id: Session identifier
        
    Returns:
        Success message
    """
    # Placeholder for history clearing
    return {
        "session_id": session_id,
        "message": "History cleared",
        "success": True
    }