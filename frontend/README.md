# React + Vite Frontend Client

This is the web client for the Voice AI Assistant project.

## Local Development

1. Copy `.env.example` to `.env.local` and configure your backend URL:
   ```bash
   VITE_BACKEND_URL=http://localhost:8000
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## Containerization (Docker)

You can build and run the frontend using Docker. It uses a multi-stage build to compile the React app and serves it via Nginx.

### Building the Image

```bash
docker build -t simple-agent-frontend .
```

### Running the Container

```bash
docker run -d -p 80:80 simple-agent-frontend
```

> **Note:** Environment variables (like `VITE_BACKEND_URL`) need to be injected during the build step for Vite to compile them into the static assets, or you can pass them as build args if configured in the Dockerfile.
