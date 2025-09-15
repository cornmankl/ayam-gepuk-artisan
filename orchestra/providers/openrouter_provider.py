"""
OpenRouter API Provider - Access to free models
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any
from .base_provider import BaseProvider

class OpenRouterProvider(BaseProvider):
    """OpenRouter API provider for free model access"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.api_base = config.get('api_base', 'https://openrouter.ai/api/v1')
        self.model_name = config.get('model_name', 'meta-llama/llama-3.1-8b-instruct:free')
        self.session = None
        self.api_key = None
        
    async def initialize(self):
        """Initialize the provider"""
        self.session = aiohttp.ClientSession()
        
        # Get API key
        self.api_key = await self._get_api_key()
        
        self.logger.info(f"OpenRouter provider initialized for {self.model_name}")
    
    async def _get_api_key(self) -> str:
        """Get API key from free sources"""
        # Community keys for OpenRouter
        community_keys = [
            # These would be community-shared keys
            "sk-or-demo-key-placeholder",
        ]
        
        for key in community_keys:
            if await self._validate_key(key):
                return key
        
        self.logger.info("No valid OpenRouter API key found. Get free $1 credit at: https://openrouter.ai/keys")
        return None
    
    async def _validate_key(self, key: str) -> bool:
        """Validate API key"""
        try:
            headers = {
                'Authorization': f'Bearer {key}',
                'Content-Type': 'application/json',
                'HTTP-Referer': 'https://github.com/cornmankl/ayam-gepuk-artisan',
                'X-Title': 'AI Orchestra'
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
        """Generate response using OpenRouter API"""
        if not self.session:
            await self.initialize()
        
        if not self.api_key:
            return "Info: OpenRouter API key needed. Get free $1 credit at: https://openrouter.ai/keys"
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'https://github.com/cornmankl/ayam-gepuk-artisan',
            'X-Title': 'AI Orchestra'
        }
        
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": kwargs.get('max_tokens', 2048),
            "temperature": kwargs.get('temperature', 0.7)
        }
        
        try:
            async with self.session.post(
                f"{self.api_base}/chat/completions",
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                
                if response.status == 429:
                    await asyncio.sleep(30)
                    return await self.generate(prompt, **kwargs)
                
                response.raise_for_status()
                result = await response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    return result['choices'][0]['message']['content'].strip()
                else:
                    return "No response generated"
                    
        except Exception as e:
            self.logger.error(f"OpenRouter API error: {e}")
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