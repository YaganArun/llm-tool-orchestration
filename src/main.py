from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain.chat_models import init_chat_model

load_dotenv()

# @tool
# def multiply(a: int, b: int) -> int:
#     """Multiply two integers."""
#     return a * b
#
# @tool
# def sum_numbers(numbers: list[int]) -> int:
#     """Add all integers in a list and return total"""
#     return sum(numbers) 
#
# model = ChatGroq(model="openai/gpt-oss-20b", temperature=0)
# model_with_tools = model.bind_tools([multiply])
# tools_by_name = {multiply.name: multiply, sum_numbers.name: sum_numbers}
#
# messages = [
#     HumanMessage(content="add these for me please 1, 2, 3, 4, 5")
# ]
#
# # Groq returns an AIMessage that can contain tool requests.
# reply = model_with_tools.invoke(messages)
# messages.append(reply)
#
# if reply.tool_calls:
#     for call in reply.tool_calls:
#         print("Tool request:", call["name"], call["args"])
#
#         # Your Python code runs the function and gets a ToolMessage.
#         result = tools_by_name[call["name"]].invoke(call)
#         print("Tool result:", result.content)
#         messages.append(result)
#
#     # Optional: send the result to Groq for a natural-language answer.
#     final_reply = model.invoke(messages)
#     print("Assistant:", final_reply.text)
# else:
#     print("Assistant:", reply.text)
#

# @tool
# def extract_cities(city: str) -> str:
#     """match cities name with airport code"""
#     codes = {"chennai": "MAA", "london": "LHR"}
#     return codes[city.strip().lower()]
#
# model = ChatGroq(model="openai/gpt-oss-20b", temperature=0)
# model_with_tools = model.bind_tools([extract_cities])
# tools_by_name = {extract_cities.name:extract_cities}
#
# messages = [
#     HumanMessage(content="whats the airport code for London?", temperature=0)
# ]
#
# reply = model_with_tools.invoke(messages)
# messages.append(reply)
#
# if reply.tool_calls:
#     for tool in reply.tool_calls:
#         print(f"log: tool call request -> tool_name: {tool["name"]}, tool_args: {tool["args"]}")
#
#         result = tools_by_name[tool["name"]].invoke(tool)
#         print(f"log: tool call result -> {result}")
#         messages.append(result)
#
#     final_reply = model.invoke(messages)
#     print(f"log: assistant reply -> {final_reply.text}")
# else:
#     print(f"log: assistant reply -> {reply.text}")


model = init_chat_model("groq:openai/gpt-oss-20b", temperature=0)
response = model.invoke("is your name Groq ?")

print(response.content)
