"""
Web interface for AI Orchestra
"""

import asyncio
import json
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Dict, List
import logging

from ..core.orchestrator import Orchestrator

class ChatRequest(BaseModel):
    message: str
    agent_type: str = None

class MultiAgentRequest(BaseModel):
    task: str
    agents: List[str]

app = FastAPI(title="AI Orchestra", description="Advanced AI Agent Orchestration System")

# Setup templates and static files
templates = Jinja2Templates(directory="orchestra/web/templates")
app.mount("/static", StaticFiles(directory="orchestra/web/static"), name="static")

# Global orchestrator instance
orchestrator = None
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    """Initialize the orchestrator on startup"""
    global orchestrator
    if orchestrator is None:
        try:
            orchestrator = Orchestrator()
            await orchestrator.initialize()
            logger.info("Orchestra web interface started")
        except Exception as e:
            logger.error(f"Failed to initialize orchestra: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global orchestrator
    if orchestrator:
        await orchestrator.shutdown()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Main dashboard"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/status")
async def get_status():
    """Get orchestra status"""
    if not orchestrator:
        return {"error": "Orchestra not initialized"}
    
    try:
        status = await orchestrator.get_status()
        return status
    except Exception as e:
        return {"error": str(e)}

@app.post("/chat")
async def chat(request: ChatRequest):
    """Single agent chat endpoint"""
    if not orchestrator:
        return {"error": "Orchestra not initialized"}
    
    try:
        response = await orchestrator.process_request(
            request.message, 
            request.agent_type
        )
        return {"response": response}
    except Exception as e:
        return {"error": str(e)}

@app.post("/multi-agent")
async def multi_agent_chat(request: MultiAgentRequest):
    """Multi-agent collaboration endpoint"""
    if not orchestrator:
        return {"error": "Orchestra not initialized"}
    
    try:
        responses = await orchestrator.multi_agent_collaboration(
            request.task,
            request.agents
        )
        return {"responses": responses}
    except Exception as e:
        return {"error": str(e)}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time communication"""
    await websocket.accept()
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "chat":
                response = await orchestrator.process_request(
                    message_data.get("message", ""),
                    message_data.get("agent_type")
                )
                await websocket.send_text(json.dumps({
                    "type": "response",
                    "content": response
                }))
            
            elif message_data.get("type") == "status":
                status = await orchestrator.get_status()
                await websocket.send_text(json.dumps({
                    "type": "status",
                    "content": status
                }))
                
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")

@app.get("/agents")
async def get_agents():
    """Get available agents"""
    if not orchestrator:
        return {"error": "Orchestra not initialized"}
    
    try:
        agents = {}
        for name, agent in orchestrator.agents.items():
            agents[name] = {
                "name": name,
                "role": agent.role,
                "model": agent.model_name
            }
        return {"agents": agents}
    except Exception as e:
        return {"error": str(e)}

@app.get("/models")
async def get_models():
    """Get available models"""
    if not orchestrator:
        return {"error": "Orchestra not initialized"}
    
    try:
        models = await orchestrator.model_manager.get_available_models()
        return {"models": models}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)