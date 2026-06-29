import React, { useEffect, useState } from 'react';
import {
  LiveKitRoom,
  RoomAudioRenderer,
  ControlBar,
  useRoomContext,
} from '@livekit/components-react';
import '@livekit/components-styles';
import { fetchParticipants } from '../../services/api';

function AgentDisconnectListener() {
  const room = useRoomContext();

  useEffect(() => {
    const handleParticipantDisconnected = (participant) => {
      if (participant.identity === 'confidence-agent') {
        console.log("Agent left! Disconnecting user...");
        room.disconnect();
      }
    };
    
    room.on('participantDisconnected', handleParticipantDisconnected);
    return () => room.off('participantDisconnected', handleParticipantDisconnected);
  }, [room]);

  return null;
}

function RoomContent({ roomName }) {
  const room = useRoomContext();
  const [participants, setParticipants] = useState([]);

  useEffect(() => {
    if (!roomName) return;
    const fetchList = async () => {
      try {
        const data = await fetchParticipants(roomName);
        setParticipants(data);
      } catch (err) {
        console.error("Failed to fetch participants:", err);
      }
    };
    
    fetchList();
    const interval = setInterval(fetchList, 5000);
    return () => clearInterval(interval);
  }, [roomName]);
  
  return (
    <div className="glass-container" style={{ textAlign: 'center', maxWidth: '500px', margin: 'auto' }}>
      <div style={{ marginBottom: '1.5rem', display: 'flex', justifyContent: 'center' }}>
        <img 
          src="/avatar.png" 
          alt="Assistant Avatar" 
          style={{ 
            width: '120px', 
            height: '120px', 
            borderRadius: '50%', 
            boxShadow: '0 0 20px rgba(99, 102, 241, 0.5)',
            border: '2px solid rgba(255, 255, 255, 0.1)',
            objectFit: 'cover'
          }} 
        />
      </div>
      <h2 style={{ marginBottom: '0.5rem', color: 'var(--text-primary)' }}>Voice Connected</h2>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
        Room: <span style={{ color: 'var(--primary-color)', fontFamily: 'monospace' }}>{room.name}</span>
      </p>

      {participants.length > 0 && (
        <div style={{ marginBottom: '1.5rem', textAlign: 'left', background: 'rgba(0,0,0,0.2)', padding: '1rem', borderRadius: '8px' }}>
          <h4 style={{ color: 'var(--text-primary)', marginTop: 0, marginBottom: '0.5rem' }}>Participants:</h4>
          <ul style={{ color: 'var(--text-secondary)', margin: 0, paddingLeft: '1.5rem', fontSize: '0.9rem' }}>
            {participants.map(p => (
              <li key={p.identity}>{p.name || p.identity}</li>
            ))}
          </ul>
        </div>
      )}

      <ControlBar controls={{ microphone: true, camera: false, screenShare: false }} />
    </div>
  );
}

export default function RoomPage({ url, token, roomName, onLeave }) {
  if (!url || !token) {
    return <div className="error-message">Missing connection details</div>;
  }

  return (
    <div className="room-container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '100vh', width: '100%' }}>
      <LiveKitRoom
        video={false}
        audio={true}
        token={token}
        serverUrl={url}
        data-lk-theme="default"
        style={{ display: 'flex', width: '100%', height: '100%' }}
        onDisconnected={onLeave}
      >
        <AgentDisconnectListener />
        <RoomContent roomName={roomName} />
        <RoomAudioRenderer />
      </LiveKitRoom>
    </div>
  );
}
