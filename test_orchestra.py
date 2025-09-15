#!/usr/bin/env python3
"""
Quick test script for AI Orchestra
"""

import asyncio
import sys
from orchestra.core.orchestrator import Orchestrator

async def test_basic_functionality():
    """Test basic orchestra functionality"""
    print("🎼 Testing AI Orchestra...")
    print("=" * 40)
    
    try:
        # Initialize orchestrator
        print("📦 Initializing orchestrator...")
        orchestrator = Orchestrator()
        await orchestrator.initialize()
        
        # Check status
        print("📊 Checking system status...")
        status = await orchestrator.get_status()
        
        print(f"✅ Active agents: {status['orchestra']['active_agents']}")
        print(f"✅ Available models: {len(status['orchestra']['available_models'])}")
        
        # Test single agent
        print("\n🤖 Testing single agent...")
        response = await orchestrator.process_request("Hello! Can you tell me what you are?")
        print(f"Response preview: {response[:100]}...")
        
        # Test multi-agent (if we have multiple agents)
        if len(orchestrator.agents) > 1:
            print("\n👥 Testing multi-agent collaboration...")
            agents = list(orchestrator.agents.keys())[:2]  # Use first 2 agents
            responses = await orchestrator.multi_agent_collaboration(
                "What is the future of AI?", 
                agents
            )
            print(f"Multi-agent responses from {len(responses)} agents")
        
        # Cleanup
        await orchestrator.shutdown()
        
        print("\n✅ All tests passed! AI Orchestra is working correctly.")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        if 'orchestrator' in locals():
            await orchestrator.shutdown()
        return False

async def main():
    """Run tests"""
    success = await test_basic_functionality()
    
    if success:
        print("\n🚀 Ready to launch! Try these commands:")
        print("   python main.py --web        # Web interface")
        print("   python main.py --interactive # CLI chat")
        print("   python main.py              # Demo mode")
        sys.exit(0)
    else:
        print("\n🔧 Please check the installation and try again.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())