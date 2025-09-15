"""
Base provider class for all AI model providers
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseProvider(ABC):
    """Abstract base class for AI model providers"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    async def initialize(self):
        """Initialize the provider"""
        pass
    
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate response from the model"""
        pass
    
    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the provider is available"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Perform health check"""
        pass
    
    @abstractmethod
    async def cleanup(self):
        """Cleanup resources"""
        pass