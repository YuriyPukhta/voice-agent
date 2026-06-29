import array
import asyncio
import logging
from livekit import rtc

logger = logging.getLogger("agent.audio")

def setup_audio_monitoring(room: rtc.Room) -> None:
    """Sets up listeners on the room to monitor audio tracks and log raw volume spikes."""
    @room.on("track_subscribed")
    def on_track_subscribed(
        track: rtc.Track,
        publication: rtc.RemoteTrackPublication,
        participant: rtc.RemoteParticipant
    ):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            audio_stream = rtc.AudioStream(track)
            logger.info(f"🎧 Subscribed to audio track from {participant.identity}! Monitoring for sound...")
            
            async def monitor_volume():
                async for event in audio_stream:
                    # Convert raw PCM bytes to an array of 16-bit integers
                    pcm_data = array.array('h', event.frame.data.tobytes())
                    if not pcm_data:
                        continue
                    
                    # Get peak amplitude (0 to 32767)
                    peak = max(abs(x) for x in pcm_data)
                    
                    # Log if it's noticeably loud (filtering out pure background static)
                    if peak > 15000:
                        logger.info(f"🎤 RAW AUDIO HEARD! Peak volume: {peak}/32767")
            
            asyncio.create_task(monitor_volume())
