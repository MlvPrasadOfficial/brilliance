from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import socketio
import uvicorn
from typing import Optional
import asyncio
import os
from dotenv import load_dotenv

from core.config import settings
from api.routes import upload, chat, agents
from services.websocket_manager import WebSocketManager
from agents.workflow import create_agent_workflow

load_dotenv()

# Create FastAPI app
app = FastAPI(title="Agentic Brilliance API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*'
)
socket_app = socketio.ASGIApp(sio, app)

# WebSocket manager
ws_manager = WebSocketManager(sio)

# Include routers
app.include_router(upload.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(agents.router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("Starting Agentic Brilliance Backend...")
    # Initialize agent workflow
    workflow = create_agent_workflow()
    app.state.workflow = workflow
    app.state.ws_manager = ws_manager
    print("Backend started successfully!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("Shutting down backend...")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Agentic Brilliance API",
        "version": "1.0.0",
        "status": "online"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "api": "online",
            "websocket": "online",
            "agents": "online"
        }
    }

@sio.event
async def connect(sid, environ):
    """Handle WebSocket connection"""
    print(f"Client {sid} connected")
    await sio.emit('connected', {'message': 'Connected to Agentic Brilliance'}, room=sid)

@sio.event
async def disconnect(sid):
    """Handle WebSocket disconnection"""
    print(f"Client {sid} disconnected")

@sio.event
async def agent_request(sid, data):
    """Handle agent execution requests via WebSocket"""
    try:
        workflow = app.state.workflow
        ws_manager = app.state.ws_manager
        
        # Execute agent workflow with real-time updates
        result = await workflow.execute(
            data.get('message'),
            data.get('file_path'),
            callback=lambda update: asyncio.create_task(
                ws_manager.send_agent_update(sid, update)
            )
        )
        
        await sio.emit('agent_complete', result, room=sid)
    except Exception as e:
        await sio.emit('agent_error', {'error': str(e)}, room=sid)

if __name__ == "__main__":
    uvicorn.run(
        "main:socket_app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=False
    )