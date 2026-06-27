import sys
import inspect
from livekit.agents import AgentSession, Agent

print("AgentSession methods/events:")
for name, member in inspect.getmembers(AgentSession):
    if not name.startswith('_'):
        print(" -", name)

print("\nAgent methods/events:")
for name, member in inspect.getmembers(Agent):
    if not name.startswith('_'):
        print(" -", name)
