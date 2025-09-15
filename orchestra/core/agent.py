"""
AI Agent class for individual agent management
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime

class AIAgent:
    """Individual AI agent with specific role and capabilities"""
    
    def __init__(self, name: str, config: Dict, model_manager, api_key_manager):
        self.name = name
        self.config = config
        self.model_manager = model_manager
        self.api_key_manager = api_key_manager
        self.logger = logging.getLogger(f"Agent-{name}")
        self.model_name = config.get('model', 'qwen')
        self.role = config.get('role', 'Assistant')
        self.max_tokens = config.get('max_tokens', 2048)
        self.temperature = config.get('temperature', 0.7)
        self.is_active = False
        self.request_count = 0
        self.last_request = None
        
    async def initialize(self):
        """Initialize the agent"""
        self.logger.info(f"Initializing agent {self.name} with role: {self.role}")
        self.is_active = True
        
    async def process(self, request: str) -> str:
        """Process a request using the agent's model"""
        if not self.is_active:
            raise Exception(f"Agent {self.name} is not active")
        
        self.request_count += 1
        self.last_request = datetime.now()
        
        try:
            # Build the prompt with role context
            full_prompt = self._build_prompt(request)
            
            # Generate response using model manager
            response = await self.model_manager.generate_response(
                model_name=self.model_name,
                prompt=full_prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            self.logger.info(f"Agent {self.name} processed request successfully")
            return response
            
        except Exception as e:
            self.logger.error(f"Agent {self.name} processing error: {e}")
            raise
    
    def _build_prompt(self, request: str) -> str:
        """Build a prompt with role context"""
        role_context = f"You are an AI assistant with the role: {self.role}\n\n"
        
        # Add specific instructions based on role
        if "orchestrator" in self.name.lower():
            role_context += """As the orchestrator, you coordinate tasks and delegate to other agents when needed.
You should analyze the request and determine the best approach or which specialist might be needed.\n\n"""
        elif "specialist" in self.name.lower():
            role_context += """As a specialist, you provide domain-specific expertise and detailed analysis.
Focus on accuracy and comprehensive coverage of the topic.\n\n"""
        elif "analyst" in self.name.lower():
            role_context += """As an analyst, you focus on data analysis, insights, and logical reasoning.
Provide structured, evidence-based responses.\n\n"""
        elif "creative" in self.name.lower():
            role_context += """As a creative agent, you generate innovative ideas and creative content.
Think outside the box and provide imaginative solutions.\n\n"""
        
        return role_context + f"Request: {request}"
    
    async def get_status(self) -> Dict[str, Any]:
        """Get agent status information"""
        model_info = await self.model_manager.get_model_info(self.model_name)
        
        return {
            'name': self.name,
            'role': self.role,
            'model': self.model_name,
            'is_active': self.is_active,
            'request_count': self.request_count,
            'last_request': self.last_request.isoformat() if self.last_request else None,
            'model_info': model_info
        }
    
    async def shutdown(self):
        """Shutdown the agent"""
        self.logger.info(f"Shutting down agent {self.name}")
        self.is_active = False