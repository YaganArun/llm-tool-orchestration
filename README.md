# LLM Agent Experiments

Three Python demos use the same mock flight-booking tools to explore who decides which tool runs next.

| Demo | How it works |
|---|---|
| code_driven_agent.py | Python exposes one tool at a time in a fixed sequence. |
| hybrid_agent.py | The model can search or select a flight. Once Python records a valid flight ID, it exposes only the booking tool. |
| autonomous_agent.py | The model chooses from seven tools throughout the session, and Python dispatches the calls. |

## Run a demo

Set GROQ_API_KEY in your environment or a local .env file. From the directory containing the scripts, run any of the following:

uv run code_driven_agent.py
uv run hybrid_agent.py
uv run autonomous_agent.py

Try “Find me a flight from Chennai to London tomorrow for ₹45,000 or less,” then ask “Actually, what about Leeds?” Watch the Tools visible to the agent: line to see why the demos respond differently. Type /quit to exit.

The tools use in-memory data and make no real reservations. The companion article explains the design trade-offs.
