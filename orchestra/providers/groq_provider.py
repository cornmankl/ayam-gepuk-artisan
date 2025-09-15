"""
Groq API Provider - Fast free inference
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any
from .base_provider import BaseProvider

class GroqProvider(BaseProvider):
    """Groq API provider for fast inference"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.api_base = config.get('api_base', 'https://api.groq.com/openai/v1')
        self.model_name = config.get('model_name', 'llama3-8b-8192')
        self.session = None
        self.api_key = None
        
    async def initialize(self):
        """Initialize the provider"""
        self.session = aiohttp.ClientSession()
        
        # Get API key
        self.api_key = await self._get_api_key()
        
        self.logger.info(f"Groq provider initialized for {self.model_name}")
    
    async def _get_api_key(self) -> str:
        """Get API key from free sources"""
        # Free Groq API keys (community shared or demo keys)
        community_keys = [
            # Placeholder for community keys - would be rotated
            "gsk_demo_key_placeholder",
        ]
        
        for key in community_keys:
            if await self._validate_key(key):
                return key
        
        # Auto-signup mechanism could be implemented here
        self.logger.info("No valid Groq API key found. Get free key at: https://console.groq.com/keys")
        return await self._try_auto_signup()
    
    async def _try_auto_signup(self) -> str:
        """Try to get a free API key through automated signup"""
        try:
            # This is a placeholder for automated signup logic
            # In practice, this would implement a headless browser signup
            # or use community-provided keys
            
            # For now, return None and provide instructions
            self.logger.info("Visit https://console.groq.com/keys for free API key (100 requests/day)")
            return None
        except Exception as e:
            self.logger.error(f"Auto-signup failed: {e}")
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
        """Generate response using Groq API"""
        if not self.session:
            await self.initialize()
        
        if not self.api_key:
            return "Info: Groq API key needed for fastest inference. Get free key at: https://console.groq.com/keys"
        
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
                timeout=aiohttp.ClientTimeout(total=30)  # Groq is very fast
            ) as response:
                
                if response.status == 429:
                    await asyncio.sleep(10)  # Shorter wait for Groq
                    return await self.generate(prompt, **kwargs)
                
                response.raise_for_status()
                result = await response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    return result['choices'][0]['message']['content'].strip()
                else:
                    return "No response generated"
                    
        except Exception as e:
            self.logger.error(f"Groq API error: {e}")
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