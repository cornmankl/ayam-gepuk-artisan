"""
API Key Manager for handling free API keys and rotation
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Optional
from pathlib import Path

class APIKeyManager:
    """Manages API keys from various free sources"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.community_keys = {}
        self.key_rotation_interval = config.get('community_keys', {}).get('rotation_interval', 3600)
        self.last_rotation = 0
        
    async def initialize(self):
        """Initialize API key management"""
        self.logger.info("Initializing API key manager...")
        
        # Load community keys
        await self._load_community_keys()
        
        # Setup rotation timer
        asyncio.create_task(self._rotation_timer())
        
    async def _load_community_keys(self):
        """Load community-shared API keys"""
        # Load from local cache
        cache_file = Path("api_keys_cache.json")
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    self.community_keys = json.load(f)
                self.logger.info("Loaded cached API keys")
            except Exception as e:
                self.logger.error(f"Failed to load key cache: {e}")
        
        # Fetch from community sources
        await self._fetch_community_keys()
        
    async def _fetch_community_keys(self):
        """Fetch API keys from community sources"""
        sources = self.config.get('community_keys', {}).get('sources', [])
        
        for source in sources:
            try:
                if source == "github_community_keys":
                    await self._fetch_github_keys()
                elif source == "discord_ai_communities":
                    await self._fetch_discord_keys()
            except Exception as e:
                self.logger.error(f"Failed to fetch keys from {source}: {e}")
    
    async def _fetch_github_keys(self):
        """Fetch keys from GitHub community repositories"""
        # This would implement fetching from community-maintained key lists
        # For demo purposes, using placeholder keys
        github_keys = {
            'huggingface': ['hf_demo1', 'hf_demo2'],
            'groq': ['gsk_demo1'],
            'deepseek': ['sk-deepseek-demo1']
        }
        
        for provider, keys in github_keys.items():
            if provider not in self.community_keys:
                self.community_keys[provider] = []
            self.community_keys[provider].extend(keys)
        
        self.logger.info("Fetched GitHub community keys")
    
    async def _fetch_discord_keys(self):
        """Fetch keys from Discord AI communities"""
        # Placeholder for Discord integration
        # In practice, this would connect to Discord bots that share keys
        discord_keys = {
            'openrouter': ['sk-or-discord1'],
            'groq': ['gsk-discord1']
        }
        
        for provider, keys in discord_keys.items():
            if provider not in self.community_keys:
                self.community_keys[provider] = []
            self.community_keys[provider].extend(keys)
        
        self.logger.info("Fetched Discord community keys")
    
    async def get_api_key(self, provider: str) -> Optional[str]:
        """Get an API key for the specified provider"""
        if provider in self.community_keys:
            keys = self.community_keys[provider]
            if keys:
                # Simple round-robin selection
                key = keys[int(time.time()) % len(keys)]
                return key
        
        return None
    
    async def _rotation_timer(self):
        """Timer for rotating API keys"""
        while True:
            await asyncio.sleep(self.key_rotation_interval)
            await self._rotate_keys()
    
    async def _rotate_keys(self):
        """Rotate API keys to fresh ones"""
        self.logger.info("Rotating API keys...")
        
        # Fetch fresh keys
        await self._fetch_community_keys()
        
        # Save to cache
        try:
            with open("api_keys_cache.json", 'w') as f:
                json.dump(self.community_keys, f)
        except Exception as e:
            self.logger.error(f"Failed to save key cache: {e}")
        
        self.last_rotation = time.time()
    
    async def validate_key(self, provider: str, key: str) -> bool:
        """Validate if an API key is working"""
        # This would implement actual validation logic
        # For now, return True for demo keys
        return key.startswith(('hf_', 'gsk_', 'sk-'))
    
    def get_free_service_info(self) -> Dict[str, Dict]:
        """Get information about free API services"""
        return self.config.get('free_services', {})