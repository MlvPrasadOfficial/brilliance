from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional

router = APIRouter()


class AgentRequest(BaseModel):
    agent_name: str
    input_data: Dict[str, Any]
    
    
class WorkflowRequest(BaseModel):
    query: str
    file_path: Optional[str] = None
    export_format: str = "json"


@router.post("/agents/execute")
async def execute_workflow(request: WorkflowRequest) -> Dict[str, Any]:
    """Execute the complete agent workflow"""
    
    try:
        from main import app
        workflow = app.state.workflow
        
        result = await workflow.execute(
            query=request.query,
            file_path=request.file_path,
            export_format=request.export_format
        )
        
        return {
            "success": result.get("success", False),
            "result": result.get("final_output", {}),
            "selected_path": result.get("selected_path", ""),
            "errors": result.get("errors", [])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/agents/status")
async def get_agents_status() -> Dict[str, Any]:
    """Get status of all agents"""
    
    agents = [
        "Data Agent",
        "Profile Agent", 
        "Planning Agent",
        "Visualization Agent",
        "Insights Agent",
        "Critique Agent",
        "Debate Agent",
        "Export Agent"
    ]
    
    return {
        "agents": agents,
        "total": len(agents),
        "status": "ready",
        "workflow": "configured"
    }


@router.get("/agents/{agent_name}")
async def get_agent_info(agent_name: str) -> Dict[str, Any]:
    """Get information about a specific agent"""
    
    agent_info = {
        "data": {
            "description": "Handles data upload and processing",
            "capabilities": ["File validation", "Pinecone connection", "LLM connection", "Embedding generation"]
        },
        "profile": {
            "description": "Analyzes data and creates insights profile",
            "capabilities": ["Data profiling", "Statistical analysis", "Quality assessment"]
        },
        "planning": {
            "description": "Decides between visualization or insights path",
            "capabilities": ["Query analysis", "Intent detection", "Routing decision"]
        },
        "visualization": {
            "description": "Creates data visualizations",
            "capabilities": ["Chart selection", "Data preparation", "Configuration generation"]
        },
        "insights": {
            "description": "Generates analytical insights",
            "capabilities": ["Statistical analysis", "Pattern detection", "Recommendations"]
        },
        "critique": {
            "description": "Critiques previous agent's output",
            "capabilities": ["Quality assessment", "Improvement suggestions", "Validation"]
        },
        "debate": {
            "description": "Synthesizes final response through debate",
            "capabilities": ["Response synthesis", "Conflict resolution", "Enhancement"]
        },
        "export": {
            "description": "Exports results in various formats",
            "capabilities": ["JSON export", "CSV export", "HTML export", "Markdown export"]
        }
    }
    
    agent_key = agent_name.lower().replace(" agent", "").replace("_", "")
    
    if agent_key not in agent_info:
        raise HTTPException(status_code=404, detail=f"Agent {agent_name} not found")
    
    return {
        "name": agent_name,
        "info": agent_info[agent_key]
    }