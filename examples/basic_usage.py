#!/usr/bin/env python3
"""
Basic usage examples for AI Orchestra
"""

import asyncio
import sys
import os

# Add parent directory to path to import orchestra
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestra.core.orchestrator import Orchestrator

async def single_agent_example():
    """Example of single agent usage"""
    print("🤖 Single Agent Example")
    print("=" * 30)
    
    orchestrator = Orchestrator()
    await orchestrator.initialize()
    
    # Simple question
    response = await orchestrator.process_request(
        "What is artificial intelligence and how does it work?"
    )
    print(f"Response: {response}\n")
    
    # Ask for specific agent
    response = await orchestrator.process_request(
        "Analyze the pros and cons of remote work",
        agent_type="analyst"
    )
    print(f"Analyst Response: {response}\n")
    
    await orchestrator.shutdown()

async def multi_agent_example():
    """Example of multi-agent collaboration"""
    print("🤖 Multi-Agent Collaboration Example")
    print("=" * 40)
    
    orchestrator = Orchestrator()
    await orchestrator.initialize()
    
    # Multi-agent task
    task = "Create a comprehensive plan for starting a sustainable energy company"
    agents = ["orchestrator", "specialist", "analyst", "creative"]
    
    print(f"Task: {task}")
    print(f"Agents: {', '.join(agents)}\n")
    
    responses = await orchestrator.multi_agent_collaboration(task, agents)
    
    for agent, response in responses.items():
        print(f"\n{agent.upper()}:")
        print("-" * len(agent))
        print(response[:300] + "..." if len(response) > 300 else response)
    
    await orchestrator.shutdown()

async def status_example():
    """Example of checking system status"""
    print("📊 System Status Example")
    print("=" * 30)
    
    orchestrator = Orchestrator()
    await orchestrator.initialize()
    
    status = await orchestrator.get_status()
    
    print(f"Active Agents: {status['orchestra']['active_agents']}")
    print(f"Available Models: {', '.join(status['orchestra']['available_models'])}")
    
    print("\nAgent Details:")
    for name, agent_status in status['agents'].items():
        print(f"  {name}: {agent_status['role']}")
        print(f"    Model: {agent_status['model']}")
        print(f"    Requests: {agent_status['request_count']}")
    
    print("\nRate Limits:")
    for provider, limits in status['rate_limits'].items():
        remaining = limits['remaining']
        max_requests = limits['max_requests']
        print(f"  {provider}: {remaining}/{max_requests} remaining")
    
    await orchestrator.shutdown()

async def main():
    """Run all examples"""
    print("🎼 AI Orchestra Examples")
    print("=" * 50)
    
    try:
        await single_agent_example()
        print("\n" + "="*50 + "\n")
        
        await multi_agent_example()
        print("\n" + "="*50 + "\n")
        
        await status_example()
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")
        print("💡 Make sure to run this from the project root directory!")

if __name__ == "__main__":
    asyncio.run(main())