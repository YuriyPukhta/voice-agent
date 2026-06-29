# Backend Token Server

This FastAPI backend handles LiveKit token generation and provides secure access to your LiveKit Server.

## Local Development

1. Copy `.env.example` to `.env` and fill in the required values:
   ```bash
   LIVEKIT_API_KEY=your_key
   LIVEKIT_API_SECRET=your_secret
   LIVEKIT_URL=ws://localhost:7880
   FRONTEND_URLS=http://localhost:5173
   ```
2. Install dependencies using `uv` (or pip):
   ```bash
   uv sync
   ```
3. Run the development server:
   ```bash
   uv run uvicorn app.main:app --reload --port 8000
   ```

## Containerization (Docker)

You can build and run this backend using Docker.

### Building the Image

```bash
docker build -t simple-agent-backend .
```

### Running the Container

```bash
docker run -d -p 8000:8000 \
  -e LIVEKIT_API_KEY=your_key \
  -e LIVEKIT_API_SECRET=your_secret \
  -e LIVEKIT_URL=ws://your-livekit-url \
  -e FRONTEND_URLS=http://your-frontend-url \
  simple-agent-backend
```
