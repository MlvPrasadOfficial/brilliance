import asyncio
from typing import Dict, Any, Optional
import json
from datetime import datetime


class WebSocketManager:
    """Manager for WebSocket connections and real-time updates"""
    
    def __init__(self, sio):
        self.sio = sio
        self.active_connections = set()
        
    async def connect(self, sid: str):
        """Handle new WebSocket connection"""
        self.active_connections.add(sid)
        await self.send_status(sid, "connected", "Connected to Agentic Brilliance")
        
    async def disconnect(self, sid: str):
        """Handle WebSocket disconnection"""
        self.active_connections.discard(sid)
        
    async def send_agent_update(self, sid: str, update: Dict[str, Any]):
        """Send agent status update to specific client"""
        await self.sio.emit('agent_update', update, room=sid)
        
    async def broadcast_agent_update(self, update: Dict[str, Any]):
        """Broadcast agent update to all connected clients"""
        await self.sio.emit('agent_update', update)
        
    async def send_status(self, sid: str, status: str, message: str):
        """Send status message to specific client"""
        await self.sio.emit('status', {
            'status': status,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }, room=sid)
        
    async def send_error(self, sid: str, error: str):
        """Send error message to specific client"""
        await self.sio.emit('error', {
            'error': error,
            'timestamp': datetime.now().isoformat()
        }, room=sid)
        
    async def send_progress(self, sid: str, agent_name: str, progress: float, message: str = ""):
        """Send progress update for an agent"""
        await self.sio.emit('progress', {
            'agent_name': agent_name,
            'progress': progress,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }, room=sid)
    
    async def send_result(self, sid: str, agent_name: str, result: Dict[str, Any]):
        """Send agent result to client"""
        await self.sio.emit('agent_result', {
            'agent_name': agent_name,
            'result': result,
            'timestamp': datetime.now().isoformat()
        }, room=sid)
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    async def notify_all_agents_complete(self, sid: str, final_result: Dict[str, Any]):
        """Notify that all agents have completed"""
        await self.sio.emit('all_complete', {
            'final_result': final_result,
            'timestamp': datetime.now().isoformat()
        }, room=sid)