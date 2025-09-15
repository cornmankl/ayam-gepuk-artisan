# 🚀 AI Orchestra - Quick Start Guide

Get up and running in 3 minutes!

## 📦 Installation

```bash
# 1. Clone the repository
git clone https://github.com/cornmankl/ayam-gepuk-artisan.git
cd ayam-gepuk-artisan

# 2. Install dependencies (one-time setup)
pip install -r requirements.txt

# 3. Optional: Setup free API keys (recommended)
python setup_free_apis.py
```

## 🎼 Run AI Orchestra

### Option 1: Easy Start (Recommended)
```bash
chmod +x start.sh
./start.sh
```

### Option 2: Manual Start
```bash
# Web interface (recommended)
python main.py --web

# Interactive CLI
python main.py --interactive

# Demo mode
python main.py
```

## 🌐 Web Interface

1. Run: `python main.py --web`
2. Open: http://localhost:8000
3. Choose between single-agent or multi-agent mode
4. Start chatting!

## 💡 What Works Without API Keys?

- **HuggingFace Models**: Free inference API (rate limited)
- **Local Models**: Download and run locally (private)
- **Community Keys**: Shared API keys with rotation

## 🔑 Free API Keys (Optional but Recommended)

### Groq (100 requests/day)
1. Visit: https://console.groq.com/keys
2. Sign up with email (free)
3. Copy API key
4. Add to `.env`: `GROQ_API_KEY=your_key`

### DeepSeek (Free tier)
1. Visit: https://platform.deepseek.com/api_keys
2. Register for free
3. Get API key
4. Add to `.env`: `DEEPSEEK_API_KEY=your_key`

### OpenRouter ($1 free credit)
1. Visit: https://openrouter.ai/keys
2. Sign up
3. Get $1 free credit
4. Add to `.env`: `OPENROUTER_API_KEY=your_key`

## 🤖 Available Agents

- **Orchestrator**: Main coordinator (best for general tasks)
- **Specialist**: Domain expert (deep analysis)
- **Analyst**: Data analyst (structured thinking)
- **Creative**: Content generator (creative tasks)

## 📚 Examples

### Single Agent Chat
```python
from orchestra import Orchestrator

async def main():
    orchestrator = Orchestrator()
    await orchestrator.initialize()
    
    response = await orchestrator.process_request(
        "Explain quantum computing simply"
    )
    print(response)
    
    await orchestrator.shutdown()
```

### Multi-Agent Collaboration
```python
responses = await orchestrator.multi_agent_collaboration(
    "Create a business plan for an AI startup",
    ["orchestrator", "specialist", "analyst", "creative"]
)

for agent, response in responses.items():
    print(f"{agent}: {response}")
```

## 🔧 Troubleshooting

### Common Issues

**ImportError**: Install dependencies
```bash
pip install -r requirements.txt
```

**No models available**: Check internet connection or use local models
```bash
python main.py --debug
```

**Rate limited**: Wait or add more API keys
- Check status at: http://localhost:8000 (rate limits panel)

### Debug Mode
```bash
python main.py --debug --interactive
```

## 🎯 Pro Tips

1. **Best Performance**: Get free Groq API key (super fast)
2. **Privacy**: Use local models (no external requests)
3. **Reliability**: Set up multiple API keys for fallbacks
4. **Complex Tasks**: Use multi-agent mode for better results

## 🆘 Need Help?

- Check the main README.md for detailed documentation
- Run `python main.py --help` for all options
- Enable debug mode with `--debug` flag
- Check logs in `orchestra.log`

**Happy orchestrating! 🎼**