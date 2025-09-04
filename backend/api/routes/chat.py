from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

router = APIRouter()


class ChatMessage(BaseModel):
    message: str
    history: List[Dict[str, str]] = []


@router.post("/chat")
async def chat_endpoint(chat_message: ChatMessage) -> Dict[str, Any]:
    """Handle chat requests"""
    
    try:
        # Get the workflow from app state (will be set in main.py)
        from main import app
        workflow = app.state.workflow
        
        # Execute workflow with the query
        result = await workflow.execute(
            query=chat_message.message,
            file_path=None  # Will use previously uploaded file
        )
        
        # Extract response from final synthesis
        response = result.get("final_output", {}).get("synthesis", "I'm processing your request...")
        agent_type = result.get("selected_path", "insights")
        
        return {
            "success": True,
            "response": response,
            "agent_type": agent_type,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))