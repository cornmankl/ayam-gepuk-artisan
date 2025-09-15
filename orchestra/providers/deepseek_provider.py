"""
DeepSeek API Provider
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any
from .base_provider import BaseProvider

class DeepSeekProvider(BaseProvider):
    """DeepSeek API provider"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.api_base = config.get('api_base', 'https://api.deepseek.com/v1')
        self.model_name = config.get('model_name', 'deepseek-r1')
        self.session = None
        self.api_key = None
        
    async def initialize(self):
        """Initialize the provider"""
        self.session = aiohttp.ClientSession()
        
        # Get API key from various sources
        self.api_key = await self._get_api_key()
        
        self.logger.info(f"DeepSeek provider initialized for {self.model_name}")
    
    async def _get_api_key(self) -> str:
        """Get API key from free sources"""
        # Community keys or free trial keys
        community_keys = [
            # Placeholder for community-shared keys
            "sk-deepseek-demo-key",
        ]
        
        for key in community_keys:
            if await self._validate_key(key):
                return key
        
        # Instructions for getting free API key
        self.logger.info("No valid DeepSeek API key found. Get free key at: https://platform.deepseek.com/api_keys")
        return None
    
    async def _validate_key(self, key: str) -> bool:
        """Validate API key"""
        try:
            headers = {
                'Authorization': f'Bearer {key}',
                'Content-Type': 'application/json'
            }
            
            async with self.session.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": self.model_name,
                    "messages": [{"role": "user", "content": "test"}],
                    "max_tokens": 5
                },
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                return response.status == 200
        except:
            return False
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using DeepSeek API"""
        if not self.session:
            await self.initialize()
        
        if not self.api_key:
            return "Error: DeepSeek API key required. Get free key at: https://platform.deepseek.com/api_keys"
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": kwargs.get('max_tokens', 2048),
            "temperature": kwargs.get('temperature', 0.7),
            "stream": False
        }
        
        try:
            async with self.session.post(
                f"{self.api_base}/chat/completions",
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                
                if response.status == 429:
                    await asyncio.sleep(60)
                    return await self.generate(prompt, **kwargs)
                
                response.raise_for_status()
                result = await response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    return result['choices'][0]['message']['content'].strip()
                else:
                    return "No response generated"
                    
        except Exception as e:
            self.logger.error(f"DeepSeek API error: {e}")
            return f"Error: Unable to generate response - {str(e)}"
    
    async def is_available(self) -> bool:
        """Check if the provider is available"""
        return self.api_key is not None
    
    async def health_check(self) -> bool:
        """Perform health check"""
        if not self.api_key:
            return False
        
        try:
            test_response = await self.generate("Hello", max_tokens=10)
            return len(test_response) > 0 and not test_response.startswith("Error:")
        except:
            return False
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()