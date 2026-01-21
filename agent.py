"""
Main entry point for Agent AI application
"""

from graph import get_agent_graph
from mcp import get_mcp_manager
import sys


def main():
    """Run the demo agent with sample queries."""
    print("=" * 60)
    print("LangGraph Agent AI - Minimal Demo")
    print("=" * 60)
    
    try:
        # Initialize MCP manager first
        mcp = get_mcp_manager()
        print(f"\nAvailable tools: {', '.join(mcp.list_tool_names())}")
        
        # Initialize agent (this may fail if OpenAI API key is not set)
        agent = get_agent_graph()
        print("Agent initialized successfully!")
        
    except ValueError as e:
        print(f"\n⚠️  Error: {e}")
        print("\nPlease set your OPENAI_API_KEY in a .env file or environment variable.")
        print("Example .env file:")
        print("OPENAI_API_KEY=sk-your-key-here")
        sys.exit(1)
    except Exception as e:
        print(f"\n⚠️  Unexpected error during initialization: {e}")
        sys.exit(1)
    
    print("=" * 60)
    
    # Demo queries
    queries = [
        "What is 2 + 2?",
        "Tell me about Python",
        "Search for information about AI",
    ]
    
    for query in queries:
        print(f"\n{'User:':<10} {query}")
        try:
            response = agent.run(query)
            print(f"{'Agent:':<10} {response}")
        except Exception as e:
            print(f"{'Error:':<10} {str(e)}")
        print("-" * 60)
    
    # Interactive mode
    print("\n💬 Interactive mode (type 'quit' to exit)")
    print("-" * 60)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            response = agent.run(user_input)
            print(f"Agent: {response}")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()