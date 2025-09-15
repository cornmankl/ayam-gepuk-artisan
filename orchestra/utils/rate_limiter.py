"""
Rate Limiter for managing API request limits
"""

import asyncio
import time
import logging
from typing import Dict, Any
from collections import defaultdict, deque

class RateLimiter:
    """Rate limiter for API requests"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.request_history = defaultdict(deque)
        self.limits = {
            'huggingface': {'requests': 100, 'window': 3600},  # 100 per hour
            'groq': {'requests': 100, 'window': 86400},        # 100 per day
            'deepseek': {'requests': 200, 'window': 86400},    # 200 per day
            'openrouter': {'requests': 20, 'window': 3600},    # 20 per hour for free
            'local': {'requests': 1000, 'window': 3600}        # No real limit for local
        }
    
    async def check_limit(self, provider: str) -> bool:
        """Check if request is within rate limits"""
        current_time = time.time()
        
        # Get limits for provider
        limit_config = self.limits.get(provider, {'requests': 10, 'window': 3600})
        max_requests = limit_config['requests']
        window_size = limit_config['window']
        
        # Clean old requests outside window
        history = self.request_history[provider]
        while history and history[0] < current_time - window_size:
            history.popleft()
        
        # Check if under limit
        if len(history) < max_requests:
            history.append(current_time)
            return True
        else:
            self.logger.warning(f"Rate limit exceeded for {provider}")
            return False
    
    async def get_wait_time(self, provider: str) -> float:
        """Get time to wait before next request"""
        current_time = time.time()
        
        limit_config = self.limits.get(provider, {'requests': 10, 'window': 3600})
        window_size = limit_config['window']
        
        history = self.request_history[provider]
        if not history:
            return 0.0
        
        # Time until oldest request expires
        oldest_request = history[0]
        wait_time = max(0, oldest_request + window_size - current_time)
        
        return wait_time
    
    async def get_status(self) -> Dict[str, Any]:
        """Get rate limiting status"""
        current_time = time.time()
        status = {}
        
        for provider, limit_config in self.limits.items():
            history = self.request_history[provider]
            window_size = limit_config['window']
            max_requests = limit_config['requests']
            
            # Clean old requests
            while history and history[0] < current_time - window_size:
                history.popleft()
            
            current_requests = len(history)
            remaining = max(0, max_requests - current_requests)
            wait_time = await self.get_wait_time(provider)
            
            status[provider] = {
                'current_requests': current_requests,
                'max_requests': max_requests,
                'remaining': remaining,
                'window_size': window_size,
                'wait_time': wait_time,
                'rate_limited': remaining == 0
            }
        
        return status
    
    def set_custom_limit(self, provider: str, requests: int, window: int):
        """Set custom rate limits for a provider"""
        self.limits[provider] = {'requests': requests, 'window': window}
        self.logger.info(f"Set custom limit for {provider}: {requests} requests per {window} seconds")