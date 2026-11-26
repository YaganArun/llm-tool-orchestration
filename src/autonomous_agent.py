import json
from datetime import date

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage, ToolMessage

from flight_tools import (
    cancel_booking,
    change_booking_flight,
    create_booking,
    get_baggage_policy,
    get_booking,
    get_cancellation_quote,
    search_flight,
)


def run_loop(llm, messages):
    tools = [
        search_flight,
        get_baggage_policy,
        create_booking,
        get_booking,
        change_booking_flight,
        get_cancellation_quote,
        cancel_booking,
    ]
    tools_by_name = {tool.name: tool for tool in tools}
    model = llm.bind_tools(tools)

    print("What flight are you looking for?")
    print(f"Tools visible to the agent: {', '.join(tools_by_name)}")
    while (user_input := input("enter: ").strip()) != "/quit":
        messages.append(HumanMessage(content=user_input))

        while True:
            reply = model.invoke(messages)
            messages.append(reply)
            if not reply.tool_calls:
                print(reply.text)
                break

            for call in reply.tool_calls:
                chosen_tool = tools_by_name.get(call["name"])
                if chosen_tool is None:
                    content = "This tool is unavailable."
                elif chosen_tool is search_flight:
                    flights = search_flight.invoke(call["args"])
                    content = json.dumps([flight._asdict() for flight in flights], default=str)
                else:
                    content = chosen_tool.invoke(call["args"])
                messages.append(ToolMessage(content=content, tool_call_id=call["id"]))


def main() -> None:
    load_dotenv()
    llm = init_chat_model("groq:openai/gpt-oss-120b", temperature=0)
    messages = [
        SystemMessage(content=(
            f"You are a mock flight booking assistant. Today's date is {date.today()}. "
            "Choose tools based on the user's request "
            "and conversation history. Ask for any missing details before acting. "
            "For refund questions, use get_cancellation_quote with the booking ID from "
            "the conversation. If no booking ID is known, ask the user for it. "
            "If a tool result asks for the booking ID, relay that question and wait for the answer. "
            "Before canceling, "
            "show the quote and wait for the user to confirm the cancellation. "
            "Show flight search results as a Markdown table with columns for Flight ID, "
            "Origin, Destination, Departure Date, Departure Time, and Fare (INR). "
            "If the search returns an empty list, say no flights matched."
        )),
    ]

    run_loop(llm, messages)


if __name__ == "__main__":
    main()
