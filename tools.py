"""
Local tools for Agent AI - Third-party tool integrations
"""

import subprocess
import json
import os
import ast
import operator
from typing import Any


def calculator(expression: str) -> str:
    """
    A simple calculator tool that evaluates mathematical expressions.
    
    Args:
        expression: Mathematical expression to evaluate
        
    Returns:
        Calculation result or error message
    """
    try:
        # Safer than eval() - only allows math operations
        allowed_operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
        }
        
        def eval_node(node):
            if isinstance(node, ast.Constant):
                return node.value
            elif isinstance(node, ast.BinOp):
                left = eval_node(node.left)
                right = eval_node(node.right)
                return allowed_operators[type(node.op)](left, right)
            elif isinstance(node, ast.UnaryOp):
                operand = eval_node(node.operand)
                return allowed_operators[type(node.op)](operand)
            else:
                raise ValueError(f"Unsupported operation: {type(node)}")
        
        tree = ast.parse(expression, mode='eval')
        result = eval_node(tree.body)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


def search_tool(query: str) -> str:
    """
    A simple search tool that returns information from a local database.
    
    Args:
        query: Search query string
        
    Returns:
        Search results or "not found" message
    """
    # Mock search results database
    results = {
        "python": "Python is a high-level programming language known for simplicity and readability.",
        "ai": "Artificial Intelligence is the simulation of human intelligence by machines.",
        "langgraph": "LangGraph is a library for building stateful graphs with LLMs.",
        "agent": "An AI agent is an autonomous software entity that can perceive, reason, and act.",
    }
    return results.get(query.lower(), f"No results found for '{query}'")


def system_command(command: str) -> str:
    """
    Execute a system command on the local machine.
    WARNING: This tool should be used with extreme caution in production.
    
    Args:
        command: System command to execute
        
    Returns:
        Command output or error message
    """
    # Whitelist of safe commands (expand as needed)
    safe_commands = ['ls', 'dir', 'pwd', 'date', 'whoami', 'echo']
    command_base = command.split()[0] if command else ""
    
    if command_base not in safe_commands:
        return f"Error: Command '{command_base}' is not in the safe list"
    
    try:
        result = subprocess.run(
            command,
            shell=False,  # More secure - no shell injection
            capture_output=True,
            text=True,
            timeout=5  # Reduced timeout
        )
        if result.returncode == 0:
            return f"Command executed successfully:\n{result.stdout}"
        else:
            return f"Command failed with error:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: Command execution timed out"
    except Exception as e:
        return f"Error executing command: {str(e)}"


def file_reader(file_path: str) -> str:
    """
    Read contents from a local file.
    
    Args:
        file_path: Path to the file to read
        
    Returns:
        File contents or error message
    """
    try:
        # Security check: prevent reading files outside project directory
        project_dir = os.path.abspath(os.path.dirname(__file__))
        abs_path = os.path.abspath(os.path.join(project_dir, file_path))
        
        if not abs_path.startswith(project_dir):
            return "Error: Cannot read files outside project directory"
        
        with open(abs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Limit output size
        if len(content) > 5000:
            content = content[:5000] + "\n... (truncated)"
        
        return content
    except FileNotFoundError:
        return f"Error: File not found: {file_path}"
    except PermissionError:
        return f"Error: Permission denied: {file_path}"
    except Exception as e:
        return f"Error reading file: {str(e)}"


def get_system_info() -> str:
    """
    Get system information.
    
    Returns:
        System information string
    """
    try:
        import platform
        try:
            import psutil
            has_psutil = True
        except ImportError:
            has_psutil = False
        
        info = {
            "Platform": platform.platform(),
            "Python Version": platform.python_version(),
            "Processor": platform.processor(),
        }
        
        if has_psutil:
            info["CPU Count"] = psutil.cpu_count()
            info["Memory (GB)"] = round(psutil.virtual_memory().total / (1024**3), 2)
        
        return json.dumps(info, indent=2)
    except Exception as e:
        return f"Error getting system info: {str(e)}"


# Tool registry - all available tools
TOOL_REGISTRY = {
    "calculator": {
        "func": calculator,
        "description": "Useful for mathematical calculations. Input: mathematical expression (e.g., '2+2', '10*5')",
    },
    "search": {
        "func": search_tool,
        "description": "Useful for searching information about Python, AI, LangGraph, and agents. Input: search query",
    },
    "system_command": {
        "func": system_command,
        "description": "Execute safe system commands (ls, dir, pwd, date, whoami, echo). Input: command string",
    },
    "file_reader": {
        "func": file_reader,
        "description": "Read local files in the project directory. Input: file path relative to project",
    },
    "system_info": {
        "func": get_system_info,
        "description": "Get system information (platform, Python version, processor). Input: empty string or None",
    },
}