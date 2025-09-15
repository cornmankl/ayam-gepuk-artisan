"""
HuggingFace API Provider with free inference API
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any
from .base_provider import BaseProvider

class HuggingFaceProvider(BaseProvider):
    """HuggingFace Inference API provider"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.api_base = config.get('api_base', 'https://api-inference.huggingface.co/models')
        self.model_name = config.get('model_name', 'Qwen/Qwen2.5-72B-Instruct')
        self.headers = {
            'Content-Type': 'application/json'
        }
        self.session = None
        
    async def initialize(self):
        """Initialize the provider"""
        self.session = aiohttp.ClientSession()
        
        # Try to get API key from various sources
        api_key = await self._get_api_key()
        if api_key:
            self.headers['Authorization'] = f'Bearer {api_key}'
        
        self.logger.info(f"HuggingFace provider initialized for {self.model_name}")
    
    async def _get_api_key(self) -> str:
        """Get API key from various free sources"""
        # Try community keys first
        community_keys = [
            # These would be rotated community keys or demo keys
            "hf_demo_key_placeholder",  # Placeholder - would be replaced with actual rotation
        ]
        
        for key in community_keys:
            if await self._validate_key(key):
                return key
        
        # Return None to use free tier without auth (limited but functional)
        self.logger.info("Using HuggingFace free tier without authentication")
        return None
    
    async def _validate_key(self, key: str) -> bool:
        """Validate if API key works"""
        try:
            headers = {'Authorization': f'Bearer {key}'}
            async with self.session.get(
                f"{self.api_base}/{self.model_name}",
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                return response.status == 200
        except:
            return False
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using HuggingFace API"""
        if not self.session:
            await self.initialize()
        
        url = f"{self.api_base}/{self.model_name}"
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": kwargs.get('max_tokens', 512),
                "temperature": kwargs.get('temperature', 0.7),
                "return_full_text": False,
                "do_sample": True
            }
        }
        
        try:
            async with self.session.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                
                if response.status == 503:
                    # Model is loading, wait and retry
                    await asyncio.sleep(20)
                    return await self.generate(prompt, **kwargs)
                
                if response.status == 429:
                    # Rate limited, wait and retry
                    await asyncio.sleep(60)
                    return await self.generate(prompt, **kwargs)
                
                response.raise_for_status()
                result = await response.json()
                
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', '').strip()
                elif isinstance(result, dict):
                    return result.get('generated_text', '').strip()
                else:
                    return str(result)
                    
        except Exception as e:
            self.logger.error(f"HuggingFace API error: {e}")
            return f"Error: Unable to generate response - {str(e)}"
    
    async def is_available(self) -> bool:
        """Check if the provider is available"""
        try:
            if not self.session:
                await self.initialize()
            
            async with self.session.get(
                f"{self.api_base}/{self.model_name}",
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                return response.status in [200, 503]  # 503 means model is loading
        except:
            return False
    
    async def health_check(self) -> bool:
        """Perform health check"""
        try:
            test_response = await self.generate("Hello", max_tokens=10)
            return len(test_response) > 0 and not test_response.startswith("Error:")
        except:
            return False
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()