"""
LangGraph workflow - Agent flow and state management
"""

from typing import TypedDict, Literal, Annotated
from langgraph.graph import StateGraph, END
from mcp import get_mcp_manager
import operator
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Define the agent state with proper reducer
class AgentState(TypedDict):
    """State structure for the agent workflow."""
    messages: Annotated[list, operator.add]  # Use operator.add to append messages
    current_input: str
    output: str


class AgentGraph:
    """Manages the LangGraph workflow for the AI agent."""
    
    def __init__(self, model: str = "deepseek-r1:1.5b", temperature: float = 0, provider: str = "ollama"):
        """
        Initialize the agent graph.
        
        Args:
            model: LLM model to use
            temperature: Temperature for LLM responses
            provider: LLM provider ("ollama", "openai", "deepseek-api")
        """
        if provider == "ollama":
            from langchain_ollama import ChatOllama
            self.llm = ChatOllama(
                model=model,
                temperature=temperature
            )
        elif provider == "openai":
            from langchain_openai import ChatOpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment variables")
            self.llm = ChatOpenAI(model=model, temperature=temperature, api_key=api_key)
        elif provider == "deepseek-api":
            from langchain_openai import ChatOpenAI
            api_key = os.getenv("DEEPSEEK_API_KEY")
            if not api_key:
                raise ValueError("DEEPSEEK_API_KEY not found in environment variables")
            self.llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
        self.mcp_manager = get_mcp_manager()
        self.tools = self.mcp_manager.get_all_tools()
        self.tool_map = self.mcp_manager.get_tool_map()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """
        Build the LangGraph workflow.
        
        Returns:
            Compiled StateGraph instance
        """
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("process_input", self._process_input)
        workflow.add_node("use_tool", self._use_tool)
        
        # Set entry point
        workflow.set_entry_point("process_input")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "process_input",
            self._should_use_tool,
            {
                "use_tool": "use_tool",
                "end": END,
            },
        )
        
        # Add final edge
        workflow.add_edge("use_tool", END)
        
        return workflow.compile()
    
    def _process_input(self, state: AgentState) -> dict:
        """
        Process user input and generate agent response.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state
        """
        current_input = state["current_input"]
        
        # Get tool descriptions and create system prompt
        tool_descriptions = self.mcp_manager.get_tool_descriptions()
        
        system_prompt = f"""You are a helpful AI agent. You have access to the following tools:

                        {tool_descriptions}

                        When you need to use a tool, respond in this exact format:
                        TOOL: <tool_name>
                        INPUT: <tool_input>

                        Otherwise, provide your answer directly."""
        
        # Build messages for LLM (don't modify state.messages directly)
        messages = [
            {"role": "system", "content": system_prompt},
            *state.get("messages", []),
            {"role": "user", "content": current_input}
        ]
        
        # Call LLM
        response = self.llm.invoke(messages)
        response_text = response.content
        
        # Return updates to state (using operator.add reducer)
        return {
            "messages": [
                {"role": "user", "content": current_input},
                {"role": "assistant", "content": response_text}
            ],
            "output": response_text,
        }
    
    def _should_use_tool(self, state: AgentState) -> Literal["use_tool", "end"]:
        """
        Determine if the agent response indicates tool use.
        
        Args:
            state: Current agent state
            
        Returns:
            "use_tool" if tool is requested, "end" otherwise
        """
        output = state["output"]
        if "TOOL:" in output:
            return "use_tool"
        return "end"
    
    def _use_tool(self, state: AgentState) -> dict:
        """
        Execute the requested tool.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with tool result
        """
        output = state["output"]
        lines = output.split("\n")
        
        tool_name = None
        tool_input = None
        
        # Parse tool call from agent response
        for line in lines:
            line = line.strip()
            if line.startswith("TOOL:"):
                tool_name = line.replace("TOOL:", "").strip()
            elif line.startswith("INPUT:"):
                tool_input = line.replace("INPUT:", "").strip()
        
        # Execute tool if available
        if tool_name and self.mcp_manager.is_tool_available(tool_name):
            func = self.tool_map[tool_name]
            
            try:
                # Execute the tool function
                if tool_input:
                    result = func(tool_input)
                else:
                    result = func("")
                
                tool_result_msg = f"Tool result: {result}"
                
                # Get system prompt for context
                tool_descriptions = self.mcp_manager.get_tool_descriptions()
                system_prompt = f"""You are a helpful AI agent. You have access to the following tools:

                                {tool_descriptions}

                                Provide a natural response based on the tool result."""
                
                # Build messages including tool result
                messages = [
                    {"role": "system", "content": system_prompt},
                    *state.get("messages", []),
                    {"role": "user", "content": tool_result_msg}
                ]
                
                # Get final response from agent
                response = self.llm.invoke(messages)
                final_response = response.content
                
                # Return updates (using operator.add reducer)
                return {
                    "messages": [
                        {"role": "user", "content": tool_result_msg},
                        {"role": "assistant", "content": final_response}
                    ],
                    "output": final_response,
                }
            except Exception as e:
                error_msg = f"Error executing tool: {str(e)}"
                return {
                    "messages": [{"role": "assistant", "content": error_msg}],
                    "output": error_msg,
                }
        else:
            error_msg = f"Tool '{tool_name}' not found or not available."
            return {
                "messages": [{"role": "assistant", "content": error_msg}],
                "output": error_msg,
            }
    
    def run(self, user_input: str) -> str:
        """
        Run the agent with user input.
        
        Args:
            user_input: User query or command
            
        Returns:
            Agent response
        """
        initial_state = {
            "messages": [],
            "current_input": user_input,
            "output": "",
        }
        
        try:
            result = self.graph.invoke(initial_state)
            return result["output"]
        except Exception as e:
            return f"Error: {str(e)}"


# Global agent graph instance
_agent_graph = None


def get_agent_graph(model: str = "deepseek-r1:1.5b", temperature: float = 0, provider: str = "ollama") -> AgentGraph:
    """
    Get or create the global agent graph instance.
    
    Args:
        model: LLM model to use
        temperature: Temperature for LLM responses
        provider: LLM provider ("ollama", "openai", "deepseek-api")
        
    Returns:
        AgentGraph instance
    """
    global _agent_graph
    if _agent_graph is None:
        _agent_graph = AgentGraph(model=model, temperature=temperature, provider=provider)
    return _agent_graph