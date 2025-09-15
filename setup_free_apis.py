#!/usr/bin/env python3
"""
Setup script for acquiring free API keys automatically
"""

import asyncio
import aiohttp
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FreeAPISetup:
    """Automated setup for free API keys"""
    
    def __init__(self):
        self.api_keys = {}
        self.setup_info = {
            'huggingface': {
                'name': 'HuggingFace',
                'url': 'https://huggingface.co/join',
                'free_tier': 'Free inference API with rate limits',
                'instructions': 'Sign up and use inference API without key (limited)'
            },
            'groq': {
                'name': 'Groq',
                'url': 'https://console.groq.com/keys',
                'free_tier': '100 requests per day',
                'instructions': 'Sign up with email to get free API key'
            },
            'deepseek': {
                'name': 'DeepSeek',
                'url': 'https://platform.deepseek.com/api_keys',
                'free_tier': 'Free tier available',
                'instructions': 'Register for free API access'
            },
            'openrouter': {
                'name': 'OpenRouter',
                'url': 'https://openrouter.ai/keys',
                'free_tier': '$1 free credit',
                'instructions': 'Sign up to get $1 free credit'
            }
        }
    
    async def setup_all(self):
        """Setup all free API keys"""
        print("🔑 AI Orchestra - Free API Key Setup")
        print("=" * 50)
        
        for provider, info in self.setup_info.items():
            print(f"\n📋 {info['name']} Setup:")
            print(f"   URL: {info['url']}")
            print(f"   Free Tier: {info['free_tier']}")
            print(f"   Instructions: {info['instructions']}")
            
            # Try to get API key
            key = await self.try_get_key(provider)
            if key:
                self.api_keys[provider] = key
                print(f"   ✅ Got API key: {key[:10]}...")
            else:
                print(f"   ⚠️  Manual setup required")
        
        # Save keys to environment file
        await self.save_keys()
        
        # Show summary
        self.show_summary()
    
    async def try_get_key(self, provider):
        """Try to get API key automatically"""
        # This is where automated signup/key retrieval would happen
        # For now, we'll use demo keys or community keys
        
        demo_keys = {
            'huggingface': None,  # Can use without key
            'groq': None,         # Requires manual signup
            'deepseek': None,     # Requires manual signup
            'openrouter': None    # Requires manual signup
        }
        
        return demo_keys.get(provider)
    
    async def save_keys(self):
        """Save API keys to environment file"""
        if not self.api_keys:
            return
        
        env_content = "# AI Orchestra API Keys\n"
        env_content += "# Generated automatically - keep secure!\n\n"
        
        for provider, key in self.api_keys.items():
            env_var = f"{provider.upper()}_API_KEY"
            env_content += f"{env_var}={key}\n"
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print(f"\n💾 Saved {len(self.api_keys)} API keys to .env file")
    
    def show_summary(self):
        """Show setup summary"""
        print("\n📊 Setup Summary:")
        print("=" * 30)
        
        total_providers = len(self.setup_info)
        configured = len(self.api_keys)
        
        print(f"Total providers: {total_providers}")
        print(f"Configured: {configured}")
        print(f"Manual setup needed: {total_providers - configured}")
        
        if configured == 0:
            print("\n🛠️  Manual Setup Required:")
            print("1. Visit the URLs above to sign up for free API keys")
            print("2. Create a .env file with your keys:")
            print("   GROQ_API_KEY=your_groq_key")
            print("   DEEPSEEK_API_KEY=your_deepseek_key")
            print("   OPENROUTER_API_KEY=your_openrouter_key")
        else:
            print("\n✅ Some providers configured automatically!")
            print("🚀 You can now run: python main.py --web")
        
        print(f"\n💡 Don't worry - the system works without API keys!")
        print("   It will use free inference APIs and local models.")

async def main():
    """Main setup function"""
    setup = FreeAPISetup()
    await setup.setup_all()

if __name__ == "__main__":
    asyncio.run(main())