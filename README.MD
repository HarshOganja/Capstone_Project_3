# ReAct Agent Application

A ReAct (Reasoning + Acting) agent powered by LLM that can decide whether to respond directly or use external tools (Web Search and Weather).

## Features

- **LLM-powered Decision Making**: Uses Groq's LLama model as the agent brain
- **Web Search Tool**: DuckDuckGo integration for web searches
- **Weather Tool**: OpenWeatherMap integration for weather queries
- **ReAct Loop**: Implements reasoning-action-observation loop
- **Modular Design**: Clean separation of concerns

## Project Structure

```
react-agent/
├── agent.py              # ReAct agent logic
├── tools.py              # Web Search and Weather tools
├── main.py               # Main application entry point
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment variables
├── .env                  # Your actual API keys (create this)
└── README.md            # This file
```

## Setup Instructions

### 1. Clone or Create Project Directory

```bash
mkdir react-agent
cd react-agent
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get API Keys

#### Groq API Key (LLM)

1. Go to [https://console.groq.com/](https://console.groq.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Click "Create API Key"
5. Copy the generated key

#### OpenWeatherMap API Key (Weather)

1. Go to [https://openweathermap.org/api](https://openweathermap.org/api)
2. Sign up for a free account
3. Navigate to API Keys section
4. Copy your default API key (or create a new one)
5. Note: Free tier allows 60 calls/minute

### 4. Configure Environment Variables

```bash
# Copy example file
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use any text editor
```

Your `.env` file should look like:

```
GROQ_API_KEY=gsk_your_actual_groq_key_here
OPENWEATHER_API_KEY=your_actual_openweather_key_here
```

### 5. Run the Application

```bash
python main.py
```

## Usage

The application runs in two modes:

### 1. Example Scenarios (Automatic)

When you run `main.py`, it will automatically run three example scenarios:

- Direct answer: "What is the capital of France?"
- Weather query: "What's the weather in Bangalore today?"
- Web search: "What's the latest news about AI chips?"

### 2. Interactive Mode

After examples, enter interactive mode where you can ask any question:

```
You: What's the weather in London?
[Agent processes and responds]

You: Search for recent AI developments
[Agent processes and responds]

You: quit
```

## How It Works

### ReAct Loop

1. **User Query**: You ask a question
2. **Agent Reasoning**: LLM decides if it needs tools or can answer directly
3. **Action**: If tools needed, specifies which tool and input
4. **Observation**: Tool executes and returns results
5. **Final Answer**: Agent synthesizes information and responds

### Example Flow

```
User: "What's the weather in Bangalore today?"

Iteration 1:
- Thought: I need to use the weather tool
- Action: weather
- Action Input: Bangalore
- Observation: Temperature: 28°C, Conditions: partly cloudy...

Iteration 2:
- Final Answer: It's 28°C and partly cloudy in Bangalore today.
```

## Troubleshooting

### Import Errors

```bash
pip install --upgrade langchain langchain-groq
```

### API Key Errors

- Ensure `.env` file exists in project root
- Check API keys are valid and active
- Verify no extra spaces in `.env` file

### Weather API 401 Error

- Confirm API key is activated (may take a few minutes after signup)
- Check API key is correct in `.env`

### DuckDuckGo Search Issues

- No API key needed for DuckDuckGo
- If rate limited, wait a few seconds and retry

## Extending the Agent

You can add new tools by:

1. Create tool class in `tools.py`:

```python
class CalculatorTool:
    def __init__(self):
        self.name = "calculator"
        self.description = "Perform mathematical calculations"

    def calculate(self, expression: str) -> str:
        # Implementation
        pass
```

2. Register in `main.py`:

```python
tools = {
    'web_search': web_search_tool,
    'weather': weather_tool,
    'calculator': CalculatorTool()
}
```

3. Update tool descriptions in `tools.py`

## License

Educational project for learning ReAct agents.
