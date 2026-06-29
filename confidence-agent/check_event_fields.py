from livekit.agents.voice.events import UserInputTranscribedEvent, ConversationItemAddedEvent
import dataclasses
print("UserInputTranscribedEvent fields:", [f.name for f in dataclasses.fields(UserInputTranscribedEvent)] if dataclasses.is_dataclass(UserInputTranscribedEvent) else dir(UserInputTranscribedEvent))
print("ConversationItemAddedEvent fields:", [f.name for f in dataclasses.fields(ConversationItemAddedEvent)] if dataclasses.is_dataclass(ConversationItemAddedEvent) else dir(ConversationItemAddedEvent))
