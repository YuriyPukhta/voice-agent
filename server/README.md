# LiveKit Server Configuration

This directory contains configuration files for the local LiveKit server deployed via Docker Compose.

## Files

- `.env`: Contains the environment variables needed by the `livekit-server` Docker container. It defines the `LIVEKIT_KEYS` used to authenticate clients and agents.

If you generate new keys using the LiveKit CLI or Docker (e.g. `docker run --rm livekit/livekit-server generate-keys`), you should update the `.env` file here. Ensure that your backend and agent `.env` files are updated to match these keys.
