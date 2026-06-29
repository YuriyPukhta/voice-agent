import inspect

from livekit.agents import Agent, AgentSession

print("AgentSession methods/events:")
for name, _member in inspect.getmembers(AgentSession):
    if not name.startswith("_"):
        print(" -", name)

print("\nAgent methods/events:")
for name, _member in inspect.getmembers(Agent):
    if not name.startswith("_"):
        print(" -", name)
