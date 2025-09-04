from typing import Dict, Any, Optional, Callable
from abc import ABC, abstractmethod
from langchain.agents import AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage
import asyncio
from datetime import datetime

class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str):
        self.name = name
        self.status = "pending"
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.start_time = None
        self.end_time = None
        
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any], callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Execute the agent's main task"""
        pass
    
    async def update_status(self, status: str, message: str = "", callback: Optional[Callable] = None):
        """Update agent status and notify via callback"""
        self.status = status
        update = {
            "agent_name": self.name,
            "status": status,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        
        if callback:
            await callback(update)
    
    def get_execution_time(self) -> Optional[float]:
        """Get the execution time in seconds"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None
    
    async def pre_execute(self, callback: Optional[Callable] = None):
        """Pre-execution hook"""
        self.start_time = datetime.now()
        await self.update_status("processing", f"Starting {self.name}...", callback)
    
    async def post_execute(self, success: bool, callback: Optional[Callable] = None):
        """Post-execution hook"""
        self.end_time = datetime.now()
        status = "completed" if success else "error"
        message = f"{self.name} {'completed successfully' if success else 'encountered an error'}"
        await self.update_status(status, message, callback)
    
    def clear_memory(self):
        """Clear the agent's memory"""
        self.memory.clear()