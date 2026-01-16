"""
Main module for ReAct Agent Application
Initializes and runs the agent
"""
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tools import WebSearchTool, WeatherTool
from agent import ReActAgent


def initialize_agent():
    """Initialize the ReAct Agent with LLM and tools"""
    
    # Load environment variables
    load_dotenv()
    
    # Get API keys
    groq_api_key = os.getenv('GROQ_API_KEY')
    weather_api_key = os.getenv('OPENWEATHER_API_KEY')
    
    if not groq_api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables")
    if not weather_api_key:
        raise ValueError("OPENWEATHER_API_KEY not found in environment variables")
    
    # Initialize LLM
    llm = ChatGroq(
        groq_api_key=groq_api_key,
        model_name="llama-3.3-70b-versatile",
        temperature=0.1
    )
    
    # Initialize tools
    web_search_tool = WebSearchTool()
    weather_tool = WeatherTool(api_key=weather_api_key)
    
    tools = {
        'web_search': web_search_tool,
        'weather': weather_tool
    }
    
    # Create agent
    agent = ReActAgent(llm=llm, tools=tools)
    
    return agent


def run_examples(agent: ReActAgent):
    """Run the example scenarios from the document"""
    
    print("\n" + "="*80)
    print("EXAMPLE SCENARIOS")
    print("="*80)
    
    # Example 1: Direct answer
    print("\n\nEXAMPLE 1: Direct Answer")
    print("-" * 80)
    query1 = "What is the capital of France?"
    answer1 = agent.run(query1)
    
    # Example 2: Weather tool
    print("\n\nEXAMPLE 2: Weather Tool")
    print("-" * 80)
    query2 = "What's the weather in Bangalore today?"
    answer2 = agent.run(query2)
    
    # Example 3: Web search tool
    print("\n\nEXAMPLE 3: Web Search Tool")
    print("-" * 80)
    query3 = "What's the latest news about AI chips?"
    answer3 = agent.run(query3)


def interactive_mode(agent: ReActAgent):
    """Run the agent in interactive mode"""
    
    print("\n" + "="*80)
    print("INTERACTIVE MODE - ReAct Agent")
    print("="*80)
    print("Type 'quit' or 'exit' to stop\n")
    
    while True:
        try:
            query = input("You: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break
            
            if not query:
                continue
            
            answer = agent.run(query)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


def main():
    """Main function"""
    
    print("Initializing ReAct Agent...")
    
    try:
        agent = initialize_agent()
        print("✓ Agent initialized successfully!\n")
        
        # Run example scenarios
        run_examples(agent)
        
        # Start interactive mode
        interactive_mode(agent)
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())