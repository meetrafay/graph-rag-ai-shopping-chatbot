from fastapi import APIRouter, HTTPException, Depends
from api.models import ChatRequest, ChatResponse
from rag.hybrid_retrieval_pipline import HybridRetriever
from loguru import logger

router = APIRouter()

def get_retriever():
    try:
        retriever = HybridRetriever()
        return retriever
    except Exception as e:
        logger.error(f"Failed to initialize retriever: {e}")
        raise HTTPException(status_code=500, detail="Failed to initialize search system")

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, retriever: HybridRetriever = Depends(get_retriever)):
    try:
        # Validate input
        if not request.query or len(request.query.strip()) < 2:
            raise HTTPException(
                status_code=400, 
                detail="Query must be at least 2 characters long"
            )
        
        if not request.session_id:
            raise HTTPException(
                status_code=400, 
                detail="Session ID is required"
            )

        # Process query
        response = retriever.search(
            query=request.query.strip(),
            session_id=request.session_id
        )
        
        return ChatResponse(response=response)
    
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred processing your request. Please try again."
        )