"""Quick test to demonstrate clean output"""
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tools import WebSearchTool, WeatherTool
from agent import ReActAgent

load_dotenv()

print("Initializing agent...\n")

llm = ChatGroq(
    groq_api_key=os.getenv('GROQ_API_KEY'),
    model_name="llama-3.3-70b-versatile",
    temperature=0.1
)

tools = {
    'web_search': WebSearchTool(),
    'weather': WeatherTool(api_key=os.getenv('OPENWEATHER_API_KEY'))
}

agent = ReActAgent(llm=llm, tools=tools)

# Test simple question
print("\n=== Test 1: Direct Answer ===")
agent.run("What is 2+2?")

# Test weather
print("\n=== Test 2: Weather Query ===")
agent.run("Weather in London")
