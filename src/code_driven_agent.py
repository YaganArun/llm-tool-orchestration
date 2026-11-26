import json
from datetime import date

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage, ToolMessage

from flight_tools import create_booking, get_booking, search_flight


def run_loop(llm, messages):
    stages = [search_flight, create_booking, get_booking]
    stage = 0
    visible_tool = stages[stage]

    print("What flight are you looking for?")
    print(f"Tools visible to the agent: {visible_tool.name}")
    while (user_input := input("enter: ").strip()) != "/quit":
        messages.append(HumanMessage(content=user_input))
        reply = llm.bind_tools([visible_tool], parallel_tool_calls=False).invoke(messages)
        messages.append(reply)
        if not reply.tool_calls:
            print(reply.text)
            continue

        advance = False
        executed = False
        for call in reply.tool_calls:
            if call["name"] != visible_tool.name or executed:
                content = "This tool is unavailable."
            elif visible_tool is search_flight:
                flights = search_flight.invoke(call["args"])
                content = json.dumps([flight._asdict() for flight in flights], default=str)
                advance = bool(flights)
                executed = True
            else:
                content = visible_tool.invoke(call["args"])
                advance = True
                executed = True
            messages.append(ToolMessage(content=content, tool_call_id=call["id"]))

        print("Tools visible to the agent: none")
        summary = llm.invoke(messages)
        messages.append(summary)
        print(summary.text)

        # Python advances through a fixed sequence of tools.
        if advance:
            stage += 1
            if stage == len(stages):
                return
            visible_tool = stages[stage]
        print(f"Tools visible to the agent: {visible_tool.name}")


def main() -> None:
    load_dotenv()
    llm = init_chat_model("groq:openai/gpt-oss-20b", temperature=0)
    messages = [SystemMessage(content=(
        f"You are a mock flight booking assistant. Today's date is {date.today()}. "
        "Ask for any details needed by the current tool. After finding flights, "
        "show their IDs, dates, times, and fares in INR. Wait for the user to choose "
        "a flight and provide their name and passport number before booking. "
        "If no flights match, ask the user to adjust their search."
    ))]
    run_loop(llm, messages)


if __name__ == "__main__":
    main()
