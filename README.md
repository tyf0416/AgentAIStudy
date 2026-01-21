# Agent AI with LangGraph - Minimal Demo

This is a minimal demonstration of building an AI agent using LangGraph.

## Project Structure

```
AgentAIStudy/
├── agent.py           # Main agent implementation
├── requirements.txt   # Python dependencies
├── .env              # Environment variables
└── README.md         # This file
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your API key:
```bash
# Edit .env and add your OpenAI API key
OPENAI_API_KEY=your_key_here
```

## Running the Demo

```bash
python agent.py
```

## How It Works

The agent uses LangGraph to build a state graph with the following flow:

1. **process_input**: Receives user input and passes it to the LLM
2. **should_use_tool**: Decides if a tool is needed based on LLM output
3. **use_tool**: Executes the requested tool
4. **END**: Returns the final response

## Available Tools

- **calculator**: Performs mathematical calculations
- **search**: Searches for information

## Features

- Simple state machine for agent workflow
- Tool integration
- Multi-turn conversation support
- Minimal dependencies
