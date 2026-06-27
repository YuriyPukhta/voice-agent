// src/services/api.js
import { env } from '../config/env';

export const fetchLiveKitToken = async (username, roomName) => {
  const response = await fetch(`${env.BACKEND_URL}/token`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ username, room_name: roomName }),
  });

  if (!response.ok) {
    throw new Error('Failed to connect to the server');
  }

  return response.json();
};
