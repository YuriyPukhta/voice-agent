import React from 'react';
import { useEffect } from 'react';
import {
  LiveKitRoom,
  RoomAudioRenderer,
  ControlBar,
  useRoomContext,
} from '@livekit/components-react';
import '@livekit/components-styles';

function AgentDisconnectListener() {
  const room = useRoomContext();

  useEffect(() => {
    const handleParticipantDisconnected = (participant) => {
      if (participant.identity === 'my-agent') {
        console.log("Agent left! Disconnecting user...");
        room.disconnect();
      }
    };
    
    room.on('participantDisconnected', handleParticipantDisconnected);
    return () => room.off('participantDisconnected', handleParticipantDisconnected);
  }, [room]);

  return null;
}

function RoomContent() {
  const room = useRoomContext();
  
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
      <ControlBar controls={{ microphone: true, camera: false, screenShare: false }} />
    </div>
  );
}

export default function RoomPage({ url, token, onLeave }) {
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
        <RoomContent />
        <RoomAudioRenderer />
      </LiveKitRoom>
    </div>
  );
}
