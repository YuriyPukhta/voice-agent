# Voice AI Assistant Project

A complete local-ready Voice AI assistant project powered by [LiveKit Agents](https://github.com/livekit/agents), [Kokoro TTS](https://github.com/remsky/kokoro-fastapi-cpu), and a custom React (Vite) frontend + FastAPI backend.

---

## Project Structure

```
├── docker-compose.yml       # Centralized local services (LiveKit server & Kokoro TTS)
├── requirements.txt         # Root Python requirements
├── README.md                # This documentation file
│
├── confidence-agent/        # Python LiveKit Voice Agent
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

---

## 1. Quick Start - Run Everything via Docker Compose

The entire project (LiveKit Server, Kokoro TTS, Backend, Frontend, and Agent) is containerized and can be launched with a single command. 

First, configure your environment variables:

1. Copy `.env.example` to `.env` in the `server/` and `frontend/` directories.
2. Copy `.env.example` to `.env.local` in the `confidence-agent/` directory. (Note: the backend automatically uses the existing `backend/.env.docker` file when running via Docker).
3. Generate LiveKit keys if you don't have them:
   ```bash
   docker run --rm livekit/livekit-server generate-keys
   ```
4. Fill in the generated keys into `server/.env`, `frontend/.env`, `confidence-agent/.env.local`, and **`backend/.env.docker`**. Ensure `VITE_BACKEND_URL` in `frontend/.env` points to `http://localhost:8000`.

Then, build and start all services in the background:

```bash
docker compose up -d --build
```

The services will be available at:
- **Frontend App**: `http://localhost:5173`
- **Backend API**: `http://localhost:8000`
- **LiveKit Server**: `http://localhost:7880`
- **Kokoro TTS API**: `http://localhost:8880`

Open `http://localhost:5173` in your browser to start speaking with the agent!

---

## 2. Local Development (Without Docker)

If you prefer to run the components directly on your host machine for development:

### Start the LiveKit Server & TTS Only
```bash
docker compose up -d livekit-server kokoro-tts
```

### Start the Voice Agent
```bash
cd confidence-agent
uv sync
uv run python src/agent.py dev
```

### Start the Backend Server
```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

### Start the Frontend Client
```bash
cd frontend
npm install
npm run dev
```

---

## 3. Obtaining and Configuring API Keys

To run the full voice AI pipeline, you will need to obtain and configure several API keys.

1. **LiveKit API Keys:**
   - Used for the LiveKit Server and Token generation.
   - Run `docker run --rm livekit/livekit-server generate-keys` to generate a pair locally.
   - Place these in your `.env` files for the `backend`, `frontend`, and `confidence-agent`.

2. **Deepgram API Key:**
   - Used for the Speech-to-Text (STT) transcription.
   - Sign up at [Deepgram](https://deepgram.com/) and generate an API key.
   - Add it to `confidence-agent/.env.local` as `DEEPGRAM_API_KEY=your_key_here`.

3. **OpenAI API Key (Optional):**
   - If you want to use OpenAI's LLM instead of the local mock provider, sign up at [OpenAI](https://openai.com/) and generate an API key.
   - Add it to `confidence-agent/.env.local` as `OPENAI_API_KEY=your_key_here`.
   - Update your `confidence-agent/src/llm_provider.py` configuration to use it.

4. **Kokoro TTS (No Key Required):**
   - The Text-to-Speech (TTS) engine uses a local Kokoro TTS server running in Docker.
   - Because it runs completely locally on your machine, no API key is required for TTS!

---

## 4. STT Confidence Integration

This agent includes a sophisticated fallback and confidence mechanism for Speech-to-Text:

1. **Extraction:** When a user finishes speaking, LiveKit's Deepgram STT plugin provides a confidence score for the transcription. This is captured in `assistant.py`.
2. **Propagation:** The confidence score is dynamically injected into the user's message payload (e.g., `[STT Confidence Score: 0.95]`) right before it is sent to the LLM.
3. **LLM Behavior:** The agent's `SYSTEM_PROMPT` instructs the LLM to behave differently based on this score. If the score is high, it responds normally. If it is low, the LLM will ask the user for clarification.
4. **0.0 Confidence Fallback (`EMPTY CONFIDENCE`):** If the Voice Activity Detection (VAD) detects that the user made a noise or tried to speak, but the STT model could not decode any words, the confidence score essentially drops to 0.0. The agent intercepts this prolonged silence and automatically injects an `EMPTY CONFIDENCE: 0.00` payload. The LLM is instructed to interpret this as a garbled or unrecognized input and will politely ask the user to repeat themselves, preventing infinite silence loops.

### Confidence Score Examples

**High Confidence (Score > 0.80)**
* **User Speaks:** "What is the capital of France?"
* **Agent Receives:** `"What is the capital of France?\n\n[STT Confidence Score: 0.98]"`
* **Agent Response:** "The capital of France is Paris." (Answers normally)

**Low Confidence (Score < 0.60)**
* **User Speaks (muffled):** "Wah is da cap of frands?"
* **Agent Receives:** `"what is the cap of friends\n\n[STT Confidence Score: 0.45]"`
* **Agent Response:** "I didn't quite catch that. Could you please repeat what you said?" (Asks for clarification instead of answering poorly)
