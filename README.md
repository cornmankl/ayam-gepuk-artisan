# 🎼 AI Orchestra - Advanced Agent Orchestration System

A powerful, free-to-use AI agent orchestration system that coordinates multiple advanced AI models (Qwen, DeepSeek R1, Llama 3, and more) **without requiring paid API keys**!

## ✨ Features

- **🔑 No API Keys Required**: Uses free inference APIs, community keys, and local models
- **🤖 Multiple AI Models**: Qwen 2.5, DeepSeek R1, Llama 3 (Groq), local models
- **🎯 Agent Specialization**: Orchestrator, Specialist, Analyst, and Creative agents
- **🔄 Multi-Agent Collaboration**: Coordinate multiple agents for complex tasks
- **⚡ Smart Fallbacks**: Automatic failover when rate limits are hit
- **🌐 Beautiful Web Interface**: Modern, responsive web UI
- **📱 CLI Interface**: Interactive command-line interface
- **🔒 Rate Limiting**: Intelligent request management
- **🏠 Local Model Support**: Run models locally with Transformers

## 🚀 Quick Start

### 1. Installation

```bash
git clone https://github.com/cornmankl/ayam-gepuk-artisan.git
cd ayam-gepuk-artisan
pip install -r requirements.txt
```

### 2. Optional: Setup Free API Keys

```bash
python setup_free_apis.py
```

This will guide you through getting free API keys from various providers. **But don't worry - the system works without any API keys!**

### 3. Run the System

**Web Interface (Recommended):**
```bash
python main.py --web
```
Then open http://localhost:8000

**Interactive CLI:**
```bash
python main.py --interactive
```

**Demo Mode:**
```bash
python main.py
```

## 🎯 How It Works Without API Keys

### Free Inference Sources

1. **HuggingFace Inference API**: Free tier with rate limits
2. **Community Key Rotation**: Shared keys from AI communities
3. **Local Models**: Download and run models locally
4. **Free Service Credits**: Groq ($0), OpenRouter ($1 free credit)

### Smart Fallback System

```
User Request → Qwen (HuggingFace) → DeepSeek R1 → Groq Llama → Local Model
              ↓ (if rate limited)   ↓ (if down)   ↓ (if quota)   ↓ (always works)
```

## 🤖 Available Agents

| Agent | Role | Model | Purpose |
|-------|------|-------|---------|
| **Orchestrator** | Main Coordinator | Qwen 2.5 | Task distribution & coordination |
| **Specialist** | Domain Expert | DeepSeek R1 | Deep analysis & expertise |
| **Analyst** | Data Analyst | Llama 3 (Groq) | Logic & structured thinking |
| **Creative** | Creative Writer | Local Model | Innovation & creativity |

## 📖 Usage Examples

### Single Agent Chat

```python
from orchestra import Orchestrator

orchestrator = Orchestrator()
await orchestrator.initialize()

response = await orchestrator.process_request(
    "Explain quantum computing in simple terms"
)
print(response)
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

### Web Interface Features

- **Real-time Chat**: WebSocket-powered live chat
- **Agent Selection**: Choose specific agents or auto-select
- **Multi-Agent Mode**: Collaborate with multiple agents
- **Status Dashboard**: Monitor system health and rate limits
- **Responsive Design**: Works on desktop and mobile

## 🔧 Configuration

Edit `config.yaml` to customize:

```yaml
# Enable/disable models
models:
  qwen:
    enabled: true
    provider: "huggingface"
    model_name: "Qwen/Qwen2.5-72B-Instruct"
    free_tier: true

# Configure agents
agents:
  orchestrator:
    model: "qwen"
    role: "Main coordination and task distribution"
    max_tokens: 4096
    temperature: 0.7

# Fallback strategy
fallback:
  strategy: "waterfall"  # waterfall, round_robin, load_balance
  priority:
    - "qwen"
    - "deepseek_r1"
    - "groq_llama"
    - "local_llama"
```

## 🆓 Free Service Setup

### HuggingFace (No signup required)
- **Usage**: Free inference API with rate limits
- **Setup**: Works immediately, no key needed
- **Limits**: ~100 requests/hour

### Groq (100 free requests/day)
1. Visit: https://console.groq.com/keys
2. Sign up with email
3. Get free API key
4. Add to `.env`: `GROQ_API_KEY=your_key`

### DeepSeek (Free tier available)
1. Visit: https://platform.deepseek.com/api_keys
2. Register for free account
3. Get API key
4. Add to `.env`: `DEEPSEEK_API_KEY=your_key`

### OpenRouter ($1 free credit)
1. Visit: https://openrouter.ai/keys
2. Sign up for account
3. Get $1 free credit
4. Add to `.env`: `OPENROUTER_API_KEY=your_key`

## 🏠 Local Models

Download and run models locally:

```bash
# The system will automatically download models to ./models/
# Supported models:
# - llama-3.2-1b (1GB)
# - qwen-1.8b (2GB)  
# - phi-3-mini (2GB)
# - gemma-2b (4GB)
```

## 🌐 Web Interface Screenshots

*Coming soon - web interface provides a beautiful, modern way to interact with your AI agents*

## 🔐 Security & Privacy

- **No Data Collection**: Everything runs locally or through your own API keys
- **Community Keys**: Rotated automatically, no permanent storage
- **Local Models**: Complete privacy, no external requests
- **Open Source**: Full transparency, audit the code yourself

## 🤝 Contributing

We welcome contributions! Areas where you can help:

- **More Free Providers**: Add support for new free AI services
- **Community Key Sources**: Help maintain community key pools
- **Local Models**: Add support for more local models
- **Agent Types**: Create specialized agent roles
- **UI Improvements**: Enhance the web interface

## 📜 License

MIT License - feel free to use this in your own projects!

## 🙏 Acknowledgments

- **HuggingFace**: For free inference API
- **Groq**: For super-fast free inference
- **DeepSeek**: For advanced reasoning models
- **OpenRouter**: For model access and free credits
- **AI Community**: For sharing resources and knowledge

---

**🎯 The goal is simple: Powerful AI orchestration that anyone can use, completely free!**
