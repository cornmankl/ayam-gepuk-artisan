#!/usr/bin/env python3
"""
AI Orchestra - Advanced AI Agent Orchestration System
Main entry point for the application
"""

import asyncio
import argparse
import logging
from orchestra.core.orchestrator import Orchestrator

def setup_logging(level=logging.INFO):
    """Setup logging configuration"""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('orchestra.log')
        ]
    )

async def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(description='AI Orchestra - Advanced AI Agent System')
    parser.add_argument('--config', default='config.yaml', help='Configuration file path')
    parser.add_argument('--web', action='store_true', help='Start web interface')
    parser.add_argument('--interactive', action='store_true', help='Start interactive CLI')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.debug else logging.INFO
    setup_logging(log_level)
    
    logger = logging.getLogger(__name__)
    logger.info("Starting AI Orchestra...")
    
    try:
        # Initialize orchestrator
        orchestrator = Orchestrator(args.config)
        await orchestrator.initialize()
        
        if args.web:
            # Start web interface
            logger.info("Starting web interface...")
            import uvicorn
            from orchestra.web.app import app
            # Store orchestrator globally for web app
            import orchestra.web.app as web_app
            web_app.orchestrator = orchestrator
            uvicorn.run(app, host="0.0.0.0", port=8000)
            
        elif args.interactive:
            # Start interactive CLI
            await interactive_mode(orchestrator)
            
        else:
            # Default: show status and run demo
            await demo_mode(orchestrator)
            
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    except Exception as e:
        logger.error(f"Application error: {e}")
    finally:
        if 'orchestrator' in locals():
            await orchestrator.shutdown()
        logger.info("AI Orchestra shutdown complete")

async def interactive_mode(orchestrator):
    """Interactive command-line interface"""
    print("\n🎼 Welcome to AI Orchestra Interactive Mode!")
    print("Type 'help' for commands, 'quit' to exit\n")
    
    while True:
        try:
            user_input = input("🤖 > ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            elif user_input.lower() == 'help':
                print_help()
            elif user_input.lower() == 'status':
                status = await orchestrator.get_status()
                print_status(status)
            elif user_input.lower().startswith('agents'):
                agents = list(orchestrator.agents.keys())
                print(f"Available agents: {', '.join(agents)}")
            elif user_input.lower().startswith('multi'):
                await multi_agent_demo(orchestrator)
            elif user_input:
                response = await orchestrator.process_request(user_input)
                print(f"\n💬 Response: {response}\n")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {e}")

def print_help():
    """Print help information"""
    print("""
Available commands:
  help        - Show this help message
  status      - Show orchestra status
  agents      - List available agents
  multi       - Run multi-agent collaboration demo
  quit/exit   - Exit the application
  
Or just type any message to chat with the AI agents!
    """)

def print_status(status):
    """Print formatted status information"""
    print("\n📊 Orchestra Status:")
    print(f"  Active Agents: {status['orchestra']['active_agents']}")
    print(f"  Available Models: {', '.join(status['orchestra']['available_models'])}")
    
    print("\n🤖 Agents:")
    for name, agent_status in status['agents'].items():
        print(f"  {name}: {agent_status['role']} ({agent_status['model']})")
    
    print("\n⚡ Rate Limits:")
    for provider, limits in status['rate_limits'].items():
        remaining = limits['remaining']
        max_req = limits['max_requests']
        print(f"  {provider}: {remaining}/{max_req} requests remaining")
    print()

async def multi_agent_demo(orchestrator):
    """Demonstrate multi-agent collaboration"""
    print("\n🔄 Multi-Agent Collaboration Demo")
    task = input("Enter a task for multiple agents: ").strip()
    
    if not task:
        return
    
    agents = list(orchestrator.agents.keys())[:3]  # Use first 3 agents
    print(f"Using agents: {', '.join(agents)}")
    
    print("\n🧠 Agents are collaborating...")
    responses = await orchestrator.multi_agent_collaboration(task, agents)
    
    print("\n📝 Collaborative Responses:")
    for agent, response in responses.items():
        print(f"\n{agent.upper()}:")
        print(f"  {response}")
    print()

async def demo_mode(orchestrator):
    """Demonstration mode"""
    print("\n🎼 AI Orchestra - Advanced Agent System")
    print("=" * 50)
    
    # Show status
    status = await orchestrator.get_status()
    print_status(status)
    
    # Demo single agent
    print("🔹 Single Agent Demo:")
    response = await orchestrator.process_request("Hello! What can you help me with?")
    print(f"Response: {response}\n")
    
    # Demo multi-agent
    if len(orchestrator.agents) > 1:
        print("🔹 Multi-Agent Collaboration Demo:")
        agents = list(orchestrator.agents.keys())[:2]
        responses = await orchestrator.multi_agent_collaboration(
            "Explain artificial intelligence in simple terms", 
            agents
        )
        
        for agent, response in responses.items():
            print(f"{agent}: {response[:100]}...")
    
    print("\n✨ Demo complete! Use --interactive for chat mode or --web for web interface")

if __name__ == "__main__":
    asyncio.run(main())