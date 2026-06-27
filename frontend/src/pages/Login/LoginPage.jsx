import React, { useState } from 'react';
import { LogIn } from 'lucide-react';
import { fetchLiveKitToken } from '../../services/api';

export default function LoginPage({ onLogin }) {
  const [username, setUsername] = useState('');
  const [roomName, setRoomName] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!username.trim() || !roomName.trim()) {
      setError('Please enter both username and room name');
      return;
    }

    setIsLoading(true);
    setError('');

    try {
      const data = await fetchLiveKitToken(username, roomName);
      onLogin({
        token: data.token,
        url: data.livekit_url,
      });
    } catch (err) {
      setError(err.message || 'Something went wrong');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="login-wrapper">
      <div className="glass-container">
        <h1>Join LiveKit Room</h1>
        <p className="subtitle">Connect to communicate with the Agent</p>
        
        {error && <div className="error-message">{error}</div>}
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              className="form-input"
              placeholder="e.g., Alice"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              disabled={isLoading}
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="roomName">Room Name</label>
            <input
              id="roomName"
              type="text"
              className="form-input"
              placeholder="e.g., room-123"
              value={roomName}
              onChange={(e) => setRoomName(e.target.value)}
              disabled={isLoading}
            />
          </div>
          
          <button type="submit" className="btn-primary" disabled={isLoading}>
            {isLoading ? (
              <>
                <div className="spinner"></div> Connecting...
              </>
            ) : (
              <>
                <LogIn size={20} /> Join Room
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
