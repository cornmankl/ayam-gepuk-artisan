"""
Model Manager for handling different AI providers and models
"""

import asyncio
import aiohttp
import logging
from typing import Dict, List, Optional, Any
from ..providers.huggingface_provider import HuggingFaceProvider
from ..providers.deepseek_provider import DeepSeekProvider
from ..providers.groq_provider import GroqProvider
from ..providers.openrouter_provider import OpenRouterProvider
from ..providers.local_provider import LocalProvider

class ModelManager:
    """Manages different AI model providers and handles failover"""
    
    def __init__(self, models_config: Dict):
        self.models_config = models_config
        self.providers = {}
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """Initialize all model providers"""
        self.logger.info("Initializing model providers...")
        
        for model_name, config in self.models_config.items():
            if not config.get('enabled', False):
                continue
                
            provider_type = config.get('provider')
            
            try:
                provider = self._create_provider(provider_type, config)
                if provider:
                    await provider.initialize()
                    self.providers[model_name] = provider
                    self.logger.info(f"Initialized {provider_type} provider for {model_name}")
            except Exception as e:
                self.logger.error(f"Failed to initialize {model_name}: {e}")
    
    def _create_provider(self, provider_type: str, config: Dict):
        """Create a provider instance based on type"""
        providers_map = {
            'huggingface': HuggingFaceProvider,
            'deepseek': DeepSeekProvider,
            'groq': GroqProvider,
            'openrouter': OpenRouterProvider,
            'local': LocalProvider
        }
        
        provider_class = providers_map.get(provider_type)
        if provider_class:
            return provider_class(config)
        else:
            self.logger.warning(f"Unknown provider type: {provider_type}")
            return None
    
    async def generate_response(self, model_name: str, prompt: str, **kwargs) -> str:
        """Generate response using specified model"""
        if model_name not in self.providers:
            raise ValueError(f"Model {model_name} not available")
        
        provider = self.providers[model_name]
        
        try:
            response = await provider.generate(prompt, **kwargs)
            return response
        except Exception as e:
            self.logger.error(f"Error generating response with {model_name}: {e}")
            raise
    
    async def get_available_models(self) -> List[str]:
        """Get list of available models"""
        available = []
        
        for model_name, provider in self.providers.items():
            if await provider.is_available():
                available.append(model_name)
        
        return available
    
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all providers"""
        health_status = {}
        
        for model_name, provider in self.providers.items():
            try:
                health_status[model_name] = await provider.health_check()
            except Exception as e:
                self.logger.error(f"Health check failed for {model_name}: {e}")
                health_status[model_name] = False
        
        return health_status
    
    async def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get information about a specific model"""
        if model_name not in self.providers:
            return {}
        
        provider = self.providers[model_name]
        config = self.models_config[model_name]
        
        return {
            'provider': config.get('provider'),
            'model_name': config.get('model_name'),
            'free_tier': config.get('free_tier', False),
            'rate_limit': config.get('rate_limit', 0),
            'available': await provider.is_available(),
            'health': await provider.health_check()
        }
    
    async def cleanup(self):
        """Cleanup all providers"""
        for provider in self.providers.values():
            try:
                await provider.cleanup()
            except Exception as e:
                self.logger.error(f"Error during provider cleanup: {e}")
        
        self.providers.clear()