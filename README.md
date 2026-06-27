# Voice AI Assistant Project

A complete local-ready Voice AI assistant project powered by [LiveKit Agents](https://github.com/livekit/agents), [Kokoro TTS](https://github.com/remsky/kokoro-fastapi-cpu), and a custom React (Vite) frontend + FastAPI backend.

---

## Project Structure

```
├── docker-compose.yml       # Centralized local services (LiveKit server & Kokoro TTS)
├── requirements.txt         # Root Python requirements
├── README.md                # This documentation file
│
├── my-agent/                # Python LiveKit Voice Agent
│   ├── src/
│   │   ├── agent.py         # Entry point / Session orchestrator
│   │   ├── assistant.py     # LLM Agent instructions & turn callbacks
│   │   ├── audio.py         # Audio monitoring & subscription logic
│   │   ├── handlers.py      # Session event handlers & VAD silence fallback
│   │   └── llm_provider.py  # LLM selection (Mock vs OpenAI)
│   ├── .env.example         # Environment template for the agent
│   └── pyproject.toml       # Agent dependencies and metadata
│
├── backend/                 # FastAPI Token & Backend Server
│   ├── app/
│   │   ├── core/config.py   # Settings & CORS config
│   │   └── main.py          # Token generation & API routing
│   └── .env.example         # Environment template for the backend
│
└── frontend/                # React + Vite Web Client
    ├── src/
    │   └── config/env.js    # Client environment configuration
    └── .env.example         # Environment template for the frontend
```

---

## 1. Quick Start - Run Infrastructure

First, ensure Docker is running, then spin up the LiveKit Local Server and Kokoro TTS CPU image using the centralized Docker Compose file in the root directory:

```bash
# Start LiveKit Server & Kokoro TTS in the background
docker compose up -d
```

- **LiveKit Server API**: `http://localhost:7880`
- **Kokoro TTS API**: `http://localhost:8880`

---

## 2. Configuration Setup

Copy the environment templates in each project directory and fill in the required values:

### Backend Configuration
Copy [backend/.env.example](file:///d:/projec/simple-agent/backend/.env.example) to `backend/.env`:
```bash
LIVEKIT_API_KEY=your_key_here
LIVEKIT_API_SECRET=your_secret_here
LIVEKIT_URL=ws://localhost:7880
```
*(Use the keys matching the ones configured in [server/.env](file:///d:/projec/simple-agent/server/.env) or generated from LiveKit).*

### Agent Configuration
Copy [my-agent/.env.example](file:///d:/projec/simple-agent/my-agent/.env.example) to `my-agent/.env.local`:
```bash
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=your_key_here
LIVEKIT_API_SECRET=your_secret_here
OPENAI_API_KEY=your_openai_api_key
DEEPGRAM_API_KEY=your_deepgram_api_key
MOCK_LLM=false
```

### Frontend Configuration
Copy [frontend/.env.example](file:///d:/projec/simple-agent/frontend/.env.example) to `frontend/.env`:
```bash
VITE_BACKEND_URL=http://localhost:8000
```

---

## 3. Running the Project

### Start the Voice Agent
1. Navigate to the agent directory and install dependencies (e.g. into your virtual environment):
   ```bash
   cd my-agent
   pip install -e .
   ```
2. Start the agent in development/auto-reload mode:
   ```bash
   python src/agent.py dev
   ```

### Start the Backend Server
1. Navigate to the backend directory, activate the environment, and install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt  # Or use uv sync
   ```
2. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### Start the Frontend Client
1. Navigate to the frontend directory and install Node dependencies:
   ```bash
   cd frontend
   npm install
   ```
2. Run the development server:
   ```bash
   npm run dev
   ```
3. Open your browser and navigate to `http://localhost:5173` (or the URL output by Vite) to connect and start speaking with the agent!
