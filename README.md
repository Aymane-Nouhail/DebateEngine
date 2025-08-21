# LangGraph Debate Engine (FastAPI + Next.js)

<div align="center">

# 🎭 LangGraph Debate Engine

*An AI-powered multi-round debate system with real-time streaming*

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.112+-green.svg)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Demo](#demo) • [Features](#features) • [Quick Start](#quick-start) • [Architecture](#architecture) • [Contributing](#contributing)

</div>

---

## 🎯 What is this?

The **LangGraph Debate Engine** is a sophisticated AI debate system that orchestrates multi-agent conversations on complex topics. It features:

- **🤖 Multi-Agent Architecture**: Pro and Con agents generate arguments, a Mediator critiques, and a Final agent synthesizes
- **📊 Real-time Streaming**: Watch arguments unfold token-by-token with Server-Sent Events
- **🔍 Fact Checking**: Integrated Wikipedia-based verification for claim validation
- **🔄 Iterative Refinement**: Multi-round debates with argument strengthening
- **🎨 Modern UI**: Clean Next.js interface with live typing effects
- **⚡ LangGraph Orchestration**: Parallel execution, conditional routing, and state management

## ✨ Features

### Core Capabilities
- **Multi-Round Debates**: Up to 2 rounds of argument refinement
- **Parallel Processing**: Pro and Con agents work simultaneously
- **Confidence Scoring**: Each argument includes confidence levels
- **Evidence Integration**: Claims are fact-checked against Wikipedia
- **Live Streaming**: Real-time token-level updates via SSE
- **Session Management**: Multiple concurrent debate sessions

### Technical Stack
- **Backend**: FastAPI + LangGraph + LangChain
- **Frontend**: Next.js 14 + TailwindCSS + TypeScript
- **AI Models**: OpenAI GPT-4 (configurable)
- **Deployment**: Docker Compose ready
- **Streaming**: Server-Sent Events for real-time updates

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose **OR**
- Python 3.11+ and Node.js 20+
- OpenAI API key

### Option 1: Docker (Recommended)

1. **Clone and setup**
   ```bash
   git clone https://github.com/Aymane-Nouhail/DebateEngine.git
   cd DebateEngine
   cp backend/.env.example backend/.env
   ```

2. **Add your OpenAI API key**
   ```bash
   # Edit backend/.env
   echo "OPENAI_API_KEY=your_key_here" > backend/.env
   ```

3. **Launch**
   ```bash
   docker compose up --build
   ```

4. **Access**
   - 🌐 **Frontend**: http://localhost:3000
   - 🔧 **API**: http://localhost:8000
   - 📚 **API Docs**: http://localhost:8000/docs

### Option 2: Local Development

**Backend**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows
pip install -r requirements.txt
cp .env.example .env  # Add your OPENAI_API_KEY
python main.py
```

**Frontend**
```bash
cd frontend  
npm install
npm run dev
```

## 🏗 Architecture

```mermaid
graph TD
    A[User Input] --> B[FastAPI Router]
    B --> C[Debate Session]
    C --> D[LangGraph Orchestrator]
    
    D --> E[Pro Agent]
    D --> F[Con Agent]
    E --> G[Fact Checker]
    F --> H[Fact Checker]
    G --> I[Mediator]
    H --> I
    I --> J{Refinement Needed?}
    J -->|Yes| K[Round 2]
    J -->|No| L[Final Synthesis]
    K --> E
    L --> M[Streaming Response]
    M --> N[Next.js UI]
```

### Key Components

- **🎭 Debate Agents**: Specialized LLMs for Pro, Con, Mediator, and Final roles
- **🔍 Fact Checker**: Wikipedia-based claim verification
- **🌊 Streaming Engine**: Real-time token delivery via SSE
- **📊 State Management**: LangGraph handles complex workflow orchestration
- **🎨 UI Components**: React components with live streaming support

## 📁 Project Structure

```
debate_engine/
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── agents.py          # LLM agents (Pro, Con, Mediator, Final)
│   │   ├── graph.py           # LangGraph workflow orchestration
│   │   ├── router.py          # FastAPI routes & streaming
│   │   ├── schemas.py         # Pydantic models
│   │   ├── config.py          # Configuration management
│   │   └── utils/
│   │       └── fact_check.py  # Wikipedia-based verification
│   ├── main.py                # FastAPI app entry point
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile
├── frontend/                   # Next.js application
│   ├── app/
│   │   ├── page.tsx           # Main debate interface
│   │   └── globals.css        # Global styles
│   ├── components/
│   │   ├── DebatePanel.tsx    # Pro/Con argument display
│   │   ├── SummaryCard.tsx    # Final synthesis display
│   │   └── EventStream.ts     # SSE connection handler
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml          # Multi-container deployment
└── README.md
```

## 🎮 Usage Examples

### Starting a Debate
```bash
curl -X POST http://localhost:8000/api/debate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Should AI development be regulated by governments?",
    "rounds": 2,
    "temperature": 0.7
  }'
```

### Streaming Events
```bash
curl http://localhost:8000/api/stream/{session_id}
```

Sample streaming events:
```json
{"node": "Pro", "event": "start", "payload": {"round": 1}}
{"node": "Pro", "event": "token", "payload": {"delta": "AI regulation"}}
{"node": "Pro", "event": "end", "payload": {"claims": [...]}}
```

## ⚙️ Configuration

### Environment Variables

**Backend** (`backend/.env`):
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `DEBUG`: Enable debug mode (default: false)

**Frontend** (optional):
- `NEXT_PUBLIC_API_BASE`: API base URL (default: http://localhost:8000/api)

### Customization Options
- **Models**: Change LLM models in `agents.py`
- **Prompts**: Modify system prompts for different debate styles
- **Fact Sources**: Replace Wikipedia with custom retrieval sources
- **UI Theme**: Customize TailwindCSS styles in `globals.css`

## 🧪 Development

### Running Tests
```bash
# Backend tests (when implemented)
cd backend && python -m pytest

# Frontend tests (when implemented)  
cd frontend && npm test
```

### Development Mode
For hot reload during development:

```yaml
# docker-compose.override.yml
services:
  backend:
    volumes:
      - ./backend/app:/app/app
      - ./backend/main.py:/app/main.py
    command: python main.py
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and test thoroughly
4. Commit: `git commit -m 'Add amazing feature'`
5. Push: `git push origin feature/amazing-feature`
6. Open a Pull Request

## 🐛 Known Issues & Limitations

- **Rate Limits**: OpenAI API rate limits may affect concurrent sessions
- **Fact Checking**: Currently limited to Wikipedia; may miss recent events
- **Memory**: In-memory session storage (use Redis for production)
- **Streaming**: Some browsers may buffer SSE events

## 📋 Roadmap

- [ ] **Enhanced Fact Checking**: Integration with multiple sources
- [ ] **Voice Synthesis**: Audio output for debates
- [ ] **Multi-language Support**: Debates in different languages
- [ ] **Persistent Storage**: Database integration for session history
- [ ] **Advanced Analytics**: Debate quality metrics
- [ ] **WebSocket Support**: Bidirectional real-time communication

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **LangGraph**: For the powerful workflow orchestration
- **FastAPI**: For the robust API framework
- **Next.js**: For the excellent React framework
- **OpenAI**: For the language models that power the debates

---

<div align="center">

**[⭐ Star this repo](https://github.com/Aymane-Nouhail/DebateEngine)** • **[🐛 Report Bug](https://github.com/Aymane-Nouhail/DebateEngine/issues)** • **[💡 Request Feature](https://github.com/Aymane-Nouhail/DebateEngine/issues)**

*Built with ❤️ using AI and modern web technologies*

</div>