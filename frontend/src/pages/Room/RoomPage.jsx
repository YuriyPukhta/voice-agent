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

export default function RoomPage({ url, token, onLeave }) {
  if (!url || !token) {
    return <div className="error-message">Missing connection details</div>;
  }

  return (
    <div className="room-container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <LiveKitRoom
        video={false}
        audio={true}
        token={token}
        serverUrl={url}
        data-lk-theme="default"
        style={{ width: '100%' }}
        onDisconnected={onLeave}
      >
        <AgentDisconnectListener />
        <div className="glass-container" style={{ textAlign: 'center', maxWidth: '500px' }}>
          <h2 style={{ marginBottom: '1rem', color: 'var(--text-primary)' }}>Voice Connected</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>You are now in the audio room.</p>
          <ControlBar controls={{ microphone: true, camera: false, screenShare: false }} />
        </div>
        <RoomAudioRenderer />
      </LiveKitRoom>
    </div>
  );
}
