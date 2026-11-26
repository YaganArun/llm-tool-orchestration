import json
from datetime import date

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from flight_tools import create_booking, flight_repository, search_flight


def run_loop(llm, messages):
    selected_flight_id = None

    @tool
    def select_flight(flight_id: str) -> str:
        """Select the flight ID the user chose."""
        nonlocal selected_flight_id
        flight_id = flight_id.strip().upper()
        if flight_repository.find(flight_id) is None:
            return f"Flight {flight_id} was not found."
        selected_flight_id = flight_id
        return f"Selected flight {flight_id}."

    @tool
    def book_selected_flight(name: str, passport_number: str) -> str:
        """Book the selected flight with the passenger's name and passport number."""
        return create_booking.invoke({
            "flight_id": selected_flight_id,
            "name": name,
            "passport_number": passport_number,
        })

    print("What flight are you looking for?")
    tools = [search_flight, select_flight]
    print(f"Tools visible to the agent: {', '.join(item.name for item in tools)}")
    while (user_input := input("enter: ").strip()) != "/quit":
        messages.append(HumanMessage(content=user_input))

        while True:
            reply = llm.bind_tools(tools, parallel_tool_calls=False).invoke(messages)
            messages.append(reply)
            if not reply.tool_calls:
                print(reply.text)
                break

            available_tools = {item.name: item for item in tools}
            booked = False
            for call in reply.tool_calls:
                chosen_tool = available_tools.get(call["name"])
                if chosen_tool is None or booked:
                    content = "This tool is unavailable."
                elif chosen_tool is search_flight:
                    flights = search_flight.invoke(call["args"])
                    content = json.dumps([flight._asdict() for flight in flights], default=str)
                else:
                    content = chosen_tool.invoke(call["args"])
                    booked = chosen_tool is book_selected_flight
                messages.append(ToolMessage(content=content, tool_call_id=call["id"]))

            if booked:
                print("Tools visible to the agent: none")
                print(llm.invoke(messages).text)
                return

            # Python switches the available tools after a valid selection.
            if selected_flight_id is not None and select_flight in tools:
                tools = [book_selected_flight]
                print(f"Tools visible to the agent: {book_selected_flight.name}")


def main():
    load_dotenv()
    llm = init_chat_model("groq:openai/gpt-oss-20b", temperature=0)
    messages = [SystemMessage(content=(
        f"You are a mock flight booking assistant. Today is {date.today()}. "
        "Ask for the route, search for flights, then show their IDs, dates, times, "
        "and fares in INR. Wait for the user to choose a flight before selecting it. "
        "Ask for the passenger name and passport number before booking."
    ))]
    run_loop(llm, messages)


if __name__ == "__main__":
    main()
