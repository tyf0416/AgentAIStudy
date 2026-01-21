"""
Model Context Protocol (MCP) - Tool registration and management
"""

from typing import List, Dict, Any, Callable
from dataclasses import dataclass
from tools import TOOL_REGISTRY


@dataclass
class Tool:
    """Simple tool representation."""
    name: str
    func: Callable
    description: str


class MCPToolManager:
    """Manages tool registration and availability for the MCP protocol."""
    
    def __init__(self):
        """Initialize the MCP tool manager."""
        self.registered_tools: Dict[str, Tool] = {}
        self._register_all_tools()
    
    def _register_all_tools(self) -> None:
        """Register all tools from the TOOL_REGISTRY."""
        for tool_name, tool_config in TOOL_REGISTRY.items():
            self.register_tool(
                tool_name,
                tool_config["func"],
                tool_config["description"]
            )
    
    def register_tool(
        self,
        name: str,
        func: Callable,
        description: str
    ) -> None:
        """
        Register a new tool in the MCP.
        
        Args:
            name: Unique tool identifier
            func: Callable function that implements the tool
            description: Human-readable description of the tool
        """
        tool = Tool(
            name=name,
            func=func,
            description=description,
        )
        self.registered_tools[name] = tool
    
    def get_tool(self, name: str) -> Tool:
        """
        Get a registered tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            Tool object or None if not found
        """
        return self.registered_tools.get(name)
    
    def get_all_tools(self) -> List[Tool]:
        """
        Get all registered tools.
        
        Returns:
            List of all registered Tool objects
        """
        return list(self.registered_tools.values())
    
    def get_tool_descriptions(self) -> str:
        """
        Get formatted descriptions of all registered tools.
        
        Returns:
            String containing all tool descriptions
        """
        descriptions = []
        for tool in self.get_all_tools():
            descriptions.append(f"- {tool.name}: {tool.description}")
        return "\n".join(descriptions)
    
    def get_tool_map(self) -> Dict[str, Callable]:
        """
        Get a mapping of tool names to their functions.
        
        Returns:
            Dictionary mapping tool names to callable functions
        """
        return {
            name: tool.func for name, tool in self.registered_tools.items()
        }
    
    def is_tool_available(self, name: str) -> bool:
        """
        Check if a tool is available.
        
        Args:
            name: Tool name
            
        Returns:
            True if tool is registered, False otherwise
        """
        return name in self.registered_tools
    
    def list_tool_names(self) -> List[str]:
        """
        Get list of all registered tool names.
        
        Returns:
            List of tool names
        """
        return list(self.registered_tools.keys())
    
    def get_tool_info(self) -> Dict[str, Dict[str, Any]]:
        """
        Get detailed information about all registered tools.
        
        Returns:
            Dictionary with tool information
        """
        info = {}
        for name, tool in self.registered_tools.items():
            info[name] = {
                "name": tool.name,
                "description": tool.description,
                "available": True,
            }
        return info


# Global MCP tool manager instance
_mcp_manager = None


def get_mcp_manager() -> MCPToolManager:
    """
    Get the global MCP tool manager instance (singleton pattern).
    
    Returns:
        MCPToolManager instance
    """
    global _mcp_manager
    if _mcp_manager is None:
        _mcp_manager = MCPToolManager()
    return _mcp_manager