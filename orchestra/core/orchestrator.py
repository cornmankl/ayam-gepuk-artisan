"""
Advanced AI Agent Orchestrator
Manages multiple AI agents and coordinates their interactions
"""

import asyncio
import yaml
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from .model_manager import ModelManager
from .agent import AIAgent
from ..utils.api_key_manager import APIKeyManager
from ..utils.rate_limiter import RateLimiter

class Orchestrator:
    """Main orchestrator for AI agent coordination"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self.model_manager = ModelManager(self.config['models'])
        self.api_key_manager = APIKeyManager(self.config.get('api_sources', {}))
        self.rate_limiter = RateLimiter()
        self.agents: Dict[str, AIAgent] = {}
        self.logger = self._setup_logging()
        
    def _load_config(self) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            self.logger.error(f"Config file {self.config_path} not found")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Return default configuration"""
        return {
            'orchestra': {'max_concurrent_agents': 5, 'timeout': 300},
            'models': {},
            'agents': {},
            'fallback': {'strategy': 'waterfall', 'priority': []}
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    async def initialize(self):
        """Initialize the orchestra system"""
        self.logger.info("Initializing AI Orchestra...")
        
        # Initialize model manager
        await self.model_manager.initialize()
        
        # Setup API keys
        await self.api_key_manager.initialize()
        
        # Create agents
        await self._create_agents()
        
        self.logger.info("Orchestra initialization complete")
    
    async def _create_agents(self):
        """Create AI agents based on configuration"""
        agent_configs = self.config.get('agents', {})
        
        for agent_name, agent_config in agent_configs.items():
            try:
                agent = AIAgent(
                    name=agent_name,
                    config=agent_config,
                    model_manager=self.model_manager,
                    api_key_manager=self.api_key_manager
                )
                await agent.initialize()
                self.agents[agent_name] = agent
                self.logger.info(f"Created agent: {agent_name}")
            except Exception as e:
                self.logger.error(f"Failed to create agent {agent_name}: {e}")
    
    async def process_request(self, request: str, agent_type: Optional[str] = None) -> str:
        """Process a request using the appropriate agent"""
        try:
            # Select agent
            agent = self._select_agent(agent_type)
            if not agent:
                return "No suitable agent available"
            
            # Check rate limits
            if not await self.rate_limiter.check_limit(agent.name):
                # Try fallback agent
                agent = self._get_fallback_agent(agent.name)
                if not agent:
                    return "Rate limit exceeded and no fallback available"
            
            # Process request
            response = await agent.process(request)
            return response
            
        except Exception as e:
            self.logger.error(f"Error processing request: {e}")
            return f"Error: {str(e)}"
    
    def _select_agent(self, agent_type: Optional[str] = None) -> Optional[AIAgent]:
        """Select the best agent for the task"""
        if agent_type and agent_type in self.agents:
            return self.agents[agent_type]
        
        # Default to orchestrator agent
        return self.agents.get('orchestrator', next(iter(self.agents.values()), None))
    
    def _get_fallback_agent(self, current_agent: str) -> Optional[AIAgent]:
        """Get a fallback agent when rate limited"""
        fallback_priority = self.config.get('fallback', {}).get('priority', [])
        
        for agent_name in fallback_priority:
            if agent_name != current_agent and agent_name in self.agents:
                return self.agents[agent_name]
        
        return None
    
    async def multi_agent_collaboration(self, task: str, agents: List[str]) -> Dict[str, str]:
        """Run a task across multiple agents collaboratively"""
        results = {}
        
        try:
            # Create tasks for each agent
            tasks = []
            for agent_name in agents:
                if agent_name in self.agents:
                    agent = self.agents[agent_name]
                    task_prompt = f"{task}\n\nRole: {agent.config.get('role', 'Assistant')}"
                    tasks.append(self._process_with_agent(agent, task_prompt, agent_name))
            
            # Execute tasks concurrently
            if tasks:
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                
                for i, (agent_name, response) in enumerate(zip(agents, responses)):
                    if isinstance(response, Exception):
                        results[agent_name] = f"Error: {str(response)}"
                    else:
                        results[agent_name] = response
            
        except Exception as e:
            self.logger.error(f"Multi-agent collaboration error: {e}")
            results['error'] = str(e)
        
        return results
    
    async def _process_with_agent(self, agent: AIAgent, task: str, agent_name: str) -> str:
        """Process task with specific agent"""
        try:
            return await agent.process(task)
        except Exception as e:
            return f"Agent {agent_name} error: {str(e)}"
    
    async def get_status(self) -> Dict[str, Any]:
        """Get orchestra status"""
        status = {
            'orchestra': {
                'active_agents': len(self.agents),
                'available_models': await self.model_manager.get_available_models()
            },
            'agents': {},
            'rate_limits': await self.rate_limiter.get_status()
        }
        
        for name, agent in self.agents.items():
            status['agents'][name] = await agent.get_status()
        
        return status
    
    async def shutdown(self):
        """Gracefully shutdown the orchestra"""
        self.logger.info("Shutting down AI Orchestra...")
        
        # Shutdown all agents
        for agent in self.agents.values():
            await agent.shutdown()
        
        # Cleanup resources
        await self.model_manager.cleanup()
        
        self.logger.info("Orchestra shutdown complete")