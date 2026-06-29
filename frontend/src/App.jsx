import React, { useState } from 'react';
import LoginPage from './pages/Login/LoginPage';
import RoomPage from './pages/Room/RoomPage';

function App() {
  const [connectionDetails, setConnectionDetails] = useState(null);

  const handleLogin = (details) => {
    setConnectionDetails(details);
  };

  const handleLeave = () => {
    setConnectionDetails(null);
  };

  return (
    <>
      {!connectionDetails ? (
        <LoginPage onLogin={handleLogin} />
      ) : (
        <RoomPage 
          token={connectionDetails.token} 
          url={connectionDetails.url} 
          roomName={connectionDetails.roomName}
          onLeave={handleLeave} 
        />
      )}
    </>
  );
}

export default App;
